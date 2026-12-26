
import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# Consistent dark styling for all Plotly charts
px.defaults.template = "plotly_dark"

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl | CFO Dashboard",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.caption("Late-night orders: Growth, Unit Economics & Profitability")

DB_PATH = "data/processed/zippto_public.duckdb"


# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    con = duckdb.connect(DB_PATH, read_only=True)

    orders = con.execute("""
        SELECT
            o.*,
            COALESCE(e.experiment_group, 'unassigned') AS experiment_group
        FROM orders_clean o
        LEFT JOIN experiment_assignment e
            ON o.customer_id = e.customer_id
        WHERE o.created_at >= '2026-09-28'
          AND COALESCE(o.is_test, FALSE) = FALSE
    """).fetchdf()

    refunds = con.execute("""
        SELECT
            order_id_original,
            ABS(gmv) AS refund_amount
        FROM refunds_clean
    """).fetchdf()

    con.close()

    orders["created_at"] = pd.to_datetime(orders["created_at"])
    orders["date"] = orders["created_at"].dt.date
    orders["hour"] = orders["created_at"].dt.hour

    orders["time_band"] = orders["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    orders["week"] = (
        orders["created_at"]
        .dt.to_period("W")
        .astype(str)
    )

    orders["net_revenue"] = (
        0.22 * (orders["gmv"] - orders["discount"])
        + orders["delivery_fee"]
    )

    orders["rider_cost"] = orders["hour"].apply(
        lambda h: 58 if h < 4 else
        42 if h in [4, 5, 22, 23] else 34
    )

    orders["variable_cost"] = 7 + orders["rider_cost"]

    orders["variable_contribution"] = (
        orders["net_revenue"] - orders["variable_cost"]
    )

    # Link refunds to original orders
    refund_map = (
        refunds.groupby("order_id_original")["refund_amount"]
        .sum()
        .to_dict()
    )

    orders["refund_amount"] = (
        orders["order_id"].map(refund_map).fillna(0)
    )

    return orders


try:
    df = load_data()
except Exception as error:
    st.error(f"Database loading error: {error}")
    st.stop()


# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("Dashboard Filters")

