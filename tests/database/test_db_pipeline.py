import unittest
from unittest.mock import patch, MagicMock
from apps.database.db_pipeline import main


class TestPipeline(unittest.TestCase):

    @patch("apps.pipeline.db_utils")
    @patch("apps.pipeline.fetch_exchange_rates")
    def test_main_success(self, mock_fetch_exchange_rates, mock_db_utils):
        mock_fetch_exchange_rates.return_value = {
            "rates": {"USD": 1.2, "EUR": 1.1},
            "date": "2023-10-01",
        }

        mock_db_utils.create_tables = MagicMock()
        mock_db_utils.store_exchange_rates = MagicMock()
        mock_db_utils.process_expenses = MagicMock()

        main()

        mock_db_utils.create_tables.assert_called_once()
        mock_fetch_exchange_rates.assert_called_once()
        mock_db_utils.store_exchange_rates.assert_any_call("USD", 1.2, "2023-10-01")
        mock_db_utils.process_expenses.assert_called_once()

    @patch("apps.pipeline.fetch_exchange_rates")
    def test_main_failure(self, mock_fetch_exchange_rates):
        mock_fetch_exchange_rates.return_value = None

        with self.assertLogs(level="INFO") as log:
            main()
            self.assertIn("Failed to fetch exchange rates. Exiting...", log.output)


if __name__ == "__main__":
    unittest.main()