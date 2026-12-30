import numpy as np
import pandas as pd
import pytest

from src.dashboard import app as dashboard
from src.dashboard.figures import create_line_chart, place_labels

TICKERS = ["BNP.PA", "GLE.PA", "^FCHI"]


@pytest.fixture
def sample_prices():
    """Create one year of fictional prices."""

    dates = pd.bdate_range("2025-12-24", "2026-12-24")
    steps = np.arange(len(dates))

    return pd.DataFrame(
        {
            "BNP.PA": 75.0 + 0.05 * steps + np.sin(steps),
            "GLE.PA": 65.0 + 0.03 * steps + np.cos(steps),
            "^FCHI": 8000.0 + 2.0 * steps + 30.0 * np.sin(steps / 2),
        },
        index=dates,
    )


def test_store_round_trip(sample_prices):
    """Check that prices are unchanged after storage in the browser."""

    stored = dashboard.prices_to_store(sample_prices)
    result = dashboard.store_to_prices(stored)

    pd.testing.assert_frame_equal(
        result, sample_prices, check_freq=False, check_index_type=False
    )


def test_filter_period(sample_prices):
    """Check that only the requested months are kept."""

    result = dashboard.filter_period(sample_prices, 3)

    assert result.index.min() == pd.Timestamp("2026-09-24")
    assert result.index.max() == sample_prices.index.max()


def test_filter_one_year_keeps_everything(sample_prices):
    """Check that the one-year period keeps the complete dataset."""

    assert len(dashboard.filter_period(sample_prices, 12)) == len(sample_prices)


def test_line_chart_has_one_line_per_instrument(sample_prices):
    """Check the names of the displayed lines."""

    figure = create_line_chart(sample_prices)

    names = [trace.name for trace in figure.data]
    assert names == ["BNP Paribas", "Société Générale", "CAC 40"]


def test_labels_do_not_overlap():
    """Check that close line names are separated and others do not move."""

    positions = place_labels(pd.Series({"A": 100.0, "B": 101.0, "C": 150.0}), gap=5)

    assert positions.to_dict() == {"A": 100.0, "B": 105.0, "C": 150.0}


def test_table_shows_formatted_values():
    """Check the values written in the table."""

    values = pd.Series({"BNP.PA": 0.1234, "GLE.PA": -0.05, "^FCHI": 0.0})
    table = dashboard.create_table(
        {"Performance": values}, formats={"Performance": "{:+.1%}"}
    )

    rows = table.children[1].children
    assert [row.children[1].children for row in rows] == ["+12.3%", "-5.0%", "+0.0%"]


def test_update_prices(monkeypatch, sample_prices):
    """Check a successful data update."""

    monkeypatch.setattr(
        dashboard, "load_market_data", lambda tickers, period: sample_prices
    )

    assert list(dashboard.update_prices(None)["prices"]) == TICKERS


def test_download_error_is_displayed(monkeypatch):
    """Check that a download failure is explained to the user."""

    def fail(tickers, period):
        raise RuntimeError("Unable to download financial data.")

    monkeypatch.setattr(dashboard, "load_market_data", fail)

    stored = dashboard.update_prices(None)
    subtitle, content = dashboard.update_content(stored, 12, "Dashboard")

    assert "Unable to download financial data." in subtitle
    assert content == []


def test_dashboard_page(sample_prices):
    """Check that the chart starts at 100 on the selected period."""

    stored = dashboard.prices_to_store(sample_prices)
    subtitle, content = dashboard.update_content(stored, 6, "Dashboard")

    assert subtitle.endswith("24 June 2026 to 24 December 2026")
    assert content[1].figure.data[0].y[0] == pytest.approx(100.0)


def test_analytics_page(sample_prices):
    """Check that only the two stocks are compared to the benchmark."""

    stored = dashboard.prices_to_store(sample_prices)
    _, content = dashboard.update_content(stored, 12, "Analytics")

    names = [trace.name for trace in content[1].figure.data]
    assert names == ["BNP Paribas", "Société Générale"]


def test_page_before_download():
    """Check that the page is empty while prices are loading."""

    _, content = dashboard.update_content(None, 12, "Dashboard")

    assert content == []
