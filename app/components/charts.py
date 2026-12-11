import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

FONT = "Inter, Arial, sans-serif"
TEXT = "#1F2937"
MUTED = "#6B7280"
GRID = "#E5E7EB"
PRIMARY = "#2563EB"
GRAY = "#94A3B8"
AMBER = "#F59E0B"
RED = "#EF4444"

GROUPS = ["Lowest", "Low", "Middle", "High", "Highest"]
# Five blue steps, light to dark, built around the primary blue
BANDS = ["#DBEAFE", "#93C5FD", "#60A5FA", "#2563EB", "#1E3A8A"]

# Pass this to every st.plotly_chart(..., config=CONFIG).
# No toolbar and no scroll-zoom, so a visitor cannot zoom a chart by accident.
CONFIG = {"displayModeBar": False, "scrollZoom": False}


def _base_layout(fig, height):
    fig.update_layout(
        height=height,
        dragmode=False,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=MUTED),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=GRID,
                        font=dict(family=FONT, size=13, color=TEXT)),
    )
    return fig


def upi_map(period_df, geo, height=390):
    data = period_df.dropna(subset=["total_amount"]).copy()
    data["group"] = pd.qcut(data["total_amount"], 5, labels=GROUPS)

    fig = px.choropleth(
        data,
        geojson=geo,
        locations="state_name",
        featureidkey="properties.state_name",
        color="group",
        category_orders={"group": GROUPS},
        color_discrete_sequence=BANDS,
        hover_name="state_name",
        hover_data={"state_name": False, "group": False, "amount_text": True},
        labels={"amount_text": "UPI amount", "group": "UPI amount group"},
    )
    fig.update_traces(marker_line_color="#FFFFFF", marker_line_width=0.8)
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    _base_layout(fig, height)
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=36),
        legend=dict(title_text="", orientation="h", x=0, y=-0.02, yanchor="top",
                    font=dict(size=12, color=MUTED)),
    )
    return fig


def _line_layout(fig, periods, y_title, height):
    _base_layout(fig, height)
    fig.update_layout(margin=dict(l=0, r=8, t=8, b=0))
    fig.update_xaxes(
        type="category", showgrid=False, linecolor=GRID, fixedrange=True,
        tickmode="array", tickvals=list(periods[::4]),   # one tick per year
        tickfont=dict(size=11, color=MUTED),
    )
    fig.update_yaxes(
        gridcolor=GRID, zeroline=False, linecolor="rgba(0,0,0,0)", fixedrange=True,
        tickfont=dict(size=11, color=MUTED),
        title=dict(text=y_title, font=dict(size=11, color=MUTED)),
    )
    return fig


def upi_trend(data, height=215):
    """UPI amount over time (needs `period` and `amount_crore` columns)."""
    fig = go.Figure(
        go.Scatter(
            x=data["period"], y=data["amount_crore"], mode="lines",
            line=dict(color=PRIMARY, width=2.5, shape="spline"),
            fill="tozeroy", fillcolor="rgba(37, 99, 235, 0.10)",
            hovertemplate="%{x}<br>₹%{y:,.0f} crore<extra></extra>",
        )
    )
    fig.update_layout(showlegend=False)
    return _line_layout(fig, data["period"], "UPI amount (₹ crore)", height)


def gst_trend(data, height=215):
    """GSTR-1 and GSTR-3B returns filed. A gap in a line means no data."""
    fig = go.Figure()
    for col, name, color in [
        ("gstr1_total_filed", "GSTR-1", GRAY),
        ("gstr3b_total_filed", "GSTR-3B", PRIMARY),
    ]:
        fig.add_trace(
            go.Scatter(
                x=data["period"], y=data[col], name=name, mode="lines",
                line=dict(color=color, width=2.5, shape="spline"),
                connectgaps=False,
                hovertemplate="%{y:,.0f}<extra>" + name + "</extra>",
            )
        )
    _line_layout(fig, data["period"], "Returns filed", height)
    fig.update_layout(
        hovermode="x unified",
        margin=dict(l=0, r=8, t=26, b=0),
        legend=dict(title_text="", orientation="h", x=0, y=1.14, yanchor="bottom",
                    font=dict(size=12, color=MUTED)),
    )
    return fig


