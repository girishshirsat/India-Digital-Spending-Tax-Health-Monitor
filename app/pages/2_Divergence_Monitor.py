import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

# Must be the first Streamlit call
st.set_page_config(
    page_title="Divergence Monitor",
    page_icon="₹",
    layout="wide",
)

from app.components.charts import flagged_states_bar, real_growth_bar, score_trend
from app.components.filters import state_filter
from app.components.formatters import format_rupees
from app.components.kpi import kpi_card
from app.components.queries import get_divergence_scores, get_state_quarter_metrics
from app.components.style import header, inject_css, insight, note, panel_title

inject_css()

df = get_state_quarter_metrics()
scores = get_divergence_scores()
state = state_filter(df)          # sidebar

# ---------- Calculations (unchanged) ----------
scored = scores[scores["divergence_score"].notna()].copy()
scored["period"] = scored["year"].astype(str) + " Q" + scored["quarter"].astype(str)

flagged = int((scored["flag"] == True).sum())
above = int(((scored["flag"] == True) & (scored["divergence_score"] > 0)).sum())
below = int(((scored["flag"] == True) & (scored["divergence_score"] < 0)).sum())

# Chart 1 data
top = (
    scored[scored["flag"] == True]
    .groupby("state_name")
    .size()
    .sort_values(ascending=False)
    .head(10)
    .reset_index(name="flagged_quarters")
)
top["state_name"] = top["state_name"].str.title()

# Chart 3 data
real = scores.merge(
    df[["state_name", "year", "quarter", "cpi_yoy"]],
    on=["state_name", "year", "quarter"], how="left",
)
real["real_growth"] = real["upi_yoy_pct"] - real["cpi_yoy"]
by_year = (
    real.dropna(subset=["real_growth"])
    .groupby("year")
    .agg(median_real=("real_growth", "median"), quarters=("real_growth", "size"))
    .reset_index()
)
by_year["year"] = by_year["year"].astype(str)

# Table data: highest absolute scores
scored["abs_score"] = scored["divergence_score"].abs()
extreme = scored.sort_values("abs_score", ascending=False).head(10)
extreme = extreme[["state_name", "period", "upi_yoy_pct", "gst_yoy_pct", "divergence_score"]].copy()
extreme["state_name"] = extreme["state_name"].str.title()
extreme.columns = ["State", "Quarter", "UPI growth %", "GST growth %", "Score"]

# Table data: large drops
drops = df[df["big_drop"] == True].sort_values(["year", "quarter"]).copy()
drops["Quarter"] = drops["year"].astype(str) + " Q" + drops["quarter"].astype(str)
drops["State"] = drops["state_name"].str.title()
drops["UPI amount"] = drops["total_amount"].apply(format_rupees)

# ---------- Row 1: header | headline ----------
h_col, b_col = st.columns([4, 7], gap="medium")
with h_col:
    header(
        "Divergence Monitor",
        "Where UPI growth and GST filing growth moved apart.",
        "All states · 2019–2024",
    )
with b_col:
    insight(
        f"Of {len(scored)} scored state-quarters, {flagged} were flagged: "
        f"{above} with a positive score and {below} with a negative score.",
        "Score = UPI growth z-score minus GST filing growth z-score, compared with "
        "other states in the same quarter. A positive score means the UPI growth "
        "z-score is higher than the GST growth z-score. Association, not causation.",
    )

# ---------- Row 2: KPIs ----------
k1, k2, k3 = st.columns(3)
kpi_card(k1, "Flagged state-quarters", flagged, alert=flagged > 0, sparkline=False)
kpi_card(k2, "Flagged, positive score", above, sparkline=False)
kpi_card(k3, "Flagged, negative score", below, sparkline=False)

# ---------- Row 3: three charts ----------
ch1, ch2, ch3 = st.columns(3, gap="medium")

with ch1:
    with st.container(border=True):
        panel_title("States with the most flagged quarters", "Top 10 states, all years.")
        if top.empty:
            st.write("No flagged quarters.")
        else:
            st.plotly_chart(flagged_states_bar(top), width="stretch")
        # YOUR TAKEAWAY for chart 1: one sentence, from `top`, no cause words.

with ch2:
    with st.container(border=True):
        panel_title(
            "Divergence score over time",
            "A gap in the line means no score for that quarter. "
            "Dashed lines mark 1.5 and -1.5.",
        )
        if state == "All states":
            st.info("Pick one state in the sidebar to see its score over time.")
        else:
            s = scores[scores["state_name"] == state].sort_values(["year", "quarter"]).copy()
            s["period"] = s["year"].astype(str) + " Q" + s["quarter"].astype(str)
            st.plotly_chart(score_trend(s), width="stretch")
            # YOUR TAKEAWAY for chart 2: one sentence, from `s`, no cause words.

with ch3:
    with st.container(border=True):
        panel_title(
            "Median real UPI growth by year",
            "Real growth = UPI amount YoY % minus CPI YoY %. It is approximate. "
            "Missing CPI leaves fewer state-quarters in 2020 and 2021.",
        )
        if by_year.empty:
            st.write("No real-growth data.")
        else:
            st.plotly_chart(real_growth_bar(by_year), width="stretch")
        # YOUR TAKEAWAY for chart 3: one sentence, from `by_year`, no cause words.

# ---------- Row 4: two tables ----------
t1, t2 = st.columns(2, gap="medium")

with t1:
    with st.container(border=True):
        panel_title("Ten highest absolute scores",
                    "Growth of small states is unstable (small base).")
        st.dataframe(extreme, hide_index=True, width="stretch", height=130)

