import streamlit as st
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
    overall = pd.read_csv(DATA_DIR / "overall_summary.csv")
    city = pd.read_csv(DATA_DIR / "city_summary.csv")
    metadata = pd.read_csv(DATA_DIR / "project_metadata.csv")
    return overall, city, metadata

try:
    overall, city, metadata = load_data()

    required_overall = {
        "time_band", "total_orders", "total_gmv",
        "net_revenue", "total_contribution",
        "contribution_per_order", "aov"
    }

    if not required_overall.issubset(overall.columns):
        st.error("Overall summary CSV is missing required columns.")
        st.stop()

    if not {"city", "time_band", "contribution_per_order"}.issubset(city.columns):
        st.error("City summary CSV is missing required columns.")
        st.stop()

    day = overall[overall["time_band"] == "Day"].iloc[0]
    night = overall[overall["time_band"] == "Night"].iloc[0]

except Exception as error:
    st.error(f"Actual aggregate data loading error: {error}")
    st.stop()

st.subheader("Executive Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Delivered Orders",
    f"{int(overall['total_orders'].sum()):,}"
)
c2.metric(
    "Day Contribution",
    f"₹{day['total_contribution']:,.0f}"
)
c3.metric(
    "Night Contribution",
    f"₹{night['total_contribution']:,.0f}"
)
c4.metric(
    "Night Contribution / Order",
    f"₹{night['contribution_per_order']:,.2f}"
)

st.divider()
st.subheader("Day vs Night Performance")

a, b, c, d = st.columns(4)

a.metric("Day AOV", f"₹{day['aov']:,.2f}")
b.metric("Night AOV", f"₹{night['aov']:,.2f}")
c.metric("Day Orders", f"{int(day['total_orders']):,}")
d.metric("Night Orders", f"{int(night['total_orders']):,}")

night_share = (
    night["total_orders"] / overall["total_orders"].sum()
) * 100

st.metric("Night Order Share", f"{night_share:.2f}%")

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

currency_columns = [
    "total_gmv", "net_revenue", "variable_cost",
    "variable_contribution", "store_cost",
    "total_contribution", "contribution_per_order", "aov"
]

for column in currency_columns:
    if column in display.columns:
        display[column] = display[column].map(
            lambda x: f"₹{x:,.2f}"
        )

display["total_orders"] = display["total_orders"].map(
    lambda x: f"{int(x):,}"
)

st.dataframe(display, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Business Insights")

worst_city = night_city.sort_values(
    "contribution_per_order"
).iloc[0]

best_city = night_city.sort_values(
    "contribution_per_order", ascending=False
).iloc[0]

st.markdown(f"""
- **Day operations:** Generated positive total contribution of ₹{day['total_contribution']:,.2f}.
- **Night operations:** Recorded negative total contribution of ₹{night['total_contribution']:,.2f}.
- **Night order share:** {night_share:.2f}% of delivered orders.
- **Lowest night profitability:** {worst_city['city']} at ₹{worst_city['contribution_per_order']:,.2f} contribution per order.
- **Best night profitability:** {best_city['city']} at ₹{best_city['contribution_per_order']:,.2f} contribution per order.
- **Business implication:** Night operations need city-level cost and pricing optimisation.
""")

st.divider()
st.subheader("Analysis Information")

meta = metadata.iloc[0]

m1, m2, m3 = st.columns(3)
m1.metric("Launch Date", str(meta["launch_date"]))
m2.metric("Last Data Date", str(meta["last_data_date"]))
m3.metric("Nights Analysed", str(meta["nights_in_analysis"]))

st.caption(
    "Source: Aggregate-only business dataset | "
    f"Analysis period: {meta['launch_date']} to {meta['last_data_date']} | "
    "Currency: INR | No individual-level records displayed."
)
