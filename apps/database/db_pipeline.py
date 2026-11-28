from apps.database import database_utils as db_utils
from apps.api_utils import fetch_exchange_rates


def main():
    """
    Main function to execute the pipeline.
    Steps:
    1. Create tables in the database.
    2. Fetch exchange rates from the API and store them in the database.
    3. Define expenses (example data) and process them to store in the database.
    """
    # Create tables in the database
    db_utils.create_tables()

    # Fetch and store exchange rates
    response = fetch_exchange_rates()
    print("Fetched exchange rates:", response)
    if response:
        rates_data = response["rates"]
        rate_date = response["date"]
        for currency, rate in rates_data.items():
            db_utils.store_exchange_rates(currency, rate, rate_date)
    else:
        print("Failed to fetch exchange rates. Exiting...")
        return

    # Process and store expenses
    # db_utils.process_expenses(expenses, rate_date)

    print("Pipeline executed successfully.")


if __name__ == "__main__":
    main()
