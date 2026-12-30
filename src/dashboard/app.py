"""MarketPulse dashboard. Run it with: python -m src.dashboard.app"""

import pandas as pd
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import (
    compute_base_100,
    compute_correlation_matrix,
    compute_daily_returns,
    compute_relative_performance,
    compute_summary_metrics,
)
from src.dashboard.figures import INSTRUMENTS, create_line_chart
from src.data.downloader import load_market_data

TICKERS = list(INSTRUMENTS)
BENCHMARK = "^FCHI"

PAGES = ["Dashboard", "Analytics"]

PERIODS = [
    {"label": "3 months", "value": 3},
    {"label": "6 months", "value": 6},
    {"label": "1 year", "value": 12},
]


def prices_to_store(prices: pd.DataFrame) -> dict:
    """Convert prices to a JSON-compatible dictionary for dcc.Store."""

    return {
        "dates": prices.index.strftime("%Y-%m-%d").tolist(),
        "prices": prices.to_dict("list"),
    }


def store_to_prices(stored: dict) -> pd.DataFrame:
    """Rebuild the price DataFrame from the content of dcc.Store."""

    return pd.DataFrame(stored["prices"], index=pd.to_datetime(stored["dates"]))


def filter_period(prices: pd.DataFrame, months: int) -> pd.DataFrame:
    """Keep only the last months of the dataset."""

    start = prices.index.max() - pd.DateOffset(months=months)

    return prices.loc[prices.index >= start]


def create_table(columns: dict[str, pd.Series], formats: dict[str, str]) -> html.Table:
    """Create a table with one row per instrument and one column per metric."""

    header = html.Tr([html.Th("Instrument"), *[html.Th(title) for title in columns]])

    rows = []
    for ticker in TICKERS:
        instrument = INSTRUMENTS[ticker]
        name = [
            html.Span(className="key", style={"background": instrument["color"]}),
            instrument["name"],
        ]
        values = [
            html.Td(formats[title].format(values[ticker]))
            for title, values in columns.items()
        ]
        rows.append(html.Tr([html.Td(name), *values]))

    return html.Table([html.Thead(header), html.Tbody(rows)])


def create_dashboard_page(prices: pd.DataFrame) -> list:
    """Base 100 chart and main metrics."""

    summary = compute_summary_metrics(prices, benchmark=BENCHMARK)

    table = create_table(
        columns={
            "Performance": summary["total_return"],
            "vs CAC 40": summary["excess_return_vs_benchmark"] * 100,
            "Annual volatility": summary["annual_volatility"],
            "Sharpe ratio": summary["sharpe_ratio"],
            "Max drawdown": summary["max_drawdown"],
        },
        formats={
            "Performance": "{:+.1%}",
            "vs CAC 40": "{:+.1f} pts",
            "Annual volatility": "{:.1%}",
            "Sharpe ratio": "{:.2f}",
            "Max drawdown": "{:.1%}",
        },
    )

    return [
        html.H2("Performance, base 100"),
        dcc.Graph(
            figure=create_line_chart(compute_base_100(prices)),
            config={"displayModeBar": False},
        ),
        table,
    ]


def create_analytics_page(prices: pd.DataFrame) -> list:
    """Performance relative to the benchmark, beta and correlations."""

    summary = compute_summary_metrics(prices, benchmark=BENCHMARK)
    relative = compute_relative_performance(prices, benchmark=BENCHMARK)
    correlations = compute_correlation_matrix(compute_daily_returns(prices))

    columns = {"Beta vs CAC 40": summary["beta_vs_benchmark"]}
    for ticker in TICKERS:
        title = f"Correlation with {INSTRUMENTS[ticker]['name']}"
        columns[title] = correlations[ticker]

    return [
        html.H2("Performance relative to the CAC 40 (CAC 40 = 100)"),
        dcc.Graph(
            # The CAC 40 is already drawn as the dashed line at 100
            figure=create_line_chart(relative.drop(columns=BENCHMARK)),
            config={"displayModeBar": False},
        ),
        create_table(columns, formats=dict.fromkeys(columns, "{:.2f}")),
    ]


def create_layout() -> html.Div:
    """Describe the parts of the page that never change."""

    return html.Div(
        className="page",
        children=[
            html.Header(
                [
                    html.Strong("MarketPulse"),
                    dcc.RadioItems(PAGES, "Dashboard", id="page", className="choices"),
                    html.Button("Refresh data", id="refresh"),
                ]
            ),
            html.H1("BNP Paribas and Société Générale against the CAC 40"),
            html.P(id="subtitle"),
            dcc.RadioItems(PERIODS, 12, id="period", className="choices period"),
            dcc.Store(id="prices"),
            dcc.Loading(html.Div(id="content", className="content")),
            html.P("Source: Yahoo Finance. Risk-free rate: 0%.", className="note"),
        ],
    )


app = Dash(__name__, title="MarketPulse")
app.layout = create_layout


@app.callback(
    Output("prices", "data"),
    Input("refresh", "n_clicks"),
)
def update_prices(_n_clicks: int | None) -> dict:
    """Download prices when the page opens or when Refresh is clicked."""

    try:
        return prices_to_store(load_market_data(TICKERS, period="1y"))
    except (RuntimeError, ValueError) as error:
        return {"error": str(error)}


@app.callback(
    Output("subtitle", "children"),
    Output("content", "children"),
    Input("prices", "data"),
    Input("period", "value"),
    Input("page", "value"),
)
def update_content(stored: dict | None, months: int, page: str) -> tuple[str, list]:
    """Recompute the page when the data, the period or the page changes."""

    if stored is None:
        return "Loading prices...", []

    if "error" in stored:
        message = f"Market data is unavailable: {stored['error']} Try again later."
        return message, []

    prices = filter_period(store_to_prices(stored), months)
    first, last = prices.index.min(), prices.index.max()
    subtitle = f"Daily closing prices, {first:%d %B %Y} to {last:%d %B %Y}"

    if page == "Analytics":
        return subtitle, create_analytics_page(prices)

    return subtitle, create_dashboard_page(prices)


if __name__ == "__main__":
    app.run(debug=False)