with t2:
    with st.container(border=True):
        panel_title(
            "Large quarter-on-quarter UPI drops",
            f"{len(drops)} state-quarters fell more than 30% from the previous quarter.",
        )
        st.dataframe(drops[["State", "Quarter", "UPI amount"]],
                     hide_index=True, width="stretch", height=130)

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

# st.title("Divergence Monitor")

# df = get_state_quarter_metrics()
# scores = get_divergence_scores()

# scored = scores[scores["divergence_score"].notna()].copy()
# scored["period"] = scored["year"].astype(str) + " Q" + scored["quarter"].astype(str)

# flagged = int((scored["flag"] == True).sum())
# above = int(((scored["flag"] == True) & (scored["divergence_score"] > 0)).sum())
# below = int(((scored["flag"] == True) & (scored["divergence_score"] < 0)).sum())

# st.subheader(
#     f"Of {len(scored)} scored state-quarters, {flagged} were flagged: "
#     f"{above} with a positive score and {below} with a negative score."
# )
# st.caption(
#     "Score = UPI growth z-score minus GST filing growth z-score, compared with "
#     "other states in the same quarter. A positive score means the UPI growth "
#     "z-score is higher than the GST growth z-score. Association, not causation."
# )

# c1, c2, c3 = st.columns(3)
# c1.metric("Flagged state-quarters", flagged)
# c2.metric("Flagged, positive score", above)
# c3.metric("Flagged, negative score", below)

# # Chart 1: states with the most flagged quarters
# st.subheader("States with the most flagged quarters")
# top = (
#     scored[scored["flag"] == True]
#     .groupby("state_name")
#     .size()
#     .sort_values(ascending=False)
#     .head(10)
#     .reset_index(name="flagged_quarters")
# )
# top["state_name"] = top["state_name"].str.title()
# fig1 = px.bar(
#     top.sort_values("flagged_quarters"),
#     x="flagged_quarters", y="state_name", orientation="h",
#     labels={"flagged_quarters": "Flagged quarters", "state_name": ""},
# )
# fig1.update_layout(margin=dict(l=0, r=0, t=10, b=0))
# st.plotly_chart(fig1, width="stretch")
# # YOUR TAKEAWAY for chart 1: one sentence, from `top`, no cause words.

# # Chart 2: score over time for one state
# st.subheader("Divergence score over time")
# state = state_filter(df)
# if state == "All states":
#     st.info("Pick one state in the sidebar to see its score over time.")
# else:
#     s = scores[scores["state_name"] == state].sort_values(["year", "quarter"]).copy()
#     s["period"] = s["year"].astype(str) + " Q" + s["quarter"].astype(str)
#     fig2 = px.line(
#         s, x="period", y="divergence_score",
#         labels={"period": "Quarter", "divergence_score": "Divergence score"},
#     )
#     fig2.add_hline(y=1.5, line_dash="dash")
#     fig2.add_hline(y=-1.5, line_dash="dash")
#     fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0))
#     st.plotly_chart(fig2, width="stretch")
#     st.caption("A gap in the line means no score for that quarter. Dashed lines mark 1.5 and -1.5.")
#     # YOUR TAKEAWAY for chart 2: one sentence, from `s`, no cause words.

# # Chart 3: median real growth by year
# st.subheader("Median real UPI growth by year")
# real = scores.merge(
#     df[["state_name", "year", "quarter", "cpi_yoy"]],
#     on=["state_name", "year", "quarter"], how="left",
# )
# real["real_growth"] = real["upi_yoy_pct"] - real["cpi_yoy"]
# by_year = (
#     real.dropna(subset=["real_growth"])
#     .groupby("year")
#     .agg(median_real=("real_growth", "median"), quarters=("real_growth", "size"))
#     .reset_index()
# )
# by_year["year"] = by_year["year"].astype(str)
# fig3 = px.bar(
#     by_year, x="year", y="median_real", hover_data=["quarters"],
#     labels={"year": "Year", "median_real": "Median real growth (percentage points)",
#             "quarters": "State-quarters used"},
# )
# fig3.update_layout(margin=dict(l=0, r=0, t=10, b=0))
# st.plotly_chart(fig3, width="stretch")
# st.caption("Real growth = UPI amount YoY % minus CPI YoY %. It is approximate. Missing CPI leaves fewer state-quarters in 2020 and 2021.")
# # YOUR TAKEAWAY for chart 3: one sentence, from `by_year`, no cause words.

# # Highest scores
# st.subheader("Ten highest absolute scores")
# scored["abs_score"] = scored["divergence_score"].abs()
# extreme = scored.sort_values("abs_score", ascending=False).head(10)
# extreme = extreme[["state_name", "period", "upi_yoy_pct", "gst_yoy_pct", "divergence_score"]].copy()
# extreme["state_name"] = extreme["state_name"].str.title()
# extreme.columns = ["State", "Quarter", "UPI growth %", "GST growth %", "Score"]
# st.dataframe(extreme, hide_index=True)
# st.caption("Growth of small states is unstable (small base).")

# # Large drops
# st.subheader("Large quarter-on-quarter UPI drops")
# drops = df[df["big_drop"] == True].sort_values(["year", "quarter"]).copy()
# drops["Quarter"] = drops["year"].astype(str) + " Q" + drops["quarter"].astype(str)
# drops["State"] = drops["state_name"].str.title()
# drops["UPI amount"] = drops["total_amount"].apply(format_rupees)
# st.write(f"{len(drops)} state-quarters fell more than 30% from the previous quarter.")
# st.dataframe(drops[["State", "Quarter", "UPI amount"]], hide_index=True)

# st.caption(
#     "Association, not causation. PhonePe covers about 45% of UPI volume. "
#     "GST data counts filings, not rupees."
# )