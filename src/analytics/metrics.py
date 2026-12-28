import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252
DEFAULT_BENCHMARK = "^FCHI"


def validate_prices_dataframe(
    prices: pd.DataFrame, benchmark: str = DEFAULT_BENCHMARK
) -> None:
    if prices is None or prices.empty:
        raise ValueError("The price dataset is empty.")

    if len(prices) < 2:
        raise ValueError("Need at least 2 observations !!!")

    if benchmark not in prices.columns:
        raise ValueError(f"Benchmark column '{benchmark}' not found in dataset")

    if (prices <= 0).any().any():
        raise ValueError("Prices must be strictly positive")


def compute_daily_returns(prices: pd.DataFrame) -> pd.DataFrame:

    if prices is None or len(prices) < 2:
        raise ValueError("At least 2 observations are required")

    return prices.pct_change().dropna(how="any")


def compute_cumulative_returns(daily_returns: pd.DataFrame) -> pd.DataFrame:
    if daily_returns is None or daily_returns.empty:
        raise ValueError("Daily returns dataset is empty")

    return (1.0 + daily_returns).cumprod() - 1.0


def compute_base_100(prices: pd.DataFrame) -> pd.DataFrame:
    if prices is None or prices.empty:
        raise ValueError("the price dataset is empty.")

    if (prices.iloc[0] <= 0).any():
        raise ValueError("initials prices must be strictly positive")

    return (prices / prices.iloc[0]) * 100.0


def compute_total_return(prices: pd.DataFrame) -> pd.Series:
    if prices is None or len(prices) < 2:
        raise ValueError("At least 2 observations are required")

    return (prices.iloc[-1] / prices.iloc[0]) - 1.0


def compute_annual_volatility(daily_returns: pd.DataFrame) -> pd.Series:
    if daily_returns is None or len(daily_returns) < 2:
        raise ValueError("At least 2 return observations are required")

    return daily_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)


def compute_sharpe_ratio(
    daily_returns: pd.DataFrame, risk_free_rate: float = 0.0
) -> pd.Series:
    annual_return = daily_returns.mean() * TRADING_DAYS_PER_YEAR
    annual_vol = compute_annual_volatility(daily_returns)

    return (annual_return - risk_free_rate) / annual_vol.replace(0.0, np.nan)


def compute_max_drawdown(prices: pd.DataFrame) -> pd.Series:
    if prices is None or prices.empty:
        raise ValueError("The price dataset is empty")

    rolling_max = prices.cummax()
    drawdowns = (prices - rolling_max) / rolling_max

    return drawdowns.min()


def compute_beta(
    daily_returns: pd.DataFrame, benchmark: str = DEFAULT_BENCHMARK
) -> pd.Series:
    if benchmark not in daily_returns.columns:
        raise ValueError(f"Benchmark column '{benchmark}' not found in returns")

    bench_var = daily_returns[benchmark].var()
    if bench_var == 0 or np.isnan(bench_var):
        raise ValueError("Benchmark variance must be non-zero")

    return daily_returns.apply(
        lambda col: col.cov(daily_returns[benchmark]) / bench_var
    )


def compute_correlation_matrix(daily_returns: pd.DataFrame) -> pd.DataFrame:
    if daily_returns is None or daily_returns.empty:
        raise ValueError("Daily returns dataset is empty")

    return daily_returns.corr()


def compute_relative_performance(
    prices: pd.DataFrame, benchmark: str = DEFAULT_BENCHMARK
) -> pd.DataFrame:
    validate_prices_dataframe(prices, benchmark)
    base_100 = compute_base_100(prices)

    return (base_100.div(base_100[benchmark], axis=0)) * 100.0


def compute_summary_metrics(
    prices: pd.DataFrame,
    benchmark: str = DEFAULT_BENCHMARK,
    risk_free_rate: float = 0.0,
) -> pd.DataFrame:
    validate_prices_dataframe(prices, benchmark)

    daily_returns = compute_daily_returns(prices)
    total_return = compute_total_return(prices)
    benchmark_return = total_return[benchmark]

    return pd.DataFrame(
        {
            "total_return": total_return,
            "excess_return_vs_benchmark": total_return - benchmark_return,
            "annual_volatility": compute_annual_volatility(daily_returns),
            "sharpe_ratio": compute_sharpe_ratio(daily_returns, risk_free_rate),
            "max_drawdown": compute_max_drawdown(prices),
            "beta_vs_benchmark": compute_beta(daily_returns, benchmark),
        }
    )


if __name__ == "__main__":
    from src.data.downloader import load_market_data

    tickers = ["BNP.PA", "GLE.PA", "^FCHI"]
    prices = load_market_data(tickers, period="1y")

    summary = compute_summary_metrics(prices, benchmark="^FCHI")
    print("\nMarketPulse Financial Summary:")
    print(summary.round(4))
