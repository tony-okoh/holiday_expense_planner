import unittest
from unittest.mock import patch, MagicMock
from apps.api_utils import fetch_exchange_rates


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