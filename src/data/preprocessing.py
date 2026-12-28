import numpy as np
import pandas as pd


def preprocess_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate financial price data."""

    # Check that the dataset is not empty
    if prices.empty:
        raise ValueError("The dataset is empty.")

    # Work on a copy of the original dataset
    cleaned_prices = prices.copy()

    # Convert the index to datetime
    cleaned_prices.index = pd.to_datetime(cleaned_prices.index)

    # Check for invalid or duplicate dates
    if cleaned_prices.index.hasnans:
        raise ValueError("Invalid dates detected.")

    if cleaned_prices.index.has_duplicates:
        raise ValueError("Duplicate dates detected.")

    # Sort observations chronologically
    cleaned_prices = cleaned_prices.sort_index()

    # Convert prices to numeric values
    cleaned_prices = cleaned_prices.apply(pd.to_numeric, errors="raise")

    # Reject infinite or non-positive prices
    if np.isinf(cleaned_prices.to_numpy()).any():
        raise ValueError("Infinite prices detected.")

    if (cleaned_prices <= 0).any().any():
        raise ValueError("Invalid non-positive prices detected.")

    # Keep only common trading dates
    cleaned_prices = cleaned_prices.dropna(how="any")

    # Check that enough observations remain
    if len(cleaned_prices) < 2:
        raise ValueError("Insufficient common trading dates.")

    return cleaned_prices
