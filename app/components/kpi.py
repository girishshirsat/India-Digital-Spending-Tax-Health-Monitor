"""KPI cards with a change indicator and a sparkline.

Everything here only *displays* numbers that already exist in your data
(previous quarters of the same metric). No new metrics are introduced.
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BLUE = "#2563EB"
FILL = "rgba(37, 99, 235, 0.12)"


# ---------- Trend helpers ----------
def quarterly_sum(frame, col):
    """Sum of `col` for every (year, quarter). Stays NaN when a quarter has no data."""
    if frame.empty:
        return pd.Series(dtype=float)
    return frame.groupby(["year", "quarter"])[col].sum(min_count=1).sort_index()


def flagged_series(score_frame):
    """Number of flagged states per (year, quarter). NaN when nothing was scored."""
    if score_frame.empty:
        return pd.Series(dtype=float)
    g = score_frame.groupby(["year", "quarter"]).agg(
        flagged=("flag", lambda s: (s == True).sum()),
        scored=("divergence_score", lambda s: s.notna().sum()),
    )
    return g["flagged"].where(g["scored"] > 0).astype(float).sort_index()


def window(series, year, quarter, n=8):
    """Last `n` points up to and including the selected quarter."""
    if series.empty:
        return series
    key = (year, quarter)
    mask = [idx <= key for idx in series.index]
    return series.loc[mask].tail(n)


def _change(series, kind):
    """Change between the last two points, or None if it cannot be computed."""
    if len(series) < 2:
        return None
    last, prev = series.iloc[-1], series.iloc[-2]
    if pd.isna(last) or pd.isna(prev):
        return None
    if kind == "abs":
        return float(last - prev)
    if prev == 0:
        return None
    return float((last / prev - 1) * 100)


# ---------- Rendering ----------
def _sparkline(series):
    s = series.dropna()
    labels = [f"Q{q} {y}" for (y, q) in s.index]
    fig = go.Figure(
        go.Scatter(
            x=labels,
            y=s.values,
            mode="lines",
            line=dict(color=BLUE, width=2, shape="spline"),
            fill="tozeroy",
            fillcolor=FILL,
            hovertemplate="%{x}<br>%{y:.3s}<extra></extra>",
        )
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, rangemode="tozero")
    fig.update_layout(
        height=40,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#E5E7EB",
                        font=dict(family="Inter, Arial, sans-serif", size=12, color="#1F2937")),
    )
    return fig


def kpi_card(column, label, value, unit="", series=None, *,
             delta_kind="pct", good_when_up=True, alert=False, empty=False,
             sparkline=True, neutral=False):
    """Draw one KPI card inside `column`.

    sparkline    False to hide the sparkline (the change is still shown)
    series       windowed quarterly Series, used for the change and the sparkline
    delta_kind   "pct" (percent change) or "abs" (difference in counts)
    good_when_up False for metrics where an increase is bad (flagged states)
    """
    change = _change(series, delta_kind) if (series is not None and not empty) else None

    delta_html = '<div class="kpi-delta">&nbsp;</div>'
    if change is not None:
        if change == 0:
            cls, arrow = "", "–"
        else:
            cls = "" if neutral else ("up" if (change > 0) == good_when_up else "down")
            arrow = "▲" if change > 0 else "▼"
        amount = f"{abs(change):.1f}%" if delta_kind == "pct" else f"{abs(change):,.0f}"
        delta_html = (
            f'<div class="kpi-delta {cls}">{arrow} {amount} '
            f'<span class="vs">vs previous quarter</span></div>'
        )

    value_cls = "empty" if empty else ("alert" if alert else "")
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ""

    with column:
        with st.container(border=True):
            st.markdown(
                f'<div class="kpi-label">{label}</div>'
                f'<div class="kpi-value {value_cls}">{value}{unit_html}</div>'
                f'{delta_html}',
                unsafe_allow_html=True,
            )
            if sparkline:
                if series is not None and not empty and series.notna().sum() >= 2:
                    st.plotly_chart(
                        _sparkline(series),
                        width="stretch",
                        config={"displayModeBar": False},
                        key=f"spark_{label}",
                    )
                else:
                    st.markdown('<div class="spark-gap"></div>', unsafe_allow_html=True)