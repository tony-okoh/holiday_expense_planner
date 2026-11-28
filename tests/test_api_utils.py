import unittest
from unittest.mock import patch, MagicMock
from apps.api_utils import apply_exchange_rate_conversions, fetch_exchange_rates


class TestApiUtils(unittest.TestCase):

    @patch("apps.api_utils.requests.get")
    def test_fetch_exchange_rates_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"rates": {"USD": 1.2}, "date": "2023-10-01"}
        mock_get.return_value = mock_response

        result = fetch_exchange_rates()
        self.assertIsNotNone(result)
        self.assertIn("rates", result)
        self.assertEqual(result["rates"]["USD"], 1.2)

    @patch("apps.api_utils.requests.get")
    def test_fetch_exchange_rates_failure(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_get.return_value = mock_response

        result = fetch_exchange_rates()
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()



import pandas as pd



class TestApplyExchangeRateConversions(unittest.TestCase):

    def test_converts_multiple_currencies_to_gbp(self):
        df = pd.DataFrame(
            {
                "country": ["USA", "Germany", "UK"],
                "category": ["Hotel", "Food", "Transport"],
                "currency": ["USD", "EUR", "GBP"],
                "amount": [100.0, 50.0, 80.0],
            }
        )

        fetched_rates = {'amount': 1.0, 'base': 'GBP', 'date': '2026-11-27',
                         'rates': {
                                    'AUD': 1.9677,
                                    'EUR': 1.1975,
                                    'JPY': 209.34,
                                    'USD': 1.3122,
                                    'ZAR': 22.747
                         }
                         }

        actual_df = apply_exchange_rate_conversions(df, fetched_rates)

        expected_df = pd.DataFrame(
            {
                "country": ["USA", "Germany", "UK"],
                "category": ["Hotel", "Food", "Transport"],
                "currency": ["USD", "EUR", "GBP"],
                "amount": [100.0, 50.0, 80.0],
                "GBP_rate": [0.762079, 0.835073, 1.0],
                "Amount_in_GBP": [76.21, 41.75, 80.0],
                "rate_date": ["2026-11-27", "2026-11-27", "2026-11-27"]
            }
        )

        pd.testing.assert_frame_equal(actual_df, expected_df, check_dtype=False, check_like=True)

    def test_raises_error_for_missing_currency_rate(self):
        df = pd.DataFrame(
            {
                "country": ["Japan"],
                "category": ["Hotel"],
                "currency": ["JPY"],
                "amount": [1000.0],
            }
        )

        fetched_rates = {'amount': 1.0, 'base': 'GBP', 'date': '2026-11-27',
                         'rates': {
                                    'EUR': 1.1975,
                                    'USD': 1.3122,
                         }
                         }

        with self.assertRaises(ValueError) as context:
            apply_exchange_rate_conversions(df, fetched_rates)

        self.assertIn("Missing exchange rates", str(context.exception))
        self.assertIn("JPY", str(context.exception))

    def test_raises_error_for_zero_rate(self):
        df = pd.DataFrame(
            {
                "currency": ["USD"],
                "amount": [100.0],
            }
        )

        fetched_rates = {
            "date": "2026-11-26",
            "rates": {"USD": 0},
        }

        with self.assertRaises(ValueError) as context:
            apply_exchange_rate_conversions(df, fetched_rates)

        self.assertIn("Invalid exchange rate for USD", str(context.exception))

    def test_raises_error_for_negative_rate(self):
        df = pd.DataFrame(
            {
                "currency": ["USD"],
                "amount": [100.0],
            }
        )

        fetched_rates = {
            "date": "2026-11-26",
            "rates": {"USD": -1.25},
        }

        with self.assertRaises(ValueError) as context:
            apply_exchange_rate_conversions(df, fetched_rates)

        self.assertIn("Invalid exchange rate for USD", str(context.exception))

    def test_raises_error_for_non_numeric_rate(self):
        df = pd.DataFrame(
            {
                "currency": ["USD"],
                "amount": [100.0],
            }
        )

        fetched_rates = {
            "date": "2026-11-26",
            "rates": {"USD": "1.25"},
        }

        with self.assertRaises(ValueError) as context:
            apply_exchange_rate_conversions(df, fetched_rates)

        self.assertIn("Invalid exchange rate for USD", str(context.exception))

    def test_raises_error_for_boolean_rate(self):
        df = pd.DataFrame(
            {
                "currency": ["USD"],
                "amount": [100.0],
            }
        )

        fetched_rates = {
            "date": "2026-11-26",
            "rates": {"USD": True},
        }

        with self.assertRaises(ValueError) as context:
            apply_exchange_rate_conversions(df, fetched_rates)

        self.assertIn("Invalid exchange rate for USD", str(context.exception))

    def test_gbp_expense_is_unchanged(self):
        df = pd.DataFrame(
            {
                "currency": ["GBP"],
                "amount": [100.0],
            }
        )

        fetched_rates = {
            "date": "2026-11-26",
            "rates": {},
        }

        result = apply_exchange_rate_conversions(df, fetched_rates)

        self.assertEqual(result["GBP_rate"].iloc[0], 1.0)
        self.assertEqual(result["Amount_in_GBP"].iloc[0], 100.0)