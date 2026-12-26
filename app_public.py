import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

px.defaults.template = "plotly_dark"

st.set_page_config(
    page_title="Zippto Night Owl | Public Dashboard",
    page_icon="🌙",
    layout="wide"
)

DATA_DIR = Path("data/public")

st.markdown("""
<style>
.stApp {
    background-color: #100d1c;
}
[data-testid="stMetric"] {
    background: #211a35;
    border: 1px solid #42335f;
    padding: 16px;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #f5e642 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("🌙 Zippto Night Owl")
st.caption("Late-night commerce | Growth, Unit Economics & Profitability")
st.info(
    "Public dashboard built exclusively from aggregated business metrics. "
    "No individual customer or transaction records are exposed."
)

@st.cache_data
def load_data():
    overall = pd.read_csv(DATA_DIR / "demo_overall.csv")
    city = pd.read_csv(DATA_DIR / "demo_city.csv")

    metadata = pd.DataFrame([{
        "launch_date": "DEMO",
        "last_data_date": "DEMO"
    }])

    return overall, city, metadata

try:
    overall, city, metadata = load_data()
except Exception as error:
    st.error(f"Demo data loading error: {error}")
    st.stop()

day = overall[overall["time_band"] == "Day"].iloc[0]
night = overall[overall["time_band"] == "Night"].iloc[0]

st.subheader("Executive Overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Delivered Orders", f"{int(overall.total_orders.sum()):,}")
c2.metric("Day Contribution", f"₹{day.total_contribution:,.0f}")
c3.metric("Night Contribution", f"₹{night.total_contribution:,.0f}")
c4.metric("Night Contribution / Order", f"₹{night.contribution_per_order:,.2f}")

st.divider()
st.subheader("Day vs Night Performance")

a, b, c, d = st.columns(4)
a.metric("Day AOV", f"₹{day.aov:,.2f}")
b.metric("Night AOV", f"₹{night.aov:,.2f}")
c.metric("Day Orders", f"{int(day.total_orders):,}")
d.metric("Night Orders", f"{int(night.total_orders):,}")

chart1, chart2 = st.columns(2)

with chart1:
    fig = px.bar(
        overall,
        x="time_band",
        y="total_contribution",
        color="time_band",
        title="Total Contribution: Day vs Night",
        labels={
            "time_band": "Time Band",
            "total_contribution": "Contribution (INR)"
        },
        color_discrete_map={
            "Day": "#f5e642",
            "Night": "#9b72cf"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with chart2:
    fig = px.bar(
        overall,
        x="time_band",
        y="contribution_per_order",
        color="time_band",
        title="Contribution per Order",
        labels={
            "time_band": "Time Band",
            "contribution_per_order": "INR / Order"
        },
        color_discrete_map={
            "Day": "#f5e642",
            "Night": "#9b72cf"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("City-wise Night Profitability")

night_city = city[city["time_band"] == "Night"].copy()
night_city = night_city.sort_values("contribution_per_order")

fig = px.bar(
    night_city,
    x="city",
    y="contribution_per_order",
    color="contribution_per_order",
    color_continuous_scale="Plasma",
    title="Night Contribution per Order by City",
    labels={
        "city": "City",
        "contribution_per_order": "Contribution per Order (INR)"
    }
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("City-wise Business Summary")

display = city.copy()
display["total_gmv"] = display["total_gmv"].map(lambda x: f"₹{x:,.2f}")
display["net_revenue"] = display["net_revenue"].map(lambda x: f"₹{x:,.2f}")
display["total_contribution"] = display["total_contribution"].map(lambda x: f"₹{x:,.2f}")
display["contribution_per_order"] = display["contribution_per_order"].map(lambda x: f"₹{x:,.2f}")
display["aov"] = display["aov"].map(lambda x: f"₹{x:,.2f}")
display["total_orders"] = display["total_orders"].map(lambda x: f"{x:,}")

st.dataframe(display, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Business Insights")

st.markdown("""
- **Day operations:** The illustrative demo dataset shows positive contribution.
- **Night operations:** The illustrative demo dataset shows negative contribution.
- **City-level differences:** The demo highlights how profitability can vary across cities.
- **Fixed costs:** Store operating costs can materially affect night-time profitability.
""")

st.caption(
    "Source: Synthetic demonstration dataset | "
    f"Analysis period: {metadata.iloc[0]['launch_date']} to "
    f"{metadata.iloc[0]['last_data_date']} | "
    "Currency: INR"
)
