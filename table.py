""" table class of the restaurant seating system"""


class Table:
    """tables and seats in the retaurant,
    true is occupied seat and false empty
    """

    def __init__(self, number, capacity, status="ready", seats=None,
                 combined_with=None):
        """create a table with its seats"""

        self.number = number
        self.capacity = capacity
        self.status = status
        if seats is None:
            seats = [False] * capacity
        self.seats = seats
        if combined_with is None:
            combined_with = []
        self.combined_with = combined_with

    def size_name(self):
        """capacity of tables as large, medium and small"""
        if self.capacity >= 6:
            return "large"
        elif self.capacity >= 4:
            return "medium"
        else:
            return "small"

    def occupied_seats(self):
        """how many seats are occupied"""
        count = 0
        for seat in self.seats:
            if seat:
                count += 1
        return count

    def free_seats(self):
        """how many seats are empty"""
        return self.capacity - self.occupied_seats()

    def is_available(self):
        """if table is clean and free"""
        return self.status == "ready" and self.occupied_seats() == 0

    def occupy(self, people):
        """mark occupied seats"""
        used = 0
        for i in range(self.capacity):
            if used == people:
                break
            if not self.seats[i]:
                self.seats[i] = True
                used += 1
        return used

    def toggle_seat(self, seat_number):
        """change seat status between occupied and empty"""
        if seat_number < 1 or seat_number > self.capacity:
            return False
        self.seats[seat_number - 1] = not self.seats[seat_number - 1]
        return True

    def clear(self):
        """customers left, empty the seats and send the table to cleaning"""
        self.seats = [False] * self.capacity
        self.combined_with = []
        self.status = "cleaning"

    def finish_cleaning(self):
        """table is cleaned and ready for the next customer"""
        if self.status != "cleaning":
            raise ValueError(f"table {self.number} is not being cleaned")
        self.status = "ready"

    def status_text(self):
        """status of the table to show on the screen"""
        if self.status == "cleaning":
            return "cleaning"
        elif self.occupied_seats() > 0:
            return "in use"
        else:
            return "ready"

    def seat_picture(self):
        """seats as [X] for occupied and [ ] for empty"""
        picture = ""
        for seat in self.seats:
            if seat:
                picture += "[X]"
            else:
                picture += "[ ]"
        return picture
