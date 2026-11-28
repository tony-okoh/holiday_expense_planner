import sqlite3


def initialize_database():
    # Initialize SQLite database
    connection = sqlite3.connect("../../database/holiday_expenses.db")
    cursor = connection.cursor()
    return connection, cursor


def close_connection(connection):
    """
    Close the database connection.
    :param connection: The SQLite database connection.
    :return: None
    """
    if connection:
        connection.close()


def create_tables():
    # Initialize SQLite database
    connection, cursor = initialize_database()

    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        category TEXT,
        country TEXT,
        currency TEXT,
        amount REAL,
        converted_amount_gbp REAL,
        rate_date TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS exchange_rates (
        currency TEXT PRIMARY KEY,
        rate_to_gbp REAL,
        rate_date TEXT
    )
    """)

    connection.commit()
    close_connection(connection)


def store_exchange_rates(currency, rate, rate_date):
    """
    Store exchange rates data in the database.
    :param currency: The currency code (e.g., 'USD', 'EUR').
    :param rate: The exchange rate data as a dictionary.
    :param rate_date: The date of the exchange rates.
    :return: None
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("""
    INSERT OR REPLACE INTO exchange_rates (currency, rate_to_gbp, rate_date)
    VALUES (?, ?, ?)
    """, (currency, 1 / rate, rate_date))

    connection.commit()
    close_connection(connection)


def store_expense(expense, converted_amount, rate_date):
    """
    Store expense data in the database.
    :param expense: The expense data as a dictionary.
    :param converted_amount: The amount converted to GBP.
    :param rate_date: The date of the exchange rates.
    :return: None
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("""
    INSERT INTO expenses (id, category, country, currency, amount, converted_amount_gbp, rate_date)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (expense["id"], expense["category"], expense["country"], expense["currency"],
          expense["amount"], converted_amount, rate_date))

    connection.commit()
    close_connection(connection)


def get_single_exchange_rate_from_db(currency):
    """
    Fetch the exchange rate for a given currency from the database.
    :param currency: The currency code (e.g., 'USD', 'EUR').
    :return: The exchange rate to GBP or None if not found.
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("SELECT rate_to_gbp FROM exchange_rates WHERE currency = ?", (currency,))
    rate_row = cursor.fetchone()

    close_connection(connection)

    if rate_row:
        return rate_row[0]
    else:
        return None


def get_expenses_from_db():
    """
    Fetch all expenses from the database.
    :return: A list of expenses.
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("SELECT * FROM expenses")
    expenses = cursor.fetchall()

    close_connection(connection)

    return expenses


def get_exchange_rates_from_db():
    """
    Fetch all exchange rates from the database.
    :return: A list of exchange rates.
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("SELECT * FROM exchange_rates")
    exchange_rates = cursor.fetchall()

    close_connection(connection)

    return exchange_rates


def clear_database():
    """
    Clear all data from the expenses and exchange_rates tables.
    :return: None
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    cursor.execute("DELETE FROM expenses")
    cursor.execute("DELETE FROM exchange_rates")

    connection.commit()
    close_connection(connection)


def process_expenses(expenses, rate_date):
    """
    Process and store expenses in the database.
    :param expenses: A list of expense dictionaries.
    :param rate_date: The date of the exchange rates.
    :return: None
    """
    # Initialize SQLite database
    connection, cursor = initialize_database()

    for expense in expenses:
        currency = expense["currency"]
        amount = expense["amount"]

        # Validate currency
        cursor.execute("SELECT rate_to_gbp FROM exchange_rates WHERE currency = ?", (currency,))
        rate_row = cursor.fetchone()
        if rate_row:
            rate_to_gbp = rate_row[0]
            converted_amount = round(amount * rate_to_gbp, 2)

            # Store expense in the database
            cursor.execute("""
            INSERT INTO expenses (id, category, country, currency, amount, converted_amount, rate_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (expense["id"], expense["category"], expense["country"], currency, amount, converted_amount, rate_date))
        else:
            print(f"Unsupported currency: {currency}")

    # Commit and close the database connection
    connection.commit()
    close_connection(connection)
