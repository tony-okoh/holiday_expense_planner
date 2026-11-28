# Currency Exchange and Holiday Expense Tracker

A Python data pipeline that fetches daily currency exchange rates, validates holiday expense CSV files, converts amounts to GBP, and moves invalid files to quarantine. The project also contains SQLite utilities for storing exchange rates and expenses.

## Features

- Fetches the latest exchange rates from the Frankfurter API.
- Reads expense records from CSV files.
- Validates required CSV columns.
- Converts expense amounts from a foreign currency to GBP.
- Writes processed files to a dedicated output directory.
- Moves malformed or unsupported expense files to a rejected/quarantine directory.
- Stores exchange rates and expense records in SQLite.
- Includes unit tests for API, file, pipeline, and database utilities.

## How It Works

### File pipeline

1. `apps/file_pipeline.py` requests the latest exchange rates.
2. It scans the input directory for CSV files.
3. Every file is checked for the required columns:
   - `country`
   - `category`
   - `currency`
   - `amount`
4. Currency codes are normalised to uppercase and converted to GBP.
5. Valid files are written to the processed directory with a timestamp in the filename.
6. Invalid files are moved to the rejected directory with a timestamp in the filename.

If exchange rates cannot be fetched, the pipeline stops safely and logs an error.

### Currency conversion

Frankfurter returns values representing foreign currency units per GBP. The application converts these values into GBP per unit of foreign currency:

```text
GBP rate = 1 / foreign currency units per GBP
Amount in GBP = expense amount × GBP rate
```

For example, if `USD = 1.3122`, the GBP rate is approximately `0.7621`.

## Requirements

- Python 3.10 or newer
- Internet access for the Frankfurter API
- The following Python packages:
  - `pandas`
  - `requests`
  - `pytest` (for tests)

## Installation

Clone the repository and install the required packages:

```bash
git clone <repository-url>
cd holiday_expense_planner
python -m pip install pandas requests pytest
```

For a clean development environment, a virtual environment is recommended:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install pandas requests pytest
```

## Expense File Format

Place input CSV files in:

```text
~/Documents/holiday_expense_planner/holiday_expense
```

Each CSV must contain these columns:

| Column     | Description                    | Example |
|------------|--------------------------------|---------|
| `country`  | Destination or expense country | USA     |
| `category` | Expense category               | Hotel   |
| `currency` | Three-letter ISO currency code | USD     |
| `amount`   | Expense amount                 | 100.00  |

Example `expenses.csv`:

```csv
country,category,currency,amount
USA,Hotel,USD,100.00
USA,Food,USD,50.00
USA,Transport,USD,30.00
Germany,Food,EUR,50.50
Germany,Transport,EUR,20.00
Germany,Hotel,EUR,120.00
```

Processed CSVs include:

- `GBP_rate`
- `Amount_in_GBP`
- `rate_date`

## Running the File Pipeline

From the project root, run:

```bash
python apps/file_pipeline.py
```

The pipeline uses the following directories:

| Purpose                | Location                                                        |
|------------------------|-----------------------------------------------------------------|
| Input files            | `~/Documents/holiday_expense_planner/holiday_expense`           |
| Processed files        | `~/Documents/holiday_expense_planner/processed_holiday_expense` |
| Rejected/invalid rates | `~/Documents/holiday_expense_planner/rejected`                  |

Processed filenames include a timestamp, for example:

```text
expenses_20261128_143015.csv
```

## Running the Database Pipeline - PENDING DEVELOPMENT

The database pipeline can also be run directly:

```bash
python apps/db_pipeline.py
```

This creates the required SQLite tables and stores the latest exchange rates. The SQLite database is located at:

```text
database/holiday_expenses.db
```

Database tables include:

- `exchange_rates`: currency codes, GBP conversion rates, and rate dates.
- `expenses`: category, country, currency, original amount, GBP amount, and rate date.

## Project Structure

```text
holiday_expense_planner/
├── apps/
│   ├── api_utils.py          # API requests and GBP conversion helpers
│   ├── database/
│   │   ├── db_pipeline.py    # Database pipeline entry point
│   │   └── database_utils.py # SQLite initialisation and CRUD helpers
│   ├── file_pipeline.py      # File-processing pipeline entry point
│   └── file_utils.py         # CSV validation and file processing helpers
├── constants/
│   └── project_constants.py  # API URL and expected input columns
├── database/
│   └── holiday_expenses.db   # SQLite database
├── tests/
│   ├── test_api_utils.py
│   ├── database/
│   │   ├── test_database_utils.py
│   │   └── test_db_pipeline.py
│   ├── test_file_pipeline.py
│   └── test_file_utils.py
└── README.md
```

## Running Tests

Run the complete test suite from the project root:

```bash
python -m pytest
```

Run an individual test module:

```bash
python -m pytest tests/test_file_pipeline.py
```

Run tests with verbose output:

```bash
python -m pytest -v
```

## Logging and Errors

The application prints `INFO` and `ERROR` messages directly to the console. Common outcomes include:

- A successful API response.
- Missing or malformed input columns.
- Missing exchange rates for an expense currency.
- An API or network failure.
- Successful processing or quarantine of a file.

## API

Exchange-rate data is retrieved from:

```text
https://api.frankfurter.dev/v1/latest
```

Requests use `GBP` as the base currency. The exchange rate service may be unavailable or may not provide every currency requested by an expense file.

## Notes

- Run commands from the repository root so local imports resolve correctly.
- Use a three-letter currency code for each expense.
- Unsupported currencies or currencies without an API rate will cause that expense file to be considered invalid during file processing.
