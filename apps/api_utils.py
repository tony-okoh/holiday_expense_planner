import requests

from constants.project_constants import API_URL


def fetch_exchange_rates():
    """
    Fetch exchange rates from the API.
    :return: A dictionary containing exchange rates if successful, None otherwise.
    """
    response = requests.get(
        API_URL,
        params={"base": "GBP"},
        timeout=10,
    )

    if response.status_code == 200:
        return response.json()

    print(f"Failed to fetch exchange rates: {response.status_code}")
    print(response.text[:500])
    return None
