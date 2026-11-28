import pandas as pd

from apps.api_utils import apply_exchange_rate_conversions, log
from constants.project_constants import EXPECTED_INPUT_EXPENSE_COLUMNS


def create_directory(dir_name):
    """Ensure the required application directory exists."""
    dir_name.mkdir(parents=True, exist_ok=True)
    log(f"Directory ensured: {dir_name}")


def get_input_expense_files(input_dir):
    """
    Get a list of input expense files - the expense files are expected to be in CSV format.
    :param input_dir: Directory to look for input expense files.
    :return: List of input expense files.
    """
    file_list = list(input_dir.glob("*.csv"))
    log(f"Found {len(file_list)} expense file(s) in the input directory: {input_dir}")
    return file_list


def does_expense_file_exist(file_path):
    """
    Check if the expense file exists in the input directory.
    :param file_path: Path of the expense file to check.
    :return: True if the file exists, False otherwise.
    """
    if file_path.exists():
        log(f"Expense file exists: {file_path}")
        return True
    else:
        log(f"Expense file does not exist: {file_path}", level="ERROR")
        return False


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
    log(f"Expense file is valid with expected columns: {expected_columns}")
    return True


def move_processed_file_to_target(file_path, target_path):
    """
    Move the processed expense file to the target directory.
    :param file_path: Path of the processed expense file to move.
    :param target_path: Path of the target directory to move the file to.
    """
    file_path.rename(target_path)


def process_expense_file_wrapper(input_dir, processed_dir, fetched_rates):
    """
    Process expense files, convert amounts to GBP, and write the results
    directly to the processed directory.
    :param input_dir: Directory containing the input expense files.
    :param processed_dir: Directory to store the processed expense files.
    :param fetched_rates: Dictionary containing exchange rates and the date.
    :return: A tuple containing lists of processed files and invalid files.
    """
    processed_files = []
    invalid_files = []

    input_expense_files = get_input_expense_files(input_dir)

    for input_expense_file in input_expense_files:
        try:
            if not does_expense_file_exist(input_expense_file):
                raise FileNotFoundError(
                    f"Expense file does not exist: {input_expense_file}"
                )

            # Read the input expense file into a DataFrame and validate its structure
            df = pd.read_csv(input_expense_file)
            validate_input_expense_file(df)

            # Apply exchange rate conversions to the DataFrame
            processed_df = apply_exchange_rate_conversions(df=df, fetched_rates=fetched_rates)

            # Ensure the processed directory exists before saving the file
            create_directory(processed_dir)

            # Append a timestamp to the processed file name to avoid overwriting existing files
            now = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
            processed_file_path = processed_dir / f"{input_expense_file.stem}_{now}.csv"

            # Save the processed DataFrame to the processed directory as a CSV file
            processed_df.to_csv(processed_file_path, index=False)

            # Append the processed file path to the list of processed files
            processed_files.append(processed_file_path)

        except Exception as e:
            log(f"Invalid expense file: {input_expense_file}. Reason: {e}")
            invalid_files.append(input_expense_file)

    return processed_files, invalid_files


def move_invalid_expense_file_to_quarantine(invalid_file_path, quarantine_dir):
    """
    Move an invalid input expense file to the quarantine directory.
    :param invalid_file_path: Path of the invalid expense file to move.
    :param quarantine_dir: Directory to move the invalid expense file to.
    """
    # Ensure the quarantine directory exists before moving the file
    create_directory(quarantine_dir)

    now = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
    quarantine_path = quarantine_dir / f"{invalid_file_path.stem}_{now}.csv"
    move_processed_file_to_target(invalid_file_path, quarantine_path)

    log(f"Moved invalid expense file to quarantine: {quarantine_path}")
