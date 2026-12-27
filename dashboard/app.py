
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "cleaned"
DATA_PATH = DATA_DIR / "delivered_orders.csv"
REFUND_PATH = DATA_DIR / "refunds.csv"

LAUNCH_DATE = pd.Timestamp("2026-09-28")

# Unit economics assumptions
GROSS_MARGIN = 0.22
PACKAGING_COST = 7
NIGHT_STORE_COST = 2300
NIGHT_ENABLED_STORES = 16


# =====================================================
# 2. LOAD AND PREPARE DATA
# =====================================================

@st.cache_data
def load_data(path):

    df = pd.read_csv(path)

    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce",
        utc=True
    ).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

    df = df.dropna(subset=["created_at_ist"]).copy()

    # Remove test orders
    if "is_test" in df.columns:

        test_flag = (
            df["is_test"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["true", "1", "yes"])
        )

        df = df[~test_flag].copy()

    # Keep orders from launch date
    df = df[
        df["created_at_ist"] >= LAUNCH_DATE
    ].copy()

    numeric_columns = [
        "gmv",
        "discount",
        "delivery_fee",
        "delivered_minutes",
        "promised_minutes"
    ]

    for col in numeric_columns:

        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    for col in ["gmv", "discount", "delivery_fee"]:

        if col in df.columns:
            df[col] = df[col].fillna(0)

    return df


try:

    orders = load_data(DATA_PATH)

except Exception as e:

    st.error(f"Dataset loading error: {e}")
    st.stop()


if orders.empty:

    st.error("No eligible delivered orders found.")
    st.stop()


# =====================================================
# 3. DATA PREPARATION
# =====================================================

orders["hour"] = orders["created_at_ist"].dt.hour

orders["date"] = orders["created_at_ist"].dt.date

orders["time_period"] = np.where(
    orders["hour"].between(0, 3),
    "Night",
    "Day"
)


# =====================================================
# 4. CONTRIBUTION CALCULATION
# =====================================================

orders["Net_Revenue"] = (
    GROSS_MARGIN * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["Rider_Cost"] = np.select(
    [
        orders["hour"].between(0, 3),
        orders["hour"].between(4, 5),
        orders["hour"].between(6, 21),
        orders["hour"].between(22, 23)
    ],
    [58, 42, 34, 42],
    default=0
)

orders["Packaging_Cost"] = PACKAGING_COST

orders["Contribution_Before_Store_Cost"] = (
    orders["Net_Revenue"]
    - orders["Rider_Cost"]
    - orders["Packaging_Cost"]
)


# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("Dashboard Filters")

cities = sorted(orders["city"].dropna().unique())

selected_city = st.sidebar.selectbox(
    "Select City",
    ["All Cities"] + cities
)

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    ["All", "Day", "Night"]
)

min_date = orders["date"].min()
max_date = orders["date"].max()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

filtered = orders.copy()

if selected_city != "All Cities":

    filtered = filtered[
        filtered["city"] == selected_city
    ]

if selected_period != "All":

    filtered = filtered[
        filtered["time_period"] == selected_period
    ]

if isinstance(selected_dates, (tuple, list)):

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        filtered = filtered[
            filtered["date"].between(start_date, end_date)
        ]

    elif len(selected_dates) == 1:

        filtered = filtered[
            filtered["date"] == selected_dates[0]
        ]

else:

    filtered = filtered[
        filtered["date"] == selected_dates
    ]


st.sidebar.success("Dataset loaded successfully")

st.sidebar.write(
    f"Total source records: {len(orders):,}"
)

st.sidebar.write(
    f"Filtered orders: {filtered['order_id'].nunique():,}"
)


# =====================================================
# 6. HEADER
# =====================================================

st.title("🌙 Zippto Night Owl Analytics")

st.subheader("Business Performance Dashboard")

st.caption(
    "Zippto Night Operations | Business Analytics"
)

st.divider()

if filtered.empty:

    st.warning("No records found for selected filters.")
    st.stop()


# =====================================================
# 7. KPI ANALYSIS
# =====================================================

st.header("Key Performance Indicators")

total_orders = filtered["order_id"].nunique()

night = filtered[
    filtered["time_period"] == "Night"
].copy()

