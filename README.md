# Restaurant Seating System

A small menu-driven Python program that helps a restaurant manage seating.
It has two screens:

- **Customer screen** – used at the door by arriving customers to see free
  tables, get seated as a walk-in, or check in to a booking.
- **Staff screen** – used by waiters to switch seats between occupied and
  empty, send tables to cleaning, mark them clean, add bookings taken over
  the phone, cancel bookings and assign waiters to tables.


## Sample data

The `data` folder contains sample files so the program can be tried
straight away:

| File               | Sample contents                                      |
|--------------------|------------------------------------------------------|
| `tables.csv`       | 8 tables; tables 2+6 joined, table 3 in use, table 4 being cleaned |
| `waiters.csv`      | 3 waiters (Ishaan, Ian, George) and their tables        |
| `reservations.csv` | 4 phone bookings, one of them cancelled              |

Everything is saved automatically after each change, so the restaurant's
state is kept when the program is closed and opened again. To start from
an empty restaurant, delete the `data` folder: the program then creates
the default layout (8 empty tables, 3 waiters, no bookings).

In `tables.csv`, `seats` stores one digit per seat (`1` = occupied,
`0` = empty) and `combined_with` lists joined tables separated by `;`.

## Restaurant layout

| Tables | Size   | Seats each |
|--------|--------|-----------:|
| 1–2    | Large  | 6          |
| 3–5    | Medium | 4          |
| 6–8    | Small  | 2          |

8 tables, 30 seats in total.

## Seating rules

1. One group per table. A table with anyone sitting at it is not given to
   another group.
2. A table being cleaned cannot be used until staff mark it as ready.
3. A group gets the smallest single table that fits. If no single table is
   big enough, tables are pushed together (largest first) and are linked
   until the customers leave.
4. Every booking holds its table(s) for 2 hours. A new booking or walk-in
   cannot use a table whose booking starts less than 2 hours before or after.
5. Groups larger than 30 people are refused.
6. When customers leave, the table and any tables joined to it go to cleaning.


## Files

| File               | What it contains                                   |
|--------------------|----------------------------------------------------|
| `main.py`          | Menus for the customer and staff screens           |
| `restaurant.py`    | `Restaurant` class – seating and booking rules     |
| `table.py`         | `Table` class – seats, status and cleaning         |
| `reservation.py`   | `Reservation` class – a phone booking              |
| `waiter.py`        | `Waiter` class – a waiter and their tables         |
| `file_manager.py`  | Loading and saving the CSV files                   |
| `data/*.csv`       | Saved tables, waiters and reservations             |

## Key Python features used

- Four classes, each with four or more methods
- `if`/`elif`/`else`, `for` and `while` loops
- `try`/`except` for bad input, missing files and damaged records
- CSV file reading and writing with the `csv` module
- Code split across several modules
