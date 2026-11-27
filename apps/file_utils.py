import pandas as pd

from constants.project_constants import EXPECTED_INPUT_EXPENSE_COLUMNS


def create_directories(input_dir, processed_dir, rejected_dir):
    """Create required application directories."""
    for directory in [input_dir, processed_dir, rejected_dir]:
        directory.mkdir(parents=True, exist_ok=True)


def get_input_expense_files(input_dir):
    """
    Get a list of input expense files - the expense files are expected to be in CSV format.
    :param input_dir: Directory to look for input expense files.
    :return: List of input expense files.
    """
    return list(input_dir.glob("*.csv"))


def does_expense_file_exist(file_path):
    """
    Check if the expense file exists in the input directory.
    :param file_path: Path of the expense file to check.
    :return: True if the file exists, False otherwise.
    """
    return file_path.exists()


def validate_input_expense_file(input_file_df):
    """
    Validate the expense file to ensure it has the expected columns.
    :param input_file_df: The DataFrame of the input expense file.
    :return: True if the file is valid, False otherwise.
    """
    expected_columns = EXPECTED_INPUT_EXPENSE_COLUMNS

    actual_columns = set(input_file_df.columns)
    if not expected_columns.issubset(actual_columns):
        raise ValueError(f"The expense file is missing expected columns. "
                         f"Expected: {expected_columns}, Found: {actual_columns}")
    return True


def move_processed_file_to_target(file_path):
    """
    Move the processed expense file to the processed expense directory.
    :param file_path: Path of the file to move.
    :return: None
    """
    file_path.rename(file_path)








def process_expense_file_wrapper(input_dir, fetched_rates):
    """
    Process the expense file to convert rates and populate the expense data.
    :param input_dir: Path of the expense file to process.
    :param fetched_rates: Dictionary containing fetched exchange rates.
    :return: DataFrame with processed expense data or None if an error occurs.
    """
    try:
        # Get the expense files
        input_expense_files = get_input_expense_files(input_dir=input_dir)
        for input_expense_file in input_expense_files:
            processed_expense_file = None
            if not does_expense_file_exist(input_expense_file):
                raise FileNotFoundError("Expense file does not exist in the input directory.")

            # Read the expense file
            df = pd.read_csv(input_expense_file)
            print(f"Processing expense file: {input_expense_file}")
            print(df.head())

            # Validate the expense file
            is_valid = validate_input_expense_file(input_expense_file)
            if is_valid:
                # Process the expense file to convert rates and populate the expense data
                rates_data = fetched_rates["rates"]
                rate_date = fetched_rates["date"]
                for currency, rate in rates_data.items():
                    df = df["GBP_rate"] = rate
                    df = df["Amount_in_GBP"] = df["amount"] * rate
                    df = df["rate_date"] = rate_date
                    processed_expense_file = df.to_csv(df, index=False)

                return processed_expense_file

    except Exception as e:
        print(f"Error processing expense file(s): {e}")
        return None


def store_processed_expense_file(processed_expense_file, invalid_expense_file,
                                 processed_file_path, quarantine_file_path):
    """
    Store the processed expense file in the processed file path.
    For invalid files, move them to the quarantine file path.
    :param processed_expense_file: The processed expense file to store.
    :param invalid_expense_file: The invalid expense file to move to quarantine.
    :param processed_file_path: Path to store the processed expense file.
    :param quarantine_file_path: Path to store the rejected expense file.
    :return: None
    """
    if processed_expense_file:
        # Move the valid file to the processed directory
        move_processed_file_to_target(processed_file_path)
        print(f"Processed and stored expense file: {processed_file_path}")
    if invalid_expense_file:
        # Move the invalid file to the rejected directory
        move_processed_file_to_target(quarantine_file_path)
        print(f"Rejected expense file: {processed_file_path.name}. Reason: {e}")