day = filtered[
    filtered["time_period"] == "Day"
].copy()

night_orders = night["order_id"].nunique()

night_share = (
    night_orders / total_orders * 100
    if total_orders else 0
)

customer_orders = (
    night.groupby("customer_id")["order_id"].nunique()
)

repeat_customers = (customer_orders >= 2).sum()

total_night_customers = night["customer_id"].nunique()

repeat_rate = (
    repeat_customers / total_night_customers * 100
    if total_night_customers else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Night Orders", f"{night_orders:,}")
c3.metric("Night Order Share", f"{night_share:.2f}%")
c4.metric("Night Repeat Rate", f"{repeat_rate:.2f}%")

st.divider()


# =====================================================
# 8. DAY VS NIGHT PERFORMANCE
# =====================================================

st.header("Day vs Night Performance")


def calculate_aov(data):

    count = data["order_id"].nunique()

    return data["gmv"].sum() / count if count else 0


def calculate_on_time(data):

    valid = data.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )

    if valid.empty:
        return 0

    return (
        valid["delivered_minutes"]
        <= valid["promised_minutes"]
    ).mean() * 100


day_aov = calculate_aov(day)
night_aov = calculate_aov(night)

day_ontime = calculate_on_time(day)
night_ontime = calculate_on_time(night)

performance = pd.DataFrame({
    "Metric": [
        "AOV (₹)",
        "On-Time Delivery (%)"
    ],
    "Day": [
        day_aov,
        day_ontime
    ],
    "Night": [
        night_aov,
        night_ontime
    ]
})

c1, c2 = st.columns(2)

c1.metric("Day AOV", f"₹{day_aov:,.2f}")
c2.metric("Night AOV", f"₹{night_aov:,.2f}")

st.dataframe(
    performance,
    use_container_width=True,
    hide_index=True
)

st.bar_chart(
    performance.set_index("Metric")
)

st.divider()


# =====================================================
# 9. CITY ANALYSIS
# =====================================================

st.header("City Performance")

city_gmv = (
    filtered.groupby("city")
    .agg(
        Orders=("order_id", "nunique"),
        Delivered_GMV=("gmv", "sum")
    )
    .reset_index()
)

c1, c2 = st.columns(2)

with c1:

    st.subheader("City-wise Delivered GMV")

    st.bar_chart(
        city_gmv.set_index("city")[["Delivered_GMV"]]
    )

    st.dataframe(
        city_gmv,
        use_container_width=True,
        hide_index=True
    )

with c2:

    st.subheader("City-wise Night Orders")

    city_night = (
        night.groupby("city")["order_id"]
        .nunique()
        .reset_index(name="Night Orders")
    )

    st.bar_chart(
        city_night.set_index("city")
    )

    st.dataframe(
        city_night,
        use_container_width=True,
        hide_index=True
    )

st.divider()


# =====================================================
# 10. CONTRIBUTION ANALYSIS
# =====================================================

st.header("Contribution Margin Analysis")

contribution = (
    filtered.groupby("time_period")
    .agg(
        Orders=("order_id", "nunique"),
        Net_Revenue=("Net_Revenue", "sum"),
        Rider_Cost=("Rider_Cost", "sum"),
        Packaging_Cost=("Packaging_Cost", "sum"),
        Contribution=(
            "Contribution_Before_Store_Cost",
            "sum"
        )
    )
    .reset_index()
)

contribution["Contribution_Per_Order"] = (
    contribution["Contribution"]
    / contribution["Orders"]
)

contribution = contribution.rename(
    columns={"time_period": "Period"}
)

st.subheader("Day vs Night Contribution")

st.bar_chart(
    contribution.set_index("Period")[
        ["Contribution_Per_Order"]
    ]
)

st.dataframe(
    contribution,
    use_container_width=True,
    hide_index=True
)

city_contribution = (
    filtered.groupby("city")
    .agg(
        Orders=("order_id", "nunique"),
        Contribution=(
            "Contribution_Before_Store_Cost",
            "sum"
        )
    )
    .reset_index()
)

city_contribution["Contribution_Per_Order"] = (
    city_contribution["Contribution"]
    / city_contribution["Orders"]
)

