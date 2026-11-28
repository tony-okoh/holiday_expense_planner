import tempfile
import unittest
import pandas as pd
from pathlib import Path

from apps.file_utils import (
    create_directory,
    does_expense_file_exist,
    get_input_expense_files,
    process_expense_file_wrapper,
    validate_input_expense_file,
)


class TestFileUtils(unittest.TestCase):

    def setUp(self):
        """Create a fresh temporary directory for each test."""
        self._temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = Path(self._temp_dir.name)
        self.holiday_expense_dir = self.base_dir / "holiday_expense_planner"
        self.holiday_expense_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        """Remove the temporary directory after each test."""
        self._temp_dir.cleanup()

    @staticmethod
    def create_expense_csv(input_dir):
        input_dir.mkdir(parents=True, exist_ok=True)

        file_path = input_dir / "holiday_expense.csv"
        pd.DataFrame(
            {
                "country": ["USA"],
                "category": ["Hotel"],
                "currency": ["USD"],
                "amount": [100.0],
            }
        ).to_csv(file_path, index=False)

        return input_dir, file_path

    @staticmethod
    def fetched_rates():
        return {'amount': 1.0, 'base': 'GBP', 'date': '2026-11-27',
                'rates': {
                    'AUD': 1.9677,
                    'EUR': 1.1975,
                    'JPY': 209.34,
                    'USD': 1.3122,
                    'ZAR': 22.747
                }
                }

    def test_create_directory_creates_missing_directory(self):
        directory = self.holiday_expense_dir / "processed"

        create_directory(directory)

        self.assertTrue(directory.exists())
        self.assertTrue(directory.is_dir())

    def test_create_directory_does_not_fail_for_existing_directory(self):
        directory = self.holiday_expense_dir / "processed"
        directory.mkdir()

        create_directory(directory)

        self.assertTrue(directory.exists())
        self.assertTrue(directory.is_dir())

    def test_get_input_expense_files_returns_only_csv_files(self):
        input_dir = self.holiday_expense_dir / "holiday_expense"
        input_dir.mkdir()

        csv_file = input_dir / "holiday_expense.csv"
        csv_file.touch()

        text_file = input_dir / "notes.txt"
        text_file.touch()

        files = get_input_expense_files(input_dir)

        self.assertEqual(files, [csv_file])

    def test_get_input_expense_files_returns_empty_list_for_no_files(self):
        input_dir = self.holiday_expense_dir / "empty_input"
        input_dir.mkdir()

        self.assertEqual(get_input_expense_files(input_dir), [])

    def test_does_expense_file_exist_returns_true_for_existing_file(self):
        file_path = self.holiday_expense_dir / "holiday_expense.csv"
        file_path.touch()

        self.assertTrue(does_expense_file_exist(file_path))

    def test_does_expense_file_exist_returns_false_for_missing_file(self):
        file_path = self.holiday_expense_dir / "missing.csv"

        self.assertFalse(does_expense_file_exist(file_path))

    def test_validate_input_expense_file_accepts_expected_columns(self):
        df = pd.DataFrame(
            {
                "country": ["USA"],
                "category": ["Hotel"],
                "currency": ["USD"],
                "amount": [100.0],
            }
        )

        self.assertTrue(validate_input_expense_file(df))

    def test_validate_input_expense_file_rejects_missing_columns(self):
        df = pd.DataFrame(
            {
                "date": ["2026-11-01"],
                "amount": [100.0],
            }
        )

        with self.assertRaises(ValueError) as context:
            validate_input_expense_file(df)

        self.assertIn("missing expected columns", str(context.exception))

    def test_process_expense_file_wrapper_processes_valid_file(self):
        input_dir, _ = self.create_expense_csv(input_dir=self.holiday_expense_dir/ "holiday_expense")
        processed_dir = self.holiday_expense_dir / "processed"

        processed, invalid = process_expense_file_wrapper(
            input_dir,
            processed_dir,
            self.fetched_rates(),
        )
        actual_processed_df = pd.read_csv(processed[0])

        expected_dataframe = pd.DataFrame(
            {
                "country": ["USA"],
                "category": ["Hotel"],
                "currency": ["USD"],
                "amount": [100.0],
                "GBP_rate": [0.762079],
                "Amount_in_GBP": [76.21],
                "rate_date": ["2026-11-27"],
            }
        )

        pd.testing.assert_frame_equal(actual_processed_df, expected_dataframe)

    def test_process_expense_file_wrapper_returns_none_for_invalid_file(self):
        input_dir, _ = self.create_expense_csv(input_dir=self.holiday_expense_dir / "holiday_expense")
        processed_dir = self.holiday_expense_dir / "processed"

        # Create an invalid CSV file (missing required columns)
        invalid_file_path = input_dir / "invalid_expense.csv"
        pd.DataFrame(
            {
                "date": ["2026-11-01"],
                "amount": [100.0],
            }
        ).to_csv(invalid_file_path, index=False)

        processed, invalid = process_expense_file_wrapper(
            input_dir,
            processed_dir,
            self.fetched_rates(),
        )

        self.assertEqual(len(invalid), 1)
        self.assertEqual(len(processed), 1)  # The valid file should still be processed
