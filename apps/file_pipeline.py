from pathlib import Path

from apps.file_utils import move_invalid_expense_file_to_quarantine, process_expense_file_wrapper
from apps.api_utils import fetch_exchange_rates, log

# Resolve the current user's Documents directory
DOCUMENTS_DIR = Path.home() / "Documents"

# Application-specific data directory
LOCAL_DATA_DIR = DOCUMENTS_DIR / "holiday_expense_planner"

# Input and output locations
INPUT_DIR = LOCAL_DATA_DIR / "holiday_expense"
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
    log("Fetched exchange rates:", fetched_rates)
    if fetched_rates:
        # Process and store expenses
        processed_expense_files, invalid_files = process_expense_file_wrapper(input_dir=INPUT_DIR,
                                                                              processed_dir=PROCESSED_DIR,
                                                                              fetched_rates=fetched_rates)
        if invalid_files:
            log(f"Invalid expense files found: {invalid_files}")
            for invalid_file in invalid_files:
                move_invalid_expense_file_to_quarantine(
                    invalid_file_path=invalid_file,
                    quarantine_dir=REJECTED_DIR,
                )
        else:
            log("No invalid expense files.")
    else:
        log("Failed to fetch exchange rates. Exiting...", level="ERROR")
        return

    log("Pipeline executed successfully.")


if __name__ == "__main__":
    main()
