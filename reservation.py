"""reservation class for the restaurant seating system."""
from datetime import timedelta

# every reservation haas the tables reserved for this much time
BOOKING_LENGTH = timedelta(hours=1)


class Reservation:
    """A reservation for a table by a customer."""

    def __init__(self, res_id, name, phone, people, when, tables,
                 status="booked"):
        """create a reservation with the customer details"""
        self.res_id = res_id
        self.name = name
        self.phone = phone
        self.people = people
        self.when = when
        self.tables = tables
        self.status = status

    def end_time(self):
        """Return the end time of the reservation."""
        return self.when + BOOKING_LENGTH

    def clashes_with(self, other_time):
        """Return True if the reservation overlaps another start time."""
        if self.status != "booked":
            return False
        difference = abs(self.when - other_time)
        return difference < BOOKING_LENGTH

    def uses_table(self, table_number):
        """Return True if this reservation uses the given table."""
        return table_number in self.tables

    def cancel(self):
        """cancel the reservation"""
        if self.status != "booked":
            raise ValueError(f"Reservation {self.res_id} is already "
                             f"{self.status}")
        self.status = "cancelled"

    def mark_seated(self):
        """record the customer has arrived and used the seats"""
        if self.status != "booked":
            raise ValueError(f"Reservation {self.res_id} is "
                             f"{self.status}, cannot check in")
        self.status = "seated"

    def describe(self):
        """return the info of the booking"""
        tables = ",".join(str(n) for n in self.tables)
        return (f"#{self.res_id} {self.when:%Y-%m-%d %H:%M}  "
                f"{self.name} ({self.phone})  {self.people} people  "
                f"table(s) {tables}  [{self.status}]")
