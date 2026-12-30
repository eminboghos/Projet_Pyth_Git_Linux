"""Plotly chart displayed in the MarketPulse dashboard."""

import pandas as pd
import plotly.graph_objects as go

# Display name and colour of each instrument.
# A colour always belongs to the same instrument.
INSTRUMENTS = {
    "BNP.PA": {"name": "BNP Paribas", "color": "#1d4f91"},
    "GLE.PA": {"name": "Société Générale", "color": "#d1342f"},
    "^FCHI": {"name": "CAC 40", "color": "#7a7a7a"},
}

# Smallest distance between two line names, as a share of the chart height
LABEL_GAP = 0.06


def place_labels(last_values: pd.Series, gap: float) -> pd.Series:
    """Move the line names up when they are too close to each other."""

    positions = last_values.sort_values().astype(float)

    for i in range(1, len(positions)):
        lowest_position = positions.iloc[i - 1] + gap
        positions.iloc[i] = max(positions.iloc[i], lowest_position)

    return positions


def create_line_chart(data: pd.DataFrame) -> go.Figure:
    """Draw one line per instrument, with its name at the end of the line."""

    figure = go.Figure()

    for ticker in data.columns:
        instrument = INSTRUMENTS[ticker]

        figure.add_trace(
            go.Scatter(
                x=data.index,
                y=data[ticker],
                name=instrument["name"],
                mode="lines",
                line={"color": instrument["color"], "width": 2},
                hovertemplate="%{y:.1f}",
            )
        )

    chart_height = data.max().max() - data.min().min()
    labels = place_labels(data.iloc[-1], gap=LABEL_GAP * chart_height)

    for ticker, position in labels.items():
        figure.add_annotation(
            text=INSTRUMENTS[ticker]["name"],
            x=1.01,
            xref="paper",
            xanchor="left",
            y=position,
            showarrow=False,
            font={"color": "#1a1a1a", "size": 13},
        )

    # Starting level of every instrument
    figure.add_hline(y=100, line={"color": "#888888", "width": 1, "dash": "dash"})

    figure.update_layout(
        template="plotly_white",
        height=400,
        margin={"l": 40, "r": 130, "t": 10, "b": 30},
        font={"family": "Arial, sans-serif", "color": "#666666"},
        hovermode="x unified",
        showlegend=False,
    )
    figure.update_xaxes(showgrid=False, hoverformat="%d %b %Y")
    figure.update_yaxes(gridcolor="#e4e4e4", zeroline=False)

    return figure
