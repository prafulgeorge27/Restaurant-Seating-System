# -- Restaurant seating system --

from datetime import datetime
import file_manager
from restaurant import Restaurant


# -- input --
def get_number(prompt, low, high):
    """Get a number from the user,
    retrying until they enter a valid number.
    """
    while True:
        try:
            n = int(input(prompt))
            if low <= n <= high:
                return n
            else:
                print(f"Please enter a number between {low} and {high}.")
        except ValueError:
            print("Please enter a valid number.")


def get_text(prompt):
    """Get a value other than blank from the user."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        else:
            print("This cannot be left blank.")


def get_datetime(prompt):
    """Get a date and time from the user,
    retrying until they enter a valid value.
    """
    while True:
        text = input(prompt).strip()
        try:
            return datetime.strptime(text, "%Y-%m-%d %H:%M")
        except ValueError:
            print("Please enter a date and time in the format "
                  "YYYY-MM-DD HH:MM.")


# -- display --
def show_all_tables(restaurant):
    """Display all tables in the restaurant with seats,status,waiter."""
    print("\nNo.  size    seats                      "
          "status     waiter   joined")
    for table in restaurant.tables.values():
        joined = ", ".join(str(n) for n in table.combined_with)
        print(f"{table.number:<3}  {table.size_name():<7} "
              f"{table.seat_picture():<25}  {table.status_text():<9}  "
              f"{restaurant.waiter_for(table.number):<7}  {joined}")
    print("[X] = occupied seat [ ] = empty seat")


def show_availability(restaurant):
    """Display all tables in the restaurant with seats,status,waiter
    for customers.
    """
    free = restaurant.tables_free_now()
    seats = 0
    for table in free:
        seats += table.capacity
    print(f"\ntables free now: {len(free)}  total seats: {seats}")
    for size in ["small", "medium", "large"]:
        count = 0
        for table in free:
            if table.size_name() == size:
                count += 1
        print(f" {size:<7}: {count}")
    if not free:
        print("sorry, no tables available at the moment.")


def show_reservations(restaurant):
    """Display all reservations in the restaurant."""
    upcoming = restaurant.upcoming_reservations()
    if not upcoming:
        print("\nNo upcoming reservations.")
        return
    print("\nReservations:")
    for reservation in upcoming:
        tables = ", ".join(str(n) for n in reservation.tables)
        print(f"#{reservation.res_id:<4} {reservation.name:<20} {tables:<6} "
              f"{reservation.when.strftime('%Y-%m-%d %H:%M')}")


# -- customer screen --
def walk_in(restaurant):
    """Handle a walk-in customer."""
    people = get_number("How many people are in your party? ", 1, 30)
    try:
        tables = restaurant.seat_walk_in(people)
    except ValueError as error:
        print(f"sorry: {error} ")
        return
    if not tables:
        print("sorry, no tables available at the moment.")
        return
    numbers = ", ".join(str(table.number) for table in tables)
    if len(tables) > 1:
        print(f"we have combined tables {numbers} for your party.")
    else:
        print(f"please go to table {numbers}.")
        print(f"your waiter {restaurant.waiter_for(tables[0].number)} "
              "will be with you shortly.")
    file_manager.save_all(restaurant)


def reservation_arrival(restaurant):
    """Handle a customer with a reservation."""
    name = get_text("Name for the reservation: ")
    bookings = restaurant.find_bookings_today(name)
    if not bookings:
        print(f"Sorry, there are no reservations under the name {name}.")
        return
    booking = bookings[0]
    if len(bookings) > 1:
        for res in bookings:
            tables = ", ".join(str(n) for n in res.tables)
            print(f"#{res.res_id} {res.when.strftime('%Y-%m-%d %H:%M')} "
                  f"at table {tables}")
        res_id = get_number("Please enter your reservation number: ",
                            1, 99999)
        booking = None
        for res in bookings:
            if res.res_id == res_id:
                booking = res
        if booking is None:
            print(f"Sorry, there is no reservation with the number {res_id}.")
            return
    try:
        tables = restaurant.check_in(booking.res_id)
    except ValueError as error:
        print(f"Sorry: {error}")
        return
    numbers = ", ".join(str(table.number) for table in tables)
    print(f"welcome {booking.name}, please go to table(s) {numbers}.")
    file_manager.save_all(restaurant)


def customer_screen(restaurant):
    """Display the customer screen."""
    while True:
        print("\n====Customer screen====")
        print("1. free tables")
        print("2. I don't have a reservation,find me a table")
        print("3. I have a reservation, check me in")
        print("0. Back to main menu")
        choice = input("choose an option: ").strip()
        if choice == "1":
            show_availability(restaurant)
        elif choice == "2":
            walk_in(restaurant)
        elif choice == "3":
            reservation_arrival(restaurant)
        elif choice == "0":
            break
        else:
            print("Please choose 0, 1, 2 or 3.")


# -- staff screen --
def ask_table_number(restaurant):
    """Ask the user for a table number that is available."""
    return get_number("table number: ", 1, max(restaurant.tables))


def change_seat(restaurant):
    """Change the status of the seat between available and occupied."""
    table = restaurant.get_table(ask_table_number(restaurant))
    print(f"table {table.number}: {table.seat_picture()}")
    seat = get_number("seat number to change: ", 1, table.capacity)
    table.toggle_seat(seat)
    print(f"table {table.number}: {table.seat_picture()}")


def table_left(restaurant):
    """Mark a table as left by the customer:send the table to cleaning."""
    numbers = restaurant.customers_leave(ask_table_number(restaurant))
    text = ", ".join(str(number) for number in numbers)
    print(f"table(s) {text} are now getting cleaned.")


def table_cleaned(restaurant):
    """Mark a table as cleaned and ready for the next customer."""
    table = restaurant.get_table(ask_table_number(restaurant))
    table.finish_cleaning()
    print(f"table {table.number} is now clean "
          "and ready for the next customer.")


def add_phone_booking(restaurant):
    """Add a reservation made by phone."""
    name = get_text("Name for the reservation: ")
    phone = get_text("Phone number for the reservation: ")
    people = get_number("How many people are in your party? ", 1, 30)
    when = get_datetime(
        "Date and time of the reservation (YYYY-MM-DD HH:MM): ")
    reservation = restaurant.add_reservation(name, phone, people, when)
    print("reservation added:")
    tables = ", ".join(str(n) for n in reservation.tables)
    print(f"#{reservation.res_id:<4} {reservation.name:<20} {tables:<6} "
          f"{reservation.when.strftime('%Y-%m-%d %H:%M')}")


def cancel_booking(restaurant):
    """cancel a reservation."""
    show_reservations(restaurant)
    res_id = get_number("Please enter the reservation number to cancel: ",
                        1, 99999)
    try:
        restaurant.cancel_reservation(res_id)
        print(f"Reservation {res_id} has been cancelled.")
    except ValueError as error:
        print(f"Sorry: {error}")


def assign_waiter(restaurant):
    """Assign a waiter to a table."""
    table_number = ask_table_number(restaurant)
    waiter_name = get_text("Waiter name: ")
    restaurant.assign_waiter(waiter_name, table_number)
    print(f"Waiter {waiter_name} has been assigned to table {table_number}.")


def staff_screen(restaurant):
    """display of the staff screen. """
    while True:
        print("\n====Staff screen====")
        print("1. view tables")
        print("2. mark table occupied or empty")
        print("3. customer left, send table to cleaning")
        print("4. table cleaned, ready for next customer")
        print("5. add a reservation")
        print("6. view reservations")
        print("7. cancel a reservation")
        print("8. assign a waiter to a table")
        print("0. Back to main menu")
        choice = input("choose an option: ").strip()
        try:
            if choice == "1":
                show_all_tables(restaurant)
            elif choice == "2":
                change_seat(restaurant)
            elif choice == "3":
                table_left(restaurant)
            elif choice == "4":
                table_cleaned(restaurant)
            elif choice == "5":
                add_phone_booking(restaurant)
            elif choice == "6":
                show_reservations(restaurant)
            elif choice == "7":
                cancel_booking(restaurant)
            elif choice == "8":
                assign_waiter(restaurant)
            elif choice == "0":
                break
            else:
                print("Please choose a number from the menu.")
            # save after every change so nothing is lost
            file_manager.save_all(restaurant)
        except ValueError as error:
            print(f"Sorry: {error}")


# -- main menu --
def main():
    """Main menu of the restaurant seating system."""
    restaurant = Restaurant(
        file_manager.load_tables(),
        file_manager.load_waiters(),
        file_manager.load_reservations(),
    )
    while True:
        print("\n====Seating System====")
        print("1. Customer screen")
        print("2. Staff screen")
        print("0. Exit")
        choice = input("choose an option: ").strip()
        if choice == "1":
            customer_screen(restaurant)
        elif choice == "2":
            staff_screen(restaurant)
        elif choice == "0":
            file_manager.save_all(restaurant)
            print("Goodbye!")
            break
        else:
            print("Please choose 0, 1 or 2.")


if __name__ == "__main__":
    main()
