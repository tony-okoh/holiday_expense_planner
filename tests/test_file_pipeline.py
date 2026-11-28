import unittest
from unittest.mock import patch

from apps.file_pipeline import main


class TestFilePipeline(unittest.TestCase):

    @patch("apps.file_pipeline.log")
    @patch("apps.file_pipeline.move_invalid_expense_file_to_quarantine")
    @patch("apps.file_pipeline.process_expense_file_wrapper")
    def test_main_processes_files_when_exchange_rates_are_available(
        self,
        # mock_fetch_exchange_rates,
        mock_process_expense_file_wrapper,
        mock_move_invalid_file,
        mock_log,
    ):
        mock_process_expense_file_wrapper.return_value = (["processed.csv"], [])

        # Call the main function to execute the pipeline
        main()

        self.assertTrue(mock_process_expense_file_wrapper.called)
        self.assertFalse(mock_move_invalid_file.called)
        self.assertTrue(mock_log.call_args_list[0][0][0].startswith("Fetched exchange rates:"))
        self.assertIn("Pipeline executed successfully.", [call[0][0] for call in mock_log.call_args_list])


    @patch("apps.file_pipeline.log")
    @patch("apps.file_pipeline.move_invalid_expense_file_to_quarantine")
    @patch("apps.file_pipeline.process_expense_file_wrapper")
    @patch("apps.file_pipeline.fetch_exchange_rates")
    def test_main_moves_invalid_files_to_rejected_directory(
        self,
        mock_fetch_exchange_rates,
        mock_process_expense_file_wrapper,
        mock_move_invalid_file,
        mock_log,
    ):
        mock_fetch_exchange_rates.return_value = {"rates": {"USD": 1.3122}}
        invalid_file = "invalid_expense.csv"
        mock_process_expense_file_wrapper.return_value = (["processed.csv"], [invalid_file])

        main()

        mock_move_invalid_file.assert_called_once()
        call_kwargs = mock_move_invalid_file.call_args.kwargs
        self.assertEqual(call_kwargs["invalid_file_path"], invalid_file)
        self.assertIn("rejected_expense", str(call_kwargs["quarantine_dir"]))
        mock_log.assert_any_call(f"Invalid expense files found: {[invalid_file]}")

    @patch("apps.file_pipeline.log")
    @patch("apps.file_pipeline.process_expense_file_wrapper")
    @patch("apps.file_pipeline.fetch_exchange_rates")
    def test_main_stops_when_exchange_rates_cannot_be_fetched(
        self,
        mock_fetch_exchange_rates,
        mock_process_expense_file_wrapper,
        mock_log,
    ):
        mock_fetch_exchange_rates.return_value = None

        main()

        mock_process_expense_file_wrapper.assert_not_called()
        mock_log.assert_any_call("Failed to fetch exchange rates. Exiting...", level="ERROR")


if __name__ == "__main__":
    unittest.main()
