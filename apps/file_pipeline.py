from pathlib import Path

from apps import file_utils
from apps.api_utils import fetch_exchange_rates

# Resolve the current user's Documents directory
DOCUMENTS_DIR = Path.home() / "Documents"

# Application-specific data directory
LOCAL_DATA_DIR = DOCUMENTS_DIR / "holiday_expense_planner"

# Input and output locations
INPUT_DIR = LOCAL_DATA_DIR / "input_holiday_expense"
PROCESSED_DIR = LOCAL_DATA_DIR / "processed_holiday_expense"
REJECTED_DIR = LOCAL_DATA_DIR / "rejected_expense"


def main():
    """
    Main function to execute the pipeline.
    Steps:
    1. Create tables in the database.
    2. Fetch exchange rates from the API and store them in the database.
    3. Define expenses (example data) and process them to store in the database.
    """
    # Fetch and store exchange rates
    fetched_rates = fetch_exchange_rates()
    print("Fetched exchange rates:", fetched_rates)
    if fetched_rates:
        # Process and store expenses
        processed_expense_file = file_utils.process_expense_file_wrapper(INPUT_DIR, fetched_rates)
        if processed_expense_file:
            file_utils.store_processed_expense_file(
                processed_expense_file,
                None,
                PROCESSED_DIR,
                REJECTED_DIR,
            )
        else:
            print("No valid expense files to process.")
    else:
        print("Failed to fetch exchange rates. Exiting...")
        return

    print("Pipeline executed successfully.")


if __name__ == "__main__":
    main()
