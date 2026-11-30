
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from app.components.formatters import format_rupees, format_transactions

from app.components.queries import (
    get_state_quarter_metrics,
    get_divergence_scores,
)

from app.components.filters import (
    year_filter,
    quarter_filter,
    state_filter,
)

from app.components.queries import load_geo
from app.components.charts import upi_map


# Page title
st.title("India Digital Spending & Tax Health Monitor")


# Load data
df = get_state_quarter_metrics()
scores = get_divergence_scores()


# Filters
year = year_filter(df)
quarter = quarter_filter(df)
state = state_filter(df)


# Overall headline (across all years)
scored = int(scores["divergence_score"].notna().sum())
flagged = int((scores["flag"] == True).sum())
share = flagged / scored * 100 if scored > 0 else 0

st.subheader(
    f"UPI growth and GST filing growth diverged beyond the defined threshold "
    f"in {flagged} of {scored} state-quarters ({share:.2f}%)."
)

st.caption(
    "This headline summarises divergence across all years (2019–2024). "
    "Flagged means the divergence score is above 1.5 or below -1.5. "
    "The score is the UPI growth z-score minus the GST filing growth z-score, "
    "compared with other states in the same quarter. "
    "Association, not causation."
)


# Apply filters to state-quarter metrics
view = df[
    (df["year"] == year) &
    (df["quarter"] == quarter)
]

if state != "All states":
    view = view[view["state_name"] == state]



def format_rupees(value):
    if value >= 1e12:
        return f"₹{value / 1e12:.2f} lakh crore"
    elif value >= 1e7:
        return f"₹{value / 1e7:.2f} crore"
    else:
        return f"₹{value:,.2f}"


def format_transactions(value):
    if value >= 1e7:
        return f"{value / 1e7:.2f} crore"
    elif value >= 1e5:
        return f"{value / 1e5:.2f} lakh"
    else:
        return f"{value:,.0f}"

# KPI Card 1: UPI amount
col1, col2 = st.columns(2)

upi_amount = view["total_amount"].sum()

col1.metric(
    "UPI amount",
    format_rupees(upi_amount),
)


# KPI Card 2: UPI transactions
upi_transactions = view["total_count"].sum()

col2.metric(
    "UPI transactions",
    format_transactions(upi_transactions),
)


# KPI Card 3: GSTR-3B returns filed
col3, col4 = st.columns(2)

if view["gstr3b_total_filed"].notna().sum() == 0:
    gstr3b_value = "No data"
else:
    gstr3b_value = f"{view['gstr3b_total_filed'].sum():,.0f}"

col3.metric(
    "GSTR-3B returns filed",
    gstr3b_value,
)


# KPI Card 4: Flagged state-quarters
score_view = scores[
    (scores["year"] == year) &
    (scores["quarter"] == quarter)
]

if state != "All states":
    score_view = score_view[
        score_view["state_name"] == state
    ]

if score_view["divergence_score"].notna().sum() == 0:
    flagged_value = "No data"
else:
    flagged_value = int(
        (score_view["flag"] == True).sum()
    )

col4.metric(
    "Flagged state-quarters",
    flagged_value,
)


st.caption("Totals add only the states with data. Empty values are never shown as zero.")


period = df[(df["year"] == year) & (df["quarter"] == quarter)].copy()
period["amount_text"] = period["total_amount"].apply(format_rupees)

st.subheader("UPI amount by state")
st.plotly_chart(upi_map(period, load_geo()), width="stretch")

st.subheader("Top 3 states by UPI amount")

top_3 = period.sort_values(
    "total_amount",
    ascending=False
).head(3)

top_3_names = ", ".join(
    top_3["state_name"].str.title()
)

top_3_share = (
    top_3["total_amount"].sum()
    / period["total_amount"].sum()
) * 100

st.caption(
    f"{top_3_names} account for {top_3_share:.2f}% "
    "of total UPI amount in this quarter."
)