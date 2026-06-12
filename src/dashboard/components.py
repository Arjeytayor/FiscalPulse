"""
FiscalPulse - Dashboard Component Helpers
=========================================
Reusable Streamlit / Plotly widgets.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots


def render_candlestick(df, ticker: str, show_volume: bool = True):
    """
    Render an interactive candlestick chart with optional volume bars.
    Parameters
    ----------
    df : pandas.DataFrame
        Must contain columns: Open, High, Low, Close, Volume
    ticker : str
        Stock ticker symbol (used in title).
    show_volume : bool
        Whether to overlay a volume bar chart at the bottom.
    """
    fig = make_subplots(
        rows=2 if show_volume else 1,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.7, 0.3] if show_volume else [1.0],
        vertical_spacing=0.05,
    )

    # Candlestick trace
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Price",
        ),
        row=1, col=1,
    )

    # Volume trace
    if show_volume:
        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["Volume"],
                name="Volume",
                marker_color="rgba(128,128,128,0.3)",
            ),
            row=2, col=1,
        )

    fig.update_layout(
        title=f"{ticker} Price Action",
        xaxis_rangeslider_visible=False,
        template="plotly_dark",
        height=600 if show_volume else 400,
        margin=dict(l=40, r=40, t=40, b=40),
    )

    return fig


def render_sentiment_gauge(value: float):
    """
    Render a sentiment gauge chart between -1 and +1.
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Sentiment Score"},
        gauge={
            "axis": {"range": [-1, 1]},
            "bar": {"color": "darkblue"},
            "steps": [
                {"range": [-1, -0.3], "color": "#ff4d4d"},
                {"range": [-0.3, 0.3], "color": "#ffff99"},
                {"range": [0.3, 1], "color": "#66ff66"},
            ],
        },
    ))
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
    return fig
