# MarketPulse - Interactive Dashboard

## 1. Objective

This module displays the data from `src/data` and the metrics from
`src/analytics` in an interactive web page built with Dash.

## 2. Run the Dashboard

From the repository root:

```bash
python -m pip install dash yfinance pandas numpy
python -m src.dashboard.app
```

Then open http://127.0.0.1:8050 in a browser. An internet connection is
required to download the prices. Press Ctrl+C to stop the application.

## 3. Content

| Page | Content |
|---|---|
| Dashboard | Base 100 chart, performance, gap with the CAC 40, volatility, Sharpe ratio, maximum drawdown |
| Analytics | Performance relative to the CAC 40, beta, correlations |

Three controls are available:

- Page: Dashboard or Analytics.
- Period: 3 months, 6 months or 1 year.
- Refresh data: download the prices again.

## 4. Architecture

- `app.py`: page layout, tables and callbacks.
- `figures.py`: Plotly line chart.
- `assets/style.css`: page style, loaded automatically by Dash.

The application uses two callbacks:

1. `update_prices` downloads one year of prices when the page opens and
   keeps them in the browser with `dcc.Store`.
2. `update_content` filters the period, recomputes the metrics and
   updates the page. Changing the period does not download data again.

## 5. Notes

- Base 100 restarts at the first date of the selected period.
- Volatility and Sharpe ratio are annualized. They are less reliable
  over 3 months than over 1 year.
- The Sharpe ratio uses a risk-free rate of 0%.
- If Yahoo Finance is unavailable, a message replaces the chart.

## 6. Tests

```bash
python -m pytest tests/test_dashboard.py -q
```

The tests use fictional prices and run without an internet connection.