st.subheader("City-wise Contribution Before Store Cost")

st.bar_chart(
    city_contribution.set_index("city")[
        ["Contribution_Per_Order"]
    ]
)

st.dataframe(
    city_contribution,
    use_container_width=True,
    hide_index=True
)

st.info(
    "Contribution excludes fixed night store costs. "
    "The historical fixed cost assumption is ₹2,300 per enabled store-night. "
    "Store activation dates by city are required for accurate filtered allocation."
)

st.divider()


# =====================================================
# 11. REFUND ANALYSIS
# =====================================================

st.header("Refund Analysis")

if REFUND_PATH.exists():

    try:

        refunds = pd.read_csv(REFUND_PATH)

        # Remove test refund transactions
        if "is_test" in refunds.columns:

            refund_test_flag = (
                refunds["is_test"]
                .astype(str)
                .str.strip()
                .str.lower()
                .isin(["true", "1", "yes"])
            )

            refunds = refunds[
                ~refund_test_flag
            ].copy()

        if "base_order_id" not in refunds.columns:

            st.warning(
                "Refund dataset does not contain base_order_id."
            )

        else:

            # Prepare original orders
            refund_orders = orders[
                [
                    "order_id",
                    "created_at_ist",
                    "time_period",
                    "city"
                ]
            ].drop_duplicates(
                subset=["order_id"]
            ).copy()

            # Apply dashboard filters to original-order cohort
            if selected_city != "All Cities":

                refund_orders = refund_orders[
                    refund_orders["city"] == selected_city
                ]

            if selected_period != "All":

                refund_orders = refund_orders[
                    refund_orders["time_period"] == selected_period
                ]

            if isinstance(selected_dates, (tuple, list)):

                if len(selected_dates) == 2:

                    start_date, end_date = selected_dates

                    refund_orders = refund_orders[
                        refund_orders["created_at_ist"].dt.date.between(
                            start_date,
                            end_date
                        )
                    ]

                elif len(selected_dates) == 1:

                    refund_orders = refund_orders[
                        refund_orders["created_at_ist"].dt.date
                        == selected_dates[0]
                    ]

            else:

                refund_orders = refund_orders[
                    refund_orders["created_at_ist"].dt.date
                    == selected_dates
                ]

            # Rename columns BEFORE merge.
            # This avoids duplicate city/time/date column conflicts.
            refund_orders = refund_orders.rename(
                columns={
                    "order_id": "original_order_id",
                    "created_at_ist": "original_created_at",
                    "time_period": "original_time_period",
                    "city": "original_city"
                }
            )

            # Merge using only uniquely named original-order columns
            refund_details = refunds.merge(
                refund_orders,
                left_on="base_order_id",
                right_on="original_order_id",
                how="inner"
            )

            # Count distinct refunded original orders
            refunded_counts = (
                refund_details.groupby("original_time_period")[
                    "base_order_id"
                ]
                .nunique()
                .rename("refunded_orders")
            )

            # Count original delivered orders
            order_counts = (
                refund_orders.groupby("original_time_period")[
                    "original_order_id"
                ]
                .nunique()
                .rename("total_orders")
            )

            refund_analysis = pd.concat(
                [order_counts, refunded_counts],
                axis=1
            ).fillna(0)

            refund_analysis["refund_rate_pct"] = np.where(
                refund_analysis["total_orders"] > 0,
                refund_analysis["refunded_orders"]
                / refund_analysis["total_orders"] * 100,
                0
            )

            # Calculate absolute refund amount
            refund_details["refund_amount"] = (
                pd.to_numeric(
                    refund_details["gmv"],
                    errors="coerce"
                ).abs()
            )

            refund_amounts = (
                refund_details.groupby("original_time_period")[
                    "refund_amount"
                ]
                .sum()
                .rename("total_refund_amount")
            )

            refund_analysis = refund_analysis.join(
                refund_amounts
            ).fillna(0)

            # Ensure both Day and Night appear
            refund_analysis = refund_analysis.reindex(
                ["Day", "Night"],
                fill_value=0
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Day Refund Rate",
                f"{refund_analysis.loc['Day', 'refund_rate_pct']:.2f}%"
            )

            col2.metric(
                "Night Refund Rate",
                f"{refund_analysis.loc['Night', 'refund_rate_pct']:.2f}%"
            )

            st.subheader("Refund Rate Comparison")

            st.dataframe(
                refund_analysis.reset_index(
                    names="Original Order Period"
                ),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Refund Amount by Original Order Period")

            st.bar_chart(
                refund_analysis["total_refund_amount"]
            )

            day_rate = refund_analysis.loc[
                "Day",
                "refund_rate_pct"
            ]

            night_rate = refund_analysis.loc[
                "Night",
                "refund_rate_pct"
            ]

            if night_rate > day_rate:

                st.warning(
                    f"Night refund rate: {night_rate:.2f}% | "
                    f"Day refund rate: {day_rate:.2f}%. "
                    "Investigate the higher night refund rate."
                )

            else:

                st.info(
                    f"Day refund rate: {day_rate:.2f}% | "
                    f"Night refund rate: {night_rate:.2f}%."
                )

            st.caption(
                "Refunds are attributed to the original delivered "
                "order's city, date and Day/Night period. "
                "Dashboard filters apply to the original-order cohort."
            )

    except Exception as e:

        st.error(f"Refund analysis error: {e}")

else:

    st.warning("Refund dataset not found.")

st.divider()


# =====================================================
# 12. FREE DELIVERY EXPERIMENT
# =====================================================

st.header("Free Delivery Experiment")

experiment = pd.DataFrame({
    "Group": [
        "Control",
        "Free Delivery"
    ],
    "Assigned Users": [
        20902,
        21098
    ],
    "Night Orders": [
        13589,
        15754
    ],
    "Orders per User": [
        0.6501,
        0.7467
    ]
})

c1, c2, c3 = st.columns(3)

c1.metric("Control Orders / User", "0.6501")
c2.metric("Free Delivery Orders / User", "0.7467")
c3.metric("Observed Order Lift", "+14.85%")

st.bar_chart(
    experiment.set_index("Group")[["Orders per User"]]
)

st.dataframe(
    experiment,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Historical experiment results. Observed lift does not prove "
    "statistical significance or profitability."
)

st.divider()


# =====================================================
# 13. HISTORICAL NIGHT ORDER FORECAST
# =====================================================

st.header("Historical Night Order Forecast")

forecast = pd.DataFrame({
    "Date": [
        "23 Nov 2026",
        "24 Nov 2026",
        "25 Nov 2026",
        "26 Nov 2026",
        "27 Nov 2026",
        "28 Nov 2026",
        "29 Nov 2026"
    ],
    "Forecast Orders": [
        505,
        506,
        505,
        498,
        506,
        504,
        504
    ]
})

c1, c2, c3 = st.columns(3)

c1.metric("Forecast Period", "7 Days")
c2.metric("Total Forecast Orders", "3,528")
c3.metric("Average Orders / Day", "504")

st.line_chart(
    forecast.set_index("Date")
)

st.dataframe(
    forecast,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Historical forecast exercise through 29 November 2026. "
    "This is not a current forecast."
)

c1, c2, c3 = st.columns(3)

c1.metric("MAE", "17.35")
c2.metric("RMSE", "25.89")
c3.metric("MAPE", "3.52%")

st.divider()


# =====================================================
# 14. BUSINESS RECOMMENDATIONS
# =====================================================

st.header("Business Recommendations")

st.markdown("""
1. Review fixed night store operating costs.
2. Investigate Hyderabad and Gurugram night profitability.
3. Improve night-time average order value.
4. Investigate higher night refund rates.
5. Maintain strong night delivery performance.
6. Evaluate free-delivery profitability before scaling.
7. Refresh demand forecasts before operational decisions.
""")

st.divider()


# =====================================================
# 15. DOWNLOAD FILTERED DATA
# =====================================================

st.header("Download Filtered Orders")

csv_data = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "Download Filtered Orders CSV",
    data=csv_data,
    file_name="zippto_filtered_orders.csv",
    mime="text/csv"
)

st.divider()

st.success(
    "Zippto Night Owl Analytics loaded successfully!"
)

st.caption(
    "Built using Python, Pandas, NumPy and Streamlit."
)
