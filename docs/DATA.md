# MarketPulse - Data Acquisition and Preprocessing

## 1. Objective

This module retrieves, cleans and validates historical financial
data for the MarketPulse application.

It provides a consistent dataset for the financial analytics
module and the interactive Dash dashboard.

## 2. Financial Instruments

| Instrument | Ticker | Market | Role |
|---|---|---|---|
| BNP Paribas | BNP.PA | Euronext Paris | Asset A |
| Société Générale | GLE.PA | Euronext Paris | Asset B |
| CAC 40 | ^FCHI | Euronext Paris | Benchmark |

## 3. Data Source and Specifications

- Source: Yahoo Finance
- Library: yfinance
- Historical period: One year
- Frequency: Daily
- Currency of equities: EUR
- Benchmark unit: Index points
- Price field: Adjusted or comparable closing prices
- Output format: pandas DataFrame

The auto_adjust parameter is enabled to account for corporate
actions when adjustment data is available.

The standard CAC 40 is a price index and should not be confused
with a total return index.

## 4. Module Architecture

- downloader.py: Financial data acquisition.
- preprocessing.py: Data cleaning and validation.
- test_downloader.py: Offline acquisition tests.
- test_preprocessing.py: Data quality tests.

## 5. Data Processing Pipeline

1. Validate the selected financial instruments.
2. Download historical financial data.
3. Extract closing prices.
4. Verify that all instruments are available.
5. Convert and sort trading dates.
6. Detect duplicate dates.
7. Validate numerical prices.
8. Remove incomplete observations.
9. Return three aligned financial time series.

Missing observations are removed rather than replaced with
artificial prices.

## 6. Usage

Install the required dependencies:

```bash
python -m pip install yfinance pandas numpy pytest ruff
```

Import the main function:

```python
from src.data.downloader import load_market_data

tickers = ["BNP.PA", "GLE.PA", "^FCHI"]

prices = load_market_data(tickers, period="1y")

print(prices.head())
```

The returned DataFrame contains three ticker columns and a
chronologically sorted DatetimeIndex.

## 7. Data Validation Results

The local acquisition performed on December 28, 2026,
produced the following results:

| Metric | Result |
|---|---|
| First observation | 2025-12-24 |
| Last observation | 2026-12-24 |
| Trading-date observations | 256 |
| Financial instruments | 3 |
| Total price observations | 768 |
| Missing values | 0 |
| Removed observations | 0 |

## 8. Error Handling

The module handles:

- Invalid number of instruments.
- Duplicate tickers.
- Network or download failures.
- Empty datasets.
- Missing financial instruments.
- Invalid or duplicate dates.
- Negative, zero or infinite prices.
- Insufficient common observations.

## 9. Automated Testing

Run the tests from the repository root:

```bash
python -m pytest -q
```

The module contains 16 automated tests:

- 7 acquisition tests.
- 9 preprocessing tests.

Yahoo Finance responses are simulated with pytest monkeypatch,
allowing tests to run without an internet connection.

## 10. Code Quality

```bash
ruff check src/data tests
ruff format --check src/data tests
```

## 11. Limitations

- Yahoo Finance availability is not guaranteed.
- Downloaded prices depend on the provider's data quality.
- The one-year period is dynamic and changes over time.
- Dates missing from all three downloaded series cannot be
  detected solely through DataFrame alignment.
- Local tests were performed using Python 3.13.
  Compatibility with Python 3.12 must be verified during CI.