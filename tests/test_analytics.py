import numpy as np
import pandas as pd
import pytest

from src.analytics.metrics import (
    compute_annual_volatility,
    compute_base_100,
    compute_beta,
    compute_correlation_matrix,
    compute_cumulative_returns,
    compute_daily_returns,
    compute_max_drawdown,
    compute_relative_performance,
    compute_sharpe_ratio,
    compute_summary_metrics,
    compute_total_return,
)


@pytest.fixture
def sample_prices():
    return pd.DataFrame(
        {
            "BNP.PA": [100.0, 105.0, 102.0, 110.0],
            "GLE.PA": [50.0, 52.0, 54.0, 55.0],
            "^FCHI": [8000.0, 8080.0, 8000.0, 8160.0],
        },
        index=pd.date_range("2026-01-05", periods=4),
    )


def test_daily_returns(sample_prices):
    returns = compute_daily_returns(sample_prices)

    assert returns.shape == (3, 3)
    assert np.isclose(returns.loc[returns.index[0], "BNP.PA"], 0.05)


def test_cumulative_returns(sample_prices):
    returns = compute_daily_returns(sample_prices)
    cum_returns = compute_cumulative_returns(returns)
    total_returns = compute_total_return(sample_prices)

    assert np.allclose(cum_returns.iloc[-1].to_numpy(), total_returns.to_numpy())


def test_base_100(sample_prices):
    base_100 = compute_base_100(sample_prices)

    assert np.allclose(base_100.iloc[0].to_numpy(), [100.0, 100.0, 100.0])
    assert np.isclose(base_100.iloc[-1]["BNP.PA"], 110.0)


def test_total_return(sample_prices):
    total_ret = compute_total_return(sample_prices)

    assert np.isclose(total_ret["BNP.PA"], 0.10)
    assert np.isclose(total_ret["GLE.PA"], 0.10)
    assert np.isclose(total_ret["^FCHI"], 0.02)


def test_annual_volatility(sample_prices):
    returns = compute_daily_returns(sample_prices)
    vol = compute_annual_volatility(returns)

    assert (vol > 0).all()


def test_sharpe_ratio(sample_prices):
    returns = compute_daily_returns(sample_prices)
    sharpe = compute_sharpe_ratio(returns, risk_free_rate=0.0)

    assert np.isfinite(sharpe.to_numpy()).all()


def test_max_drawdown(sample_prices):
    mdd = compute_max_drawdown(sample_prices)

    assert np.isclose(mdd["BNP.PA"], (102.0 - 105.0) / 105.0)
    assert np.isclose(mdd["GLE.PA"], 0.0)


def test_beta_benchmark_is_one(sample_prices):
    returns = compute_daily_returns(sample_prices)
    betas = compute_beta(returns, benchmark="^FCHI")

    assert np.isclose(betas["^FCHI"], 1.0)


def test_correlation_matrix(sample_prices):
    returns = compute_daily_returns(sample_prices)
    corr = compute_correlation_matrix(returns)

    assert corr.shape == (3, 3)
    assert np.allclose(np.diag(corr.to_numpy()), [1.0, 1.0, 1.0])


def test_relative_performance(sample_prices):
    rel = compute_relative_performance(sample_prices, benchmark="^FCHI")

    assert np.allclose(rel["^FCHI"].to_numpy(), 100.0)


def test_summary_metrics(sample_prices):
    summary = compute_summary_metrics(sample_prices, benchmark="^FCHI")

    assert list(summary.index) == ["BNP.PA", "GLE.PA", "^FCHI"]
    assert np.isclose(summary.loc["^FCHI", "excess_return_vs_benchmark"], 0.0)
    assert np.isclose(summary.loc["^FCHI", "beta_vs_benchmark"], 1.0)


def test_missing_benchmark_raises(sample_prices):
    with pytest.raises(ValueError):
        compute_summary_metrics(sample_prices, benchmark="UNKNOWN")


def test_empty_dataset_raises():
    """Check that an empty DataFrame is rejected."""
    with pytest.raises(ValueError):
        compute_summary_metrics(pd.DataFrame())
