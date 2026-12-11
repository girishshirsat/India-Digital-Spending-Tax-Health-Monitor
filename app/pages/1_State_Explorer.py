import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

# Must be the first Streamlit call
st.set_page_config(
    page_title="State Explorer",
    page_icon="₹",
    layout="wide",
)

from app.components.charts import CONFIG, gst_trend, upi_trend
from app.components.filters import state_filter
from app.components.formatters import format_rupees, pretty_state
from app.components.kpi import kpi_card, window
from app.components.queries import get_divergence_scores, get_state_quarter_metrics
from app.components.style import header, inject_css, insight, note, panel_title

inject_css()

TITLE = "State Explorer"
SUBTITLE = "UPI amount, GST filings and divergence flags for one state."
AXIS_NOTE = "Axis labels mark the first quarter of each year. Hover over the line to see every quarter."


def money(value):
    return "No data" if pd.isna(value) else format_rupees(value)


def split_unit(text):
    """'₹36.00 lakh crore' -> ('₹36.00', 'lakh crore')"""
    parts = text.split(" ", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else (text, "")


# ---------- Data ----------
df = get_state_quarter_metrics()
scores = get_divergence_scores()

state = state_filter(df)
if state == "All states":
    header(TITLE, SUBTITLE, "No state selected")
    st.info("Pick one state in the sidebar to see its story.")
    st.stop()

data = df[df["state_name"] == state].sort_values(["year", "quarter"]).copy()
data["period"] = data["year"].astype(str) + " Q" + data["quarter"].astype(str)
data["amount_crore"] = data["total_amount"] / 1e7

state_scores = scores[scores["state_name"] == state]
scored = int(state_scores["divergence_score"].notna().sum())
flagged = int((state_scores["flag"] == True).sum())
drops = data[data["big_drop"] == True]

first = data.iloc[0]
last = data.iloc[-1]
name = pretty_state(state)

# ---------- Layout ----------
# top: header, headline, KPIs (full width)
# bottom: UPI chart | GST chart | large drops
header(TITLE, SUBTITLE, f"{name} · {first['period']} to {last['period']}")

if scored > 0:
    headline = f"{name}: {flagged} of {scored} scored quarters were flagged."
else:
    headline = f"{name}: no divergence scores for this state."
insight(headline, "Flagged means the divergence score is above 1.5 or below -1.5.")

c1, c2, c3 = st.columns(3)

if pd.isna(last["total_amount"]):
    kpi_card(c1, f"UPI amount, {last['period']}", "No data", empty=True, sparkline=False)
else:
    value, unit = split_unit(format_rupees(last["total_amount"]))
    amount_series = data.set_index(["year", "quarter"])["total_amount"]
    kpi_card(
        c1, f"UPI amount, {last['period']}", value, unit,
        series=window(amount_series, last["year"], last["quarter"]),
        sparkline=False,
    )

# Flags and drops are places to look, not good or bad results: no alert colour.
if scored > 0:
    kpi_card(c2, "Flagged quarters", f"{flagged} of {scored}", sparkline=False)
else:
    kpi_card(c2, "Flagged quarters", "No data", empty=True, sparkline=False)

kpi_card(c3, "Large quarterly drops", len(drops), sparkline=False)

col_upi, col_gst, col_drops = st.columns([5, 5, 3], gap="medium")

# Chart 1: UPI amount over time
with col_upi:
    with st.container(border=True):
        # YOUR TAKEAWAY for chart 1: rewrite this sentence in your own words.
        panel_title(
            "UPI amount over time",
            f"{name}'s UPI amount was {money(first['total_amount'])} in "
            f"{first['period']} and {money(last['total_amount'])} in {last['period']}.",
        )
        st.plotly_chart(upi_trend(data), width="stretch", config=CONFIG)
        note(AXIS_NOTE)

# Chart 2: GST returns filed over time
with col_gst:
    with st.container(border=True):
        # YOUR TAKEAWAY for chart 2: replace the text below with one sentence,
        # computed from `data`, with no cause words.
        panel_title("GST returns filed over time",
                    "A gap in a line means no data, not zero.")
        st.plotly_chart(gst_trend(data), width="stretch", config=CONFIG)
        note(AXIS_NOTE)

# Large drops
with col_drops:
    with st.container(border=True):
        panel_title("Large quarter-on-quarter drops")
        if drops.empty:
            st.write("No quarter fell more than 30% from the previous quarter.")
        else:
            table = drops[["period", "total_amount"]].copy()
            table["total_amount"] = table["total_amount"].apply(format_rupees)
            table.columns = ["Quarter", "UPI amount"]
            st.dataframe(table, hide_index=True, width="stretch",
                         height=min(35 * (len(table) + 1) + 3, 150))
        note("Association, not causation. PhonePe covers about 45% of UPI volume. "
             "GST data counts filings, not rupees.")







# import sys
# from pathlib import Path

# sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# import plotly.express as px
# import streamlit as st

# from app.components.filters import state_filter
# from app.components.formatters import format_rupees
# from app.components.queries import get_divergence_scores, get_state_quarter_metrics

# st.title("State Explorer")

# df = get_state_quarter_metrics()
# scores = get_divergence_scores()

# state = state_filter(df)
# if state == "All states":
#     st.info("Pick one state in the sidebar to see its story.")
#     st.stop()

# data = df[df["state_name"] == state].sort_values(["year", "quarter"]).copy()
# data["period"] = data["year"].astype(str) + " Q" + data["quarter"].astype(str)
# data["amount_crore"] = data["total_amount"] / 1e7

# state_scores = scores[scores["state_name"] == state]
# scored = int(state_scores["divergence_score"].notna().sum())
# flagged = int((state_scores["flag"] == True).sum())
# drops = data[data["big_drop"] == True]

# if scored > 0:
#     st.subheader(f"{state.title()}: {flagged} of {scored} scored quarters were flagged.")
# else:
#     st.subheader(f"{state.title()}: no divergence scores for this state.")
# st.caption("Flagged means the divergence score is above 1.5 or below -1.5.")

# c1, c2, c3 = st.columns(3)
# last = data.iloc[-1]
# c1.metric(f"UPI amount, {last['period']}", format_rupees(last["total_amount"]))
# c2.metric("Flagged quarters", f"{flagged} of {scored}")
# c3.metric("Large quarterly drops", len(drops))

# # Chart 1: UPI amount over time
# st.subheader("UPI amount over time")
# fig1 = px.line(
#     data, x="period", y="amount_crore",
#     labels={"period": "Quarter", "amount_crore": "UPI amount (₹ crore)"},
# )
# fig1.update_layout(margin=dict(l=0, r=0, t=10, b=0))
# st.plotly_chart(fig1, width="stretch")

# first = data.iloc[0]
# st.caption(
#     f"{state.title()}'s UPI amount was {format_rupees(first['total_amount'])} in "
#     f"{first['period']} and {format_rupees(last['total_amount'])} in {last['period']}."
# )

# # Chart 2: GST returns filed over time
# st.subheader("GST returns filed over time")
# fig2 = px.line(
#     data, x="period", y=["gstr1_total_filed", "gstr3b_total_filed"],
#     labels={"period": "Quarter", "value": "Returns filed", "variable": "Return type"},
# )
# fig2.for_each_trace(
#     lambda t: t.update(name={"gstr1_total_filed": "GSTR-1", "gstr3b_total_filed": "GSTR-3B"}[t.name])
# )
# fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0))
# st.plotly_chart(fig2, width="stretch")
# st.caption("A gap in a line means no data, not zero.")
# # YOUR TAKEAWAY for chart 2 goes here: one sentence, computed from `data`, no cause words.

# # Large drops
# st.subheader("Large quarter-on-quarter drops")
# if drops.empty:
#     st.write("No quarter fell more than 30% from the previous quarter.")
# else:
#     table = drops[["period", "total_amount"]].copy()
#     table["total_amount"] = table["total_amount"].apply(format_rupees)
#     table.columns = ["Quarter", "UPI amount"]
#     st.dataframe(table, hide_index=True)

# st.caption(
#     "Association, not causation. PhonePe covers about 45% of UPI volume. "
#     "GST data counts filings, not rupees."
# )