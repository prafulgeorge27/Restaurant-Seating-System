"""File Manager for the Restaurant Seating System."""

import csv
import os
from datetime import datetime

from reservation import Reservation
from table import Table
from waiter import Waiter

data_folder = os.path.join(os.path.dirname(__file__), "data")

tables_file = os.path.join(data_folder, "tables.csv")
waiters_file = os.path.join(data_folder, "waiters.csv")
reservations_file = os.path.join(data_folder, "reservations.csv")


def numbers_to_text(numbers):
    """Convert a list of numbers to text like "1;2;3"."""
    return ";".join(str(n) for n in numbers)


def text_to_numbers(text):
    """Convert text like "1;2;3" to a list of numbers."""
    if text == "":
        return []
    return [int(n) for n in text.split(";")]


def default_tables():
    """Return the available default tables in the restaurant."""
    tables = {}
    sizes = [6, 6, 4, 4, 4, 2, 2, 2]
    for i in range(len(sizes)):
        table_number = i + 1
        tables[table_number] = Table(table_number, sizes[i])
    return tables


def default_waiters():
    """Return the default waiters and the tables they are assigned to."""
    return [Waiter("Ishaan", [1, 2, 3]),
            Waiter("Ian", [4, 5]),
            Waiter("George", [6, 7, 8])]


def load_tables():
    """Load the tables from the CSV file, or use the default tables."""
    tables = {}
    if os.path.exists(tables_file):
        with open(tables_file, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    # Convert '1'/'0' to True/False
                    seats = [char == "1" for char in row["seats"]]
                    table = Table(int(row["number"]), int(row["capacity"]),
                                  row["status"], seats,
                                  text_to_numbers(row["combined_with"]))
                    tables[table.number] = table
                except (ValueError, KeyError):
                    print(f"Skipping a damaged table record: {row}")
    else:
        print("No tables file found. Using default tables.")
    if not tables:
        tables = default_tables()
    return tables


def load_waiters():
    """Load the waiters from the CSV file, or use the default waiters."""
    waiters = []
    if os.path.exists(waiters_file):
        with open(waiters_file, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    tables = text_to_numbers(row["tables"])
                    waiters.append(Waiter(row["name"], tables))
                except (ValueError, KeyError):
                    print(f"Skipping a damaged waiter record: {row}")
    else:
        print("No waiters file found. Using default waiters.")
    if not waiters:
        waiters = default_waiters()
    return waiters


def load_reservations():
    """Load the reservations from the CSV file."""
    reservations = []
    if os.path.exists(reservations_file):
        with open(reservations_file, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    when = datetime.strptime(row["date"] + " " + row["time"],
                                             "%Y-%m-%d %H:%M")
                    reservation = Reservation(
                        int(row["id"]), row["name"], row["phone"],
                        int(row["people"]), when,
                        text_to_numbers(row["tables"]), row["status"])
                    reservations.append(reservation)
                except (ValueError, KeyError):
                    print(f"Skipping a damaged reservation record: {row}")
    else:
        print("No reservations file found.")
    return reservations


def save_all(restaurant):
    """Save all tables, waiters and reservations to their CSV files."""
    os.makedirs(data_folder, exist_ok=True)

    with open(tables_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["number", "capacity", "status", "seats",
                         "combined_with"])
        for table in restaurant.tables.values():
            seats = ""
            for seat in table.seats:
                seats += "1" if seat else "0"
            writer.writerow([table.number, table.capacity, table.status,
                             seats, numbers_to_text(table.combined_with)])

    with open(waiters_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "tables"])
        for waiter in restaurant.waiters:
            writer.writerow([waiter.name, numbers_to_text(waiter.tables)])

    with open(reservations_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "phone", "people", "date", "time",
                         "tables", "status"])
        for reservation in restaurant.reservations:
            writer.writerow([reservation.res_id, reservation.name,
                             reservation.phone, reservation.people,
                             reservation.when.strftime("%Y-%m-%d"),
                             reservation.when.strftime("%H:%M"),
                             numbers_to_text(reservation.tables),
                             reservation.status])
