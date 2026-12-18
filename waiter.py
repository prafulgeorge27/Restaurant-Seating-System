"""waiter class for the restaurant seating system."""


class Waiter:
    """a waiter and the numbers of the tables they look after."""

    def __init__(self, name, tables=None):
        """create a waiter with their table numbers"""
        self.name = name
        if tables is None:
            tables = []
        self.tables = tables

    def add_table(self, table_number):
        """give a table to the waiter"""
        if table_number not in self.tables:
            self.tables.append(table_number)
            self.tables.sort()

    def remove_table(self, table_number):
        """take a table away from the waiter"""
        if table_number in self.tables:
            self.tables.remove(table_number)

    def has_table(self, table_number):
        """return true if the waiter looks after this table"""
        return table_number in self.tables

    def table_count(self):
        """return how many tables the waiter looks after"""
        return len(self.tables)
