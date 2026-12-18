"""restaurant class for the restaurant seating system,
has tables, waiters, reservation.
"""

from datetime import datetime

from reservation import Reservation


class Restaurant:
    """the restaurant with its tables, waiters and reservations"""

    def __init__(self, tables, waiters, reservations):
        """create the restaurant from the loaded data"""
        self.tables = tables
        self.waiters = waiters
        self.reservations = reservations

    # working of the interface
    def get_table(self, number):
        """gives table value or value error"""
        if number not in self.tables:
            raise ValueError(f"Table {number} does not exist")
        return self.tables[number]

    def get_waiter(self, name):
        """Return the waiter with the given name, or raise ValueError."""
        for waiter in self.waiters:
            if waiter.name.lower() == name.lower():
                return waiter
        raise ValueError(f"no waiter called {name}.")

    def waiter_for(self, table_number):
        """return the name of the waiter assigned to the table, or '-'."""
        for waiter in self.waiters:
            if waiter.has_table(table_number):
                return waiter.name
        return "-"

    def get_reservation(self, res_id):
        """return the reservation with this number, or raise ValueError."""
        for res in self.reservations:
            if res.res_id == res_id:
                return res
        raise ValueError(f"reservation {res_id} not found.")

    def find_bookings_today(self, name):
        """Return today's booked reservations matching the customer."""
        today = datetime.now().date()
        found = []
        for res in self.reservations:
            if (res.status == "booked"
                    and res.when.date() == today
                    and res.name.lower() == name.lower()):
                found.append(res)
        return found

    def upcoming_reservations(self):
        """return all booked reservations in order by their scheduled time."""
        upcoming = [
            res for res in self.reservations
            if res.status == "booked"
        ]
        upcoming.sort(key=lambda res: res.when)
        return upcoming

    # capacity

    def total_capacity(self):
        """return the total number of seats"""
        total = 0
        for table in self.tables.values():
            total += table.capacity
        return total

    def is_reserved_at(self, table_number, when):
        """return true if a booking has this table at this time"""
        for res in self.reservations:
            if res.uses_table(table_number) and res.clashes_with(when):
                return True
        return False

    def tables_free_now(self):
        """Return clean, empty tables that are not booked now."""
        now = datetime.now()
        free = []
        for table in self.tables.values():
            if (table.is_available()
                    and not self.is_reserved_at(table.number, now)):
                free.append(table)
        return free

    def choose_tables(self, people, candidates):
        """Choose tables for a group by the smallest suitable table
        if possiible.
        """
        if people <= 0:
            return []

        available = sorted(candidates, key=lambda table: table.capacity)
        if sum(table.capacity for table in available) < people:
            return []

        chosen = []
        remaining = people
        while remaining > 0:
            table = next(
                (candidate for candidate in available
                 if candidate.capacity >= remaining),
                available[-1],
            )
            chosen.append(table)
            available.remove(table)
            remaining -= table.capacity

        return chosen

    def check_group_size(self, people):
        """if group size is over capacity"""
        if people > self.total_capacity():
            raise ValueError(f"the seating capacity is only "
                             f"{self.total_capacity()} seats")

    # seating

    def seat_group(self, people, tables):
        """fill the seats for a group and link the tables if combined"""
        numbers = [table.number for table in tables]
        remaining = people
        for table in tables:
            remaining -= table.occupy(remaining)
            if len(tables) > 1:
                table.combined_with = [n for n in numbers if n != table.number]

    def seat_walk_in(self, people):
        """seat a group that came without a reservation"""
        self.check_group_size(people)
        tables = self.choose_tables(people, self.tables_free_now())
        if not tables:
            raise ValueError("not enough free tables")
        self.seat_group(people, tables)
        return tables

    def check_in(self, res_id):
        """seat a customer who has a reservation for today"""
        res = self.get_reservation(res_id)
        if res.when.date() != datetime.now().date():
            raise ValueError(f"this booking is for {res.when:%Y-%m-%d %H:%M}.")
        tables = []
        for number in res.tables:
            table = self.get_table(number)
            if not table.is_available():
                raise ValueError(f"table {number} is not ready, please wait")
            tables.append(table)
        res.mark_seated()
        self.seat_group(res.people, tables)
        return tables

    def customers_leave(self, table_number):
        """customers left, send the table and joined tables to cleaning"""
        table = self.get_table(table_number)
        numbers = [table_number]
        if table.combined_with:
            numbers = [table_number] + table.combined_with
        for number in numbers:
            self.get_table(number).clear()
        table.combined_with = []
        return numbers

    # reservations and waites

    def add_reservation(self, name, phone, people, when):
        """make a phone reservation and return it"""
        self.check_group_size(people)

        candidates = []
        for table in self.tables.values():
            if not self.is_reserved_at(table.number, when):
                candidates.append(table)

        tables = self.choose_tables(people, candidates)
        if not tables:
            raise ValueError("not tables available at the moment")
        next_id = 1
        for res in self.reservations:
            if res.res_id >= next_id:
                next_id = res.res_id + 1
        numbers = sorted(table.number for table in tables)
        res = Reservation(next_id, name, phone, people, when, numbers)
        self.reservations.append(res)
        return res

    def cancel_reservation(self, res_id):
        """cancel a reservation by its number"""
        self.get_reservation(res_id).cancel()

    def assign_waiter(self, name, table_number):
        """give a table to a waiter and take it from the old waiter"""
        self.get_table(table_number)
        new_waiter = self.get_waiter(name)
        for waiter in self.waiters:
            waiter.remove_table(table_number)
        new_waiter.add_table(table_number)
