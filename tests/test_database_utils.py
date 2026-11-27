import unittest
from unittest.mock import patch, MagicMock
from apps.database_utils import (
    initialize_database,
    create_tables,
    store_exchange_rates,
    store_expense,
    get_single_exchange_rate_from_db,
    get_expenses_from_db,
    get_exchange_rates_from_db,
)


class TestDatabaseUtils(unittest.TestCase):

    @patch("apps.database_utils.sqlite3.connect")
    def test_initialize_database(self, mock_connect):
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection

        connection, cursor = initialize_database()
        self.assertEqual(connection, mock_connection)
        self.assertEqual(cursor, mock_cursor)

    @patch("apps.database_utils.initialize_database")
    def test_create_tables(self, mock_initialize):
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_initialize.return_value = (mock_connection, mock_cursor)

        create_tables()
        mock_cursor.execute.assert_called()

    @patch("apps.database_utils.initialize_database")
    def test_store_exchange_rates(self, mock_initialize):
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_initialize.return_value = (mock_connection, mock_cursor)

        store_exchange_rates("USD", 1.2, "2023-10-01")
        mock_cursor.execute.assert_called_with(
            "INSERT OR REPLACE INTO exchange_rates (currency, rate_to_gbp, rate_date) VALUES (?, ?, ?)",
            ("USD", 1 / 1.2, "2023-10-01"),
        )

    @patch("apps.database_utils.initialize_database")
    def test_store_expense(self, mock_initialize):
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_initialize.return_value = (mock_connection, mock_cursor)

        expense = {"id": 1, "category": "food", "country": "US", "currency": "USD", "amount": 100}
        store_expense(expense, 120, "2023-10-01")
        mock_cursor.execute.assert_called_with(
            "INSERT INTO expenses (id, category, country, currency, amount, converted_amount_gbp, rate_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (1, "food", "US", "USD", 100, 120, "2023-10-01"),
        )


if __name__ == "__main__":
    unittest.main()