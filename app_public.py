import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

px.defaults.template = "plotly_dark"

st.set_page_config(
    page_title="Zippto Night Owl | Public Dashboard",
    page_icon="🌙",
    layout="wide",
)

DATA_DIR = Path("data/public")
DASHBOARD_URL = "https://zippto-night-owl-demo.streamlit.app/"

st.markdown("""
<style>
.stApp { background-color: #100d1c; }
[data-testid="stMetric"] {
    background: #211a35; border: 1px solid #42335f;
    padding: 14px; border-radius: 12px;
}
h1, h2, h3 { color: #f5e642 !important; }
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
    detail = pd.read_csv(DATA_DIR / "dashboard_week_hour_summary.csv")
    repeat = pd.read_csv(DATA_DIR / "dashboard_repeat_summary.csv")
    experiment = pd.read_csv(DATA_DIR / "dashboard_experiment_summary.csv")
    return overall, city, metadata, detail, repeat, experiment

try:
    overall, city, metadata, detail, repeat, experiment = load_data()
    required = {
        "city", "week_start", "hour_band", "time_band", "delivered_orders",
        "gmv", "net_revenue", "variable_cost", "variable_contribution",
        "aov", "on_time_pct", "buyers", "repeat_buyers", "repeat_rate_pct"
    }
    if not required.issubset(detail.columns):
        st.error(f"Weekly/hour aggregate is missing columns: {sorted(required - set(detail.columns))}")
        st.stop()
    if not {"experiment_group", "assigned_users", "night_buyers",
            "total_night_orders", "orders_per_assigned_user",
            "conversion_rate_pct", "aov", "variable_contribution",
            "variable_contribution_per_order"}.issubset(experiment.columns):
        st.error("Experiment aggregate is missing required columns.")
        st.stop()
except FileNotFoundError as error:
    st.error(f"Missing aggregate file: {error}. Run src/create_dashboard_aggregates.py first.")
    st.stop()
except Exception as error:
    st.error(f"Aggregate data loading error: {error}")
    st.stop()

# Sidebar filters
st.sidebar.title("Dashboard Filters")
all_cities = sorted(detail["city"].dropna().unique().tolist())
selected_cities = st.sidebar.multiselect("City", all_cities, default=all_cities)
all_hours = sorted(detail["hour_band"].dropna().unique().tolist())
selected_hours = st.sidebar.multiselect("Hour Band", all_hours, default=all_hours)
week_values = sorted(detail["week_start"].dropna().astype(str).unique().tolist())
selected_weeks = st.sidebar.multiselect("Week", week_values, default=week_values)
experiment_choice = st.sidebar.selectbox(
    "Experiment Group",
    ["Both groups", "Control", "Free Delivery"],
)
st.sidebar.caption("City, hour-band and week filters apply to operating metrics. "
                    "Experiment Group applies to the experiment comparison.")

filtered = detail[
    detail["city"].isin(selected_cities)
    & detail["hour_band"].isin(selected_hours)
    & detail["week_start"].astype(str).isin(selected_weeks)
].copy()

st.subheader("Executive Overview")
if filtered.empty:
    st.warning("No rows match the selected city, hour-band and week filters.")
    st.stop()

orders = int(filtered["delivered_orders"].sum())
gmv = float(filtered["gmv"].sum())
net_revenue = float(filtered["net_revenue"].sum())
variable_cost = float(filtered["variable_cost"].sum())
variable_contribution = float(filtered["variable_contribution"].sum())
aov = gmv / orders if orders else 0
on_time = (
    (filtered["on_time_pct"] * filtered["delivered_orders"]).sum() / orders
    if orders else 0
)
repeat_row = repeat.iloc[0]
repeat_rate = float(repeat_row["repeat_rate_pct"])

k1, k2, k3, k4 = st.columns(4)
k1.metric("Delivered Orders", f"{orders:,}")
k2.metric("AOV", f"₹{aov:,.2f}")
k3.metric("On-time Delivery", f"{on_time:.2f}%")
k4.metric("Night Repeat Rate", f"{repeat_rate:.2f}%")

k5, k6, k7 = st.columns(3)
k5.metric("GMV", f"₹{gmv:,.0f}")
k6.metric("Net Revenue", f"₹{net_revenue:,.0f}")
k7.metric("Variable Contribution", f"₹{variable_contribution:,.0f}")

st.caption(
    f"Filtered operating view: {len(selected_cities)} cities, "
    f"{len(selected_hours)} hour bands, {len(selected_weeks)} weeks. "
    "Night repeat rate is the verified launch-period aggregate (not recalculated "
    "for the selected filters). Variable contribution excludes allocated fixed night-store costs."
)

st.divider()
st.subheader("Operating Performance by Time Band")
time_summary = (
    filtered.groupby("time_band", as_index=False)
    .agg(
        delivered_orders=("delivered_orders", "sum"),
        gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        variable_contribution=("variable_contribution", "sum"),
        variable_cost=("variable_cost", "sum"),
    )
)
time_summary["aov"] = time_summary["gmv"] / time_summary["delivered_orders"]
time_summary["contribution_per_order"] = (
    time_summary["variable_contribution"] / time_summary["delivered_orders"]
)
c1, c2 = st.columns(2)
with c1:
    fig = px.bar(time_summary, x="time_band", y="delivered_orders",
                 color="time_band", title="Delivered Orders by Time Band")
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = px.bar(time_summary, x="time_band", y="variable_contribution",
                 color="time_band", title="Variable Contribution by Time Band (₹)")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("City and Hour-Band Analysis")
city_hour = (
    filtered.groupby(["city", "hour_band"], as_index=False)
    .agg(delivered_orders=("delivered_orders", "sum"),
         gmv=("gmv", "sum"),
         variable_contribution=("variable_contribution", "sum"),
         on_time_numerator=("on_time_pct", lambda x: 0))
)
# Weighted on-time calculation from grouped aggregate inputs
ontime_parts = filtered.assign(
    on_time_orders=filtered["on_time_pct"] * filtered["delivered_orders"] / 100
).groupby(["city", "hour_band"], as_index=False).agg(
    on_time_orders=("on_time_orders", "sum"),
    delivered_orders=("delivered_orders", "sum")
)
city_hour = city_hour.drop(columns=["on_time_numerator"]).merge(
    ontime_parts, on=["city", "hour_band"], suffixes=("", "_weighted")
)
city_hour["on_time_pct"] = (
    100 * city_hour["on_time_orders"] / city_hour["delivered_orders_weighted"]
)
fig = px.bar(
    city_hour, x="city", y="variable_contribution", color="hour_band",
    barmode="group", title="Variable Contribution by City and Hour Band (₹)"
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(
    city_hour[["city", "hour_band", "delivered_orders", "gmv",
               "variable_contribution", "on_time_pct"]],
    use_container_width=True, hide_index=True
)

st.divider()
st.subheader("Free Delivery Experiment: Control vs Treatment")
exp_view = experiment.copy()
if experiment_choice == "Control":
    exp_view = exp_view[exp_view["experiment_group"].str.lower() == "control"]
elif experiment_choice == "Free Delivery":
    exp_view = exp_view[exp_view["experiment_group"].str.lower().isin(
        ["free_delivery", "free delivery", "treatment"]
    )]

if exp_view.empty:
    st.warning("No experiment rows found for the selected group.")
else:
    exp_display = exp_view.copy()
    exp_display["group_label"] = exp_display["experiment_group"].str.replace(
        "_", " ", regex=False
    ).str.title()
    exp_display["contribution_per_order"] = exp_display[
        "variable_contribution_per_order"
    ]
    metric_cols = st.columns(len(exp_display))
    for col, (_, row) in zip(metric_cols, exp_display.iterrows()):
        label = str(row["group_label"])
        with col:
            st.markdown(f"**{label}**")
            st.metric("Assigned Users", f"{int(row['assigned_users']):,}")
            st.metric("Night Orders", f"{int(row['total_night_orders']):,}")
            st.metric("Orders / Assigned User", f"{row['orders_per_assigned_user']:.4f}")
            st.metric("Conversion", f"{row['conversion_rate_pct']:.2f}%")
            st.metric("AOV", f"₹{row['aov']:,.2f}")
            st.metric("Variable Contribution", f"₹{row['variable_contribution']:,.0f}")
            st.metric("Contribution / Order", f"₹{row['contribution_per_order']:,.2f}")

    fig = px.bar(
        exp_view.assign(group_label=exp_view["experiment_group"].str.replace(
            "_", " ", regex=False
        ).str.title()),
        x="group_label", y="orders_per_assigned_user",
        color="group_label", title="Night Orders per Assigned User"
    )
    st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Experiment contribution is variable contribution (net revenue less rider and "
    "packaging costs); it excludes fixed night-store costs. Experiment metrics are "
    "aggregated by assigned group. No individual-level records are displayed."
)

st.divider()
st.subheader("Business Insights")
night = overall[overall["time_band"].astype(str).str.lower() == "night"]
if not night.empty:
    night_row = night.iloc[0]
    st.markdown(
        f"- **Verified night contribution after allocated store costs:** "
        f"₹{night_row['total_contribution']:,.2f} "
        f"({night_row['contribution_per_order']:,.2f} per night order)."
    )
st.markdown(
    f"- **Filtered operating on-time delivery:** {on_time:.2f}%.\n"
    f"- **Verified launch-period night repeat rate:** {repeat_rate:.2f}%.\n"
    "- **Decision focus:** improve sustainable contribution, not order growth alone."
)

st.divider()
meta = metadata.iloc[0]
st.subheader("Analysis Information")
m1, m2, m3 = st.columns(3)
m1.metric("Launch Date", str(meta["launch_date"]))
m2.metric("Last Data Date", str(meta["last_data_date"]))
m3.metric("Nights Analysed", str(meta["nights_in_analysis"]))
st.caption(
    "Source: privacy-safe aggregate business dataset | Currency: INR | "
    "No order IDs, customer IDs, or transaction-level records are exposed."
)
