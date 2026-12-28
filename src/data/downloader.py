import pandas as pd
import yfinance as yf

from src.data.preprocessing import preprocess_prices


def download_prices(tickers: list[str], period: str = "1y") -> pd.DataFrame:
    """Download historical daily closing prices from Yahoo Finance."""

    # Validate the selected financial instruments
    if len(tickers) != 3:
        raise ValueError("Exactly three instruments are required.")

    if len(set(tickers)) != 3:
        raise ValueError("Financial instruments must be distinct.")

    # Download financial data
    try:
        data = yf.download(
            tickers=tickers,
            period=period,
            interval="1d",
            auto_adjust=True,
            progress=False,
            timeout=15,
        )

    except Exception as error:
        raise RuntimeError("Unable to download financial data.") from error

    # Check that data was downloaded
    if data is None or data.empty:
        raise RuntimeError("No financial data was downloaded.")

    # Extract closing prices
    if "Close" not in data.columns.get_level_values(0):
        raise RuntimeError("Closing prices are unavailable.")

    prices = data["Close"]

    # Verify that all requested instruments are available
    for ticker in tickers:
        if ticker not in prices.columns:
            raise RuntimeError(f"Missing instrument: {ticker}")

        if prices[ticker].isna().all():
            raise RuntimeError(f"No data available for {ticker}")

    # Return the instruments in the requested order
    return prices[tickers]


def load_market_data(tickers: list[str], period: str = "1y") -> pd.DataFrame:
    """Download, clean and validate financial data."""

    prices = download_prices(tickers, period)

    return preprocess_prices(prices)


if __name__ == "__main__":
    tickers = ["BNP.PA", "GLE.PA", "^FCHI"]

    try:
        prices = load_market_data(tickers)

        print("\nFinancial data successfully retrieved.")

        print("\nFirst five observations:")
        print(prices.head())

        print("\nLast five observations:")
        print(prices.tail())

        print("\nDataset dimensions:")
        print(prices.shape)

        print("\nMissing values:")
        print(prices.isna().sum())

        print("\nHistorical period:")
        print(prices.index.min())
        print(prices.index.max())

    except (ValueError, RuntimeError) as error:
        print(f"Error: {error}")
        raise SystemExit(1) from error
