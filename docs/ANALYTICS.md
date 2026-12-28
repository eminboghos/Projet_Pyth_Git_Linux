# MarketPulse - Financial Analytics Module

## 1. Objective

This part computes the performance, risk and benchmark comparaison
metrics from the cleaned historical price dataset produced by
`src/data`.

It provides reusable functions for the interactive Dash dashboard.

## 2. Implemented Metrics

| Metric | Function | Formula / Description |
|---|---|---|
| Daily Returns | `compute_daily_returns` | $(P_t / P_{t-1}) - 1$ |
| Cumulative Returns | `compute_cumulative_returns` | $\prod (1 + r_t) - 1$ |
| Base 100 Series | `compute_base_100` | $100 \times (P_t / P_0)$ |
| Total Return | `compute_total_return` | $(P_{end} / P_0) - 1$ |
| Annual Volatility | `compute_annual_volatility` | $\sigma_{daily} \times \sqrt{252}$ |
| Sharpe Ratio | `compute_sharpe_ratio` | $(R_{annual} - r_f) / \sigma_{annual}$ |
| Maximum Drawdown | `compute_max_drawdown` | $\min((P_t - \max_{s \le t} P_s) / \max_{s \le t} P_s)$ |
| Beta vs Benchmark | `compute_beta` | $\text{Cov}(r_i, r_b) / \text{Var}(r_b)$ |
| Correlation Matrix | `compute_correlation_matrix` | Pearson correlation of daily returns |
| Relative Performance | `compute_relative_performance` | Base 100 series divided by benchmark Base 100 |
| Summary Table | `compute_summary_metrics` | Combined KPI DataFrame per instrument |

## 3. Usage

```python
from src.analytics.metrics import compute_base_100, compute_summary_metrics
from src.data.downloader import load_market_data

tickers = ["BNP.PA", "GLE.PA", "^FCHI"]
prices = load_market_data(tickers, period="1y")

base_100 = compute_base_100(prices)
summary = compute_summary_metrics(prices, benchmark="^FCHI", risk_free_rate=0.0)

print(summary.round(4))