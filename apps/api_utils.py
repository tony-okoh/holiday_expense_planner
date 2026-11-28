import requests

from constants.project_constants import API_URL


def log(message, level="INFO"):
    """
    Log a message to the console.
    :param message: The message to log.
    :param level: The log level (default is "INFO").
    :return: None
    """
    print(f"{level}: {message}")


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
        log("Successfully fetched exchange rates.", level="INFO")
        return response.json()

    log(f"Failed to fetch exchange rates: {response.status_code}", level="ERROR")
    log(f"DEBUG: {response.text[:500]}", level="ERROR")
    return None
