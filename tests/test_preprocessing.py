import numpy as np
import pandas as pd
import pytest

from src.data.preprocessing import preprocess_prices


@pytest.fixture
def sample_prices():
    """Create fictional financial data for offline testing."""

    return pd.DataFrame(
        {
            "BNP.PA": [75.0, 76.0, 77.0],
            "GLE.PA": [65.0, 66.0, 67.0],
            "^FCHI": [8100.0, 8150.0, 8200.0],
        },
        index=pd.date_range("2026-01-05", periods=3),
    )


def test_valid_data(sample_prices):
    """Check that valid data is preserved."""

    result = preprocess_prices(sample_prices)

    assert result.shape == (3, 3)


def test_missing_values(sample_prices):
    """Check that incomplete observations are removed."""

    sample_prices.iloc[1, 0] = np.nan

    result = preprocess_prices(sample_prices)

    assert len(result) == 2
    assert result.isna().sum().sum() == 0


def test_empty_dataset():
    """Check that an empty dataset is rejected."""

    with pytest.raises(ValueError):
        preprocess_prices(pd.DataFrame())


def test_negative_prices(sample_prices):
    """Check that negative prices are rejected."""

    sample_prices.iloc[0, 0] = -10.0

    with pytest.raises(ValueError):
        preprocess_prices(sample_prices)


def test_zero_prices(sample_prices):
    """Check that zero prices are rejected."""

    sample_prices.iloc[0, 0] = 0.0

    with pytest.raises(ValueError):
        preprocess_prices(sample_prices)


def test_infinite_prices(sample_prices):
    """Check that infinite prices are rejected."""

    sample_prices.iloc[0, 0] = np.inf

    with pytest.raises(ValueError):
        preprocess_prices(sample_prices)


def test_duplicate_dates(sample_prices):
    """Check that duplicate dates are rejected."""

    duplicated = pd.concat([sample_prices, sample_prices.iloc[[0]]])

    with pytest.raises(ValueError):
        preprocess_prices(duplicated)


def test_sorting(sample_prices):
    """Check chronological sorting."""

    reversed_prices = sample_prices.iloc[::-1]

    result = preprocess_prices(reversed_prices)

    assert result.index.is_monotonic_increasing


def test_insufficient_data(sample_prices):
    """Check that insufficient observations are rejected."""

    with pytest.raises(ValueError):
        preprocess_prices(sample_prices.iloc[:1])
