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


def apply_exchange_rate_conversions(df, fetched_rates):
    """
    Apply exchange rate conversions to the expense DataFrame.
    :param df: The DataFrame containing expense data.
    :param fetched_rates: A dictionary containing exchange rates and the date.
    :return: A new DataFrame with converted amounts in GBP.
    """
    # Convert API rates into GBP per unit of foreign currency.
    # Frankfurter returns foreign currency units per GBP.
    gbp_rates = {"GBP": 1.0}

    rates_data = fetched_rates["rates"]
    rate_date = fetched_rates["date"]

    for currency, rate in rates_data.items():
        # Prevent invalid rates from entering the conversion dictionary.
        if not isinstance(rate, (int, float)) or isinstance(rate, bool) or rate <= 0:
            raise ValueError(f"Invalid exchange rate for {currency}: {rate}")

        gbp_rates[currency.upper()] = 1 / rate

    # Normalise currency codes before mapping.
    df["currency"] = df["currency"].str.strip().str.upper()

    # Map each expense to its corresponding GBP conversion rate.
    df["GBP_rate"] = df["currency"].map(gbp_rates)

    # Identify currencies without an available exchange rate.
    missing_rates = df["GBP_rate"].isnull()

    if missing_rates.any():
        missing_currencies = df.loc[missing_rates, "currency"].unique().tolist()

        raise ValueError(
            f"Missing exchange rates for currencies: {missing_currencies}"
        )

    # Calculate the GBP equivalent of each expense.
    df["Amount_in_GBP"] = (df["amount"] * df["GBP_rate"]).round(2)

    df["rate_date"] = rate_date

    return df