cities = sorted(df["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

min_date = df["created_at"].min().date()
max_date = df["created_at"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_bands = st.sidebar.multiselect(
    "Hour Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

# WEEK FILTER
available_weeks = sorted(df["week"].unique())

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    available_weeks,
    default=available_weeks
)

selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    sorted(df["experiment_group"].unique()),
    default=sorted(df["experiment_group"].unique())
)

if len(date_range) != 2:
    st.warning("Please select a start date and end date.")
    st.stop()

start_date, end_date = date_range


# ---------------- APPLY FILTERS ----------------
filtered = df[
    (df["city"].isin(selected_cities)) &
    (df["date"] >= start_date) &
    (df["date"] <= end_date) &
    (df["week"].isin(selected_weeks)) &
    (df["time_band"].isin(selected_bands)) &
    (df["experiment_group"].isin(selected_groups))
].copy()

delivered = filtered[
    filtered["status"] == "DELIVERED"
].copy()

cancelled = filtered[
    filtered["status"] == "CANCELLED"
].copy()



# ---------------- STORE COST ----------------
# Count calendar nights inside the selected date range and selected weeks.
calendar_dates = pd.date_range(
    start=start_date,
    end=end_date,
    freq="D"
)
calendar_weeks = calendar_dates.to_period("W").astype(str)
selected_nights = sum(week in selected_weeks for week in calendar_weeks)

# Verified from stores.csv: 4 night-enabled stores in each of the 4 cities.
NIGHT_STORES_PER_CITY = 4
NIGHT_STORE_COST_PER_STORE_PER_NIGHT = 2300

night_store_cost = (
    len(selected_cities)
    * NIGHT_STORES_PER_CITY
    * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
    * selected_nights
    if "Night" in selected_bands else 0
)
night_delivered = delivered[
    delivered["time_band"] == "Night"
]

night_variable_contribution = (
    night_delivered["variable_contribution"].sum()
)

night_contribution = (
    night_variable_contribution - night_store_cost
)

day_contribution = delivered.loc[
    delivered["time_band"] == "Day",
    "variable_contribution"
].sum()

total_contribution = day_contribution + night_contribution


# ---------------- KPI SECTION ----------------
st.subheader("Business Overview")

total_orders = len(delivered)
total_gmv = delivered["gmv"].sum()
net_revenue = delivered["net_revenue"].sum()

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

cancellation_rate = (
    len(cancelled) / len(filtered) * 100
    if len(filtered) else 0
)

refund_rate = (
    delivered["refund_amount"].sum() /
    total_gmv * 100
    if total_gmv else 0
)

# Two KPI cards per row keep long currency values readable on laptop screens.
kpi_rows = [
    ("Delivered Orders", f"{total_orders:,}"),
    ("Total GMV", f"₹{total_gmv:,.0f}"),
    ("Net Revenue", f"₹{net_revenue:,.0f}"),
    ("Average Order Value", f"₹{aov:,.2f}"),
    ("Total Contribution (After Store Cost)", f"₹{total_contribution:,.0f}"),
    ("Night Store Cost", f"₹{night_store_cost:,.0f}"),
    ("Cancellation Rate", f"{cancellation_rate:.2f}%"),
    ("Refund GMV Rate", f"{refund_rate:.2f}%"),
]
for index in range(0, len(kpi_rows), 2):
    left, right = st.columns(2, gap="large")
    left.metric(*kpi_rows[index])
    right.metric(*kpi_rows[index + 1])
st.caption("Refund GMV Rate = linked refund amount ÷ delivered-order GMV, grouped by the original order filters.")

st.divider()


# ---------------- TIME BAND ANALYSIS ----------------
st.subheader("Day vs Night Performance")

if not delivered.empty:

    band_summary = (
        delivered.groupby("time_band")
        .agg(
            orders=("order_id", "nunique"),
            GMV=("gmv", "sum"),
            revenue=("net_revenue", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
        .reset_index()
    )

    band_summary["contribution"] = (
        band_summary["variable_contribution"]
    )

    band_summary.loc[
        band_summary["time_band"] == "Night",
        "contribution"
    ] -= night_store_cost

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            band_summary,
            x="time_band",
            y="orders",
            color="time_band",
            title="Delivered Orders: Day vs Night",
            text_auto=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            band_summary,
            x="time_band",
            y="contribution",
            color="time_band",
            title="Contribution After Night Store Cost: Day vs Night",
            text_auto=".2s"
        )

        fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)


# ---------------- CITY PROFITABILITY ----------------
st.subheader("City-wise Night Profitability")

city_night = delivered[
    delivered["time_band"] == "Night"
].copy()

if selected_cities:
    city_summary = (
        city_night.groupby("city")
        .agg(
            orders=("order_id", "nunique"),
            GMV=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
        .reindex(selected_cities, fill_value=0)
        .rename_axis("city")
        .reset_index()
    )

    city_summary["store_cost"] = (
        NIGHT_STORES_PER_CITY
        * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
        * selected_nights
        if "Night" in selected_bands else 0
    )

    city_summary["contribution"] = (
        city_summary["variable_contribution"] - city_summary["store_cost"]
    )

    city_summary["contribution_per_order"] = (
        city_summary["contribution"] / city_summary["orders"].replace(0, pd.NA)
    ).fillna(0)

    city_display = city_summary.rename(columns={
        "city": "City",
        "orders": "Night Delivered Orders",
        "GMV": "GMV (₹)",
        "net_revenue": "Net Revenue (₹)",
        "variable_contribution": "Variable Contribution (₹)",
        "store_cost": "Night Store Cost (₹)",
        "contribution": "Contribution After Store Cost (₹)",
        "contribution_per_order": "Contribution / Order (₹)"
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            city_display,
            x="City",
            y="Contribution After Store Cost (₹)",
            color="Contribution After Store Cost (₹)",
            title="Night Contribution by City (After Store Cost)",
            text_auto=".2s"
        )
        fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            city_display,
            x="City",
            y="Night Delivered Orders",
            title="Night Orders by City",
            text_auto=True
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_display.round(2),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("Select at least one city to view city-wise profitability.")


# ---------------- REFUND & CANCELLATION ----------------
st.subheader("Quality & Cancellation Analysis")

quality = filtered.groupby("time_band").agg(
    total_orders=("order_id", "nunique"),
    cancelled_orders=(
        "status",
        lambda x: (x == "CANCELLED").sum()
    ),
    refund_amount=("refund_amount", "sum")
).reset_index()

fig = px.bar(
    quality,
    x="time_band",
    y="cancelled_orders",
    title="Cancelled Orders by Time Band",
    text_auto=True
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- EXPERIMENT ANALYSIS ----------------
st.subheader("Free Delivery Experiment")

exp_data = delivered[
    delivered["time_band"] == "Night"
]

if not exp_data.empty:
    exp_summary = (
        exp_data.groupby("experiment_group")
        .agg(
            night_orders=("order_id", "nunique"),
            GMV=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            variable_contribution=("variable_contribution", "sum")
        )
        .reset_index()
    )

    exp_summary["variable_contribution_per_order"] = (
        exp_summary["variable_contribution"] /
        exp_summary["night_orders"].replace(0, pd.NA)
    ).fillna(0)

    exp_display = exp_summary.rename(columns={
        "experiment_group": "Experiment Group",
        "night_orders": "Night Delivered Orders",
        "GMV": "GMV (₹)",
        "net_revenue": "Net Revenue (₹)",
        "variable_contribution": "Variable Contribution (₹)",
        "variable_contribution_per_order": "Variable Contribution / Order (₹)"
    })

    st.caption(
        "Experiment contribution is variable contribution only: net revenue less packaging and rider costs. "
        "It excludes fixed night-store costs (₹2,300 per enabled store per night)."
    )

    st.dataframe(
        exp_display.round(2),
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        exp_display,
        x="Experiment Group",
        y="Night Delivered Orders",
        title="Night Orders by Experiment Group",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No delivered night orders match the selected filters.")


# ---------------- ORDER DRILLDOWN ----------------
st.subheader("Order-level Drilldown")

st.caption(
    "Privacy note: Order and customer identifiers are pseudonymous "
    "SHA-256 hashes, not real-world identities. Transaction-level "
    "records are provided for analytical drilldown."
)

columns = [
    "order_id",
    "customer_id",
    "city",
    "created_at",
    "time_band",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "net_revenue",
    "refund_amount",
    "experiment_group"
]

display_data = (
    filtered[columns]
    .sort_values("created_at", ascending=False)
    .rename(columns={
        "order_id": "Pseudonymous Order ID",
        "customer_id": "Pseudonymous Customer ID",
        "created_at": "Order Timestamp",
        "gmv": "GMV (INR)",
        "discount": "Discount (INR)",
        "delivery_fee": "Delivery Fee (INR)",
        "net_revenue": "Net Revenue (INR)",
        "refund_amount": "Refund Amount (INR)"
    })
)

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)

csv = display_data.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Orders CSV",
    data=csv,
    file_name="zippto_filtered_orders.csv",
    mime="text/csv"
)


# ---------------- CUSTOM THEME ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #100D20;
    --surface: #211934;
    --surface-2: #30234F;
    --purple: #7254A0;
    --neon: #D9FF36;
    --white: #F7F4FF;
    --muted: #BDB3D8;
    --border: #49365F;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, #30204E 0%, transparent 35%),
        linear-gradient(135deg, #100D20, #171329 65%, #100D20);
    color: var(--white);
    font-family: 'Outfit', sans-serif;
}

.block-container {
    width: 100%;
    max-width: 100%;
    /* Keep the page title below Streamlit's top toolbar. */
    padding: 4.5rem clamp(1rem, 2.5vw, 2.5rem) 3rem;
}

/* Match Streamlit's toolbar to the dashboard instead of showing a white strip. */
header[data-testid="stHeader"] {
    background: rgba(16, 13, 32, 0.98) !important;
    height: 3.5rem;
}

header[data-testid="stHeader"] [data-testid="stToolbar"] {
    background: transparent !important;
}

/* Give the title enough breathing room and prevent glyph clipping. */
.block-container h1 {
    margin-top: 0.35rem !important;
    padding-top: 0.15rem !important;
    line-height: 1.25 !important;
    overflow: visible !important;
}

h1, h2, h3 {
    color: #FFFFFF !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 800 !important;
}

p, label, span {
    font-family: 'Outfit', sans-serif;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #211934, #171329);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] h2 {
    color: var(--neon) !important;
    font-size: 21px !important;
}

section[data-testid="stSidebar"] label {
    color: #E9E2F7 !important;
    font-weight: 600 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #352650, #211934);
    border: 1px solid #594475;
    border-bottom: 4px solid var(--neon);
    border-radius: 18px;
    padding: 20px 22px;
    min-height: 125px;
    min-width: 0;
    box-shadow: 0 10px 30px rgba(0,0,0,.22);
    transition: all .25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: var(--neon);
    box-shadow: 0 12px 32px rgba(217,255,54,.12);
}

[data-testid="stMetricLabel"] {
    color: #C9BCE0 !important;
    font-size: 13px !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: clamp(20px, 1.65vw, 27px) !important;
    font-weight: 900 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    overflow-wrap: anywhere !important;
    word-break: normal !important;
}

[data-testid="stMetricDelta"] {
    font-weight: 700 !important;
}

div[data-testid="stDateInput"] input {
    background: #211934 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #7254A0 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    min-height: 45px !important;
    color-scheme: dark !important;
}

div[data-testid="stDateInput"] input:focus {
    border: 1px solid #D9FF36 !important;
    box-shadow: 0 0 0 2px rgba(217,255,54,.15) !important;
}

div[data-testid="stDateInput"] button {
    color: #D9FF36 !important;
    background: transparent !important;
}

div[data-baseweb="popover"] {
    background: #211934 !important;
    border: 1px solid #7254A0 !important;
    border-radius: 14px !important;
}

div[data-baseweb="calendar"] {
    background: #211934 !important;
    color: #FFFFFF !important;
}

div[data-baseweb="calendar"] * {
    color: #FFFFFF !important;
}

div[data-baseweb="calendar"] button {
    border-radius: 8px !important;
}

div[data-baseweb="calendar"] button[aria-selected="true"] {
    background: #D9FF36 !important;
    color: #171329 !important;
}

div[data-baseweb="calendar"] button:hover {
    background: #49365F !important;
}

div[data-baseweb="calendar"] [aria-disabled="true"] {
    color: #716982 !important;
}

div[data-baseweb="select"] > div {
    background: #211934 !important;
    border: 1px solid #7254A0 !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
}

div[data-baseweb="tag"] {
    background: #49336C !important;
    border: 1px solid #7254A0 !important;
    border-radius: 8px !important;
}

div[data-baseweb="tag"] span {
    color: #FFFFFF !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="select"] input {
    color: #FFFFFF !important;
}

input, textarea {
    background: #211934 !important;
    color: #FFFFFF !important;
    border-color: #7254A0 !important;
}

div[data-testid="stPlotlyChart"] {
    background: #211934;
    border: 1px solid #49365F;
    border-radius: 18px;
    padding: 12px;
    box-shadow: 0 8px 25px rgba(0,0,0,.15);
}

div[data-testid="stPlotlyChart"] .js-plotly-plot,
div[data-testid="stPlotlyChart"] .plot-container,
div[data-testid="stPlotlyChart"] .svg-container {
    background: #211934 !important;
}

div[data-testid="stPlotlyChart"] .modebar {
    background: rgba(33,25,52,.85) !important;
    border-radius: 8px;
}

div[data-testid="stDataFrame"] {
    background: #211934;
    border: 1px solid #49365F;
    border-radius: 16px;
    padding: 10px;
}

.stDownloadButton button {
    background: var(--neon) !important;
    color: #171329 !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 800 !important;
    padding: 11px 20px !important;
    transition: .2s ease;
}

.stDownloadButton button:hover {
    background: #C4EE22 !important;
    transform: translateY(-2px);
}

.stButton button {
    background: #49336C;
    color: #FFFFFF;
    border: 1px solid #7254A0;
    border-radius: 10px;
    font-weight: 700;
}

hr {
    border-color: #49365F !important;
}

.stCaption {
    color: var(--muted) !important;
}

::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: #171329;
}

::-webkit-scrollbar-thumb {
    background: #7254A0;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #D9FF36;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem 0.8rem 2rem;
    }

    [data-testid="stMetric"] {
        padding: 14px;
        min-height: 105px;
    }

    [data-testid="stMetricValue"] {
        font-size: 19px !important;
    }

    div[data-testid="stPlotlyChart"] {
        padding: 6px;
    }
}
</style>
""", unsafe_allow_html=True)
