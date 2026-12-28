import pandas as pd
import pytest

from src.data import downloader

TICKERS = ["BNP.PA", "GLE.PA", "^FCHI"]


@pytest.fixture
def mock_data():
    """Create a fictional Yahoo Finance response."""

    prices = pd.DataFrame(
        {
            "BNP.PA": [75.0, 76.0, 77.0],
            "GLE.PA": [65.0, 66.0, 67.0],
            "^FCHI": [8100.0, 8150.0, 8200.0],
        },
        index=pd.date_range("2026-01-05", periods=3),
    )

    return pd.concat({"Close": prices}, axis=1)


def test_successful_download(monkeypatch, mock_data):
    """Check a successful simulated download."""

    def fake_download(**kwargs):
        return mock_data

    monkeypatch.setattr(downloader.yf, "download", fake_download)

    prices = downloader.download_prices(TICKERS)

    assert prices.shape == (3, 3)
    assert list(prices.columns) == TICKERS


def test_invalid_number_of_tickers():
    """Check that exactly three instruments are required."""

    with pytest.raises(ValueError):
        downloader.download_prices(["BNP.PA"])


def test_duplicate_tickers():
    """Check that instruments must be distinct."""

    with pytest.raises(ValueError):
        downloader.download_prices(["BNP.PA", "BNP.PA", "^FCHI"])


def test_empty_download(monkeypatch):
    """Check that an empty download is rejected."""

    def fake_download(**kwargs):
        return pd.DataFrame()

    monkeypatch.setattr(downloader.yf, "download", fake_download)

    with pytest.raises(RuntimeError):
        downloader.download_prices(TICKERS)


def test_network_error(monkeypatch):
    """Simulate a network failure."""

    def fake_download(**kwargs):
        raise ConnectionError("Network unavailable")

    monkeypatch.setattr(downloader.yf, "download", fake_download)

    with pytest.raises(RuntimeError):
        downloader.download_prices(TICKERS)


def test_missing_instrument(monkeypatch, mock_data):
    """Check that incomplete downloads are rejected."""

    incomplete_data = mock_data.drop(columns=[("Close", "GLE.PA")])

    def fake_download(**kwargs):
        return incomplete_data

    monkeypatch.setattr(downloader.yf, "download", fake_download)

    with pytest.raises(RuntimeError):
        downloader.download_prices(TICKERS)


def test_load_market_data(monkeypatch, mock_data):
    """Check the complete data acquisition pipeline."""

    def fake_download(**kwargs):
        return mock_data

    monkeypatch.setattr(downloader.yf, "download", fake_download)

    result = downloader.load_market_data(TICKERS)

    assert result.shape == (3, 3)
    assert result.isna().sum().sum() == 0
