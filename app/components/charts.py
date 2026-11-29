import pandas as pd
import plotly.express as px

GROUPS = ["Lowest", "Low", "Middle", "High", "Highest"]


def upi_map(period_df, geo):
    data = period_df.copy()
    data["group"] = pd.qcut(data["total_amount"], 5, labels=GROUPS)

    fig = px.choropleth(
        data,
        geojson=geo,
        locations="state_name",
        featureidkey="properties.state_name",
        color="group",
        category_orders={"group": GROUPS},
        color_discrete_sequence=px.colors.sequential.Blues[3:8],
        hover_name="state_name",
        hover_data={"state_name": False, "group": False, "amount_text": True},
        labels={"amount_text": "UPI amount", "group": "UPI amount group"},
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))

    fig.update_geos(bgcolor="rgba(0,0,0,0)")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    return fig