def flagged_states_bar(top, height=175):
    """Horizontal bars: states with the most flagged quarters.
    `top` needs columns `state_name` and `flagged_quarters`."""
    data = top.sort_values("flagged_quarters")        # largest ends up on top
    fig = go.Figure(
        go.Bar(
            x=data["flagged_quarters"], y=data["state_name"], orientation="h",
            marker_color=PRIMARY, text=data["flagged_quarters"],
            textposition="outside", cliponaxis=False,
            textfont=dict(size=11, color=MUTED),
            hovertemplate="%{y}: %{x} flagged quarters<extra></extra>",
        )
    )
    _base_layout(fig, height)
    fig.update_layout(margin=dict(l=0, r=24, t=4, b=0), bargap=0.3)
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(title_text="", showgrid=False, linecolor=GRID, fixedrange=True,
                     tickfont=dict(size=11, color=TEXT))
    return fig


def score_trend(s, height=175):
    """Divergence score over time for one state, with the +/-1.5 thresholds.
    `s` needs columns `period` and `divergence_score`."""
    fig = go.Figure(
        go.Scatter(
            x=s["period"], y=s["divergence_score"], mode="lines",
            line=dict(color=PRIMARY, width=2.5),
            connectgaps=False,
            hovertemplate="%{x}<br>Score %{y:.2f}<extra></extra>",
        )
    )
    for y in (1.5, -1.5):
        fig.add_hline(y=y, line=dict(color=AMBER, width=1, dash="dash"))
    fig.update_layout(showlegend=False)
    return _line_layout(fig, s["period"], "Divergence score", height)


def real_growth_bar(by_year, height=175):
    """Median real UPI growth by year. Blue when positive, red when negative.
    `by_year` needs columns `year` (str), `median_real` and `quarters`."""
    colors = [PRIMARY if v >= 0 else RED for v in by_year["median_real"]]
    fig = go.Figure(
        go.Bar(
            x=by_year["year"], y=by_year["median_real"], marker_color=colors,
            customdata=by_year["quarters"],
            hovertemplate=("%{x}<br>Median real growth: %{y:.1f} pp"
                           "<br>State-quarters used: %{customdata}<extra></extra>"),
        )
    )
    _base_layout(fig, height)
    fig.update_layout(margin=dict(l=0, r=8, t=4, b=0), bargap=0.4)
    fig.update_xaxes(type="category", showgrid=False, linecolor=GRID, fixedrange=True,
                     tickfont=dict(size=11, color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=True, zerolinecolor=GRID, fixedrange=True,
                     tickfont=dict(size=11, color=MUTED),
                     title=dict(text="Percentage points", font=dict(size=11, color=MUTED)))
    return fig
















# import pandas as pd
# import plotly.express as px

# GROUPS = ["Lowest", "Low", "Middle", "High", "Highest"]


# def upi_map(period_df, geo):
#     data = period_df.copy()
#     data["group"] = pd.qcut(data["total_amount"], 5, labels=GROUPS)

#     fig = px.choropleth(
#         data,
#         geojson=geo,
#         locations="state_name",
#         featureidkey="properties.state_name",
#         color="group",
#         category_orders={"group": GROUPS},
#         color_discrete_sequence=px.colors.sequential.Blues[3:8],
#         hover_name="state_name",
#         hover_data={"state_name": False, "group": False, "amount_text": True},
#         labels={"amount_text": "UPI amount", "group": "UPI amount group"},
#     )
#     fig.update_geos(fitbounds="locations", visible=False)
#     fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))

#     fig.update_geos(bgcolor="rgba(0,0,0,0)")
#     fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
#     return fig