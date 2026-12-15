

import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
import ollama
from pathlib import Path


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Supply Chain Control Tower",
    page_icon="📦",
    layout="wide"
)

# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/cleaned_supply_chain.csv")

df = load_data()

# --------------------------------------------------
# 3. DASHBOARD TITLE
# --------------------------------------------------

st.title("📦 AI-Powered Supply Chain Control Tower")

st.markdown(
    "### Supply Chain Performance Monitoring Dashboard"
)

st.caption(
    "Monitor sales, profitability, shipping performance "
    "and delivery risk."
)

# --------------------------------------------------
# 4. INTERACTIVE FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

selected_markets = st.sidebar.multiselect(
    "Select Market",
    options=sorted(df["Market"].dropna().unique()),
    default=sorted(df["Market"].dropna().unique())
)

selected_shipping = st.sidebar.multiselect(
    "Select Shipping Mode",
    options=sorted(df["Shipping Mode"].dropna().unique()),
    default=sorted(df["Shipping Mode"].dropna().unique())
)

# Apply filters BEFORE calculating KPIs

filtered_df = df[
    (df["Market"].isin(selected_markets)) &
    (df["Shipping Mode"].isin(selected_shipping))
]

st.sidebar.write(
    "Filtered Records:",
    f"{len(filtered_df):,}"
)

# --------------------------------------------------
# 5. DATA VALIDATION
# --------------------------------------------------

if filtered_df.empty:
    st.warning(
        "No records found. Please select at least "
        "one market and one shipping mode."
    )
    st.stop()


# --------------------------------------------------
# DELIVERY STATUS CLASSIFICATION
# --------------------------------------------------

def add_delivery_performance_category(data):
    """
    Classify actual delivery outcomes using the dataset's Delivery Status.
    Early and on-time deliveries count as on-time; canceled and unknown
    statuses are excluded from the delivered-shipment denominator.
    """
    result = data.copy()

    if "Delivery Status" not in result.columns:
        result["Delivery_Performance"] = "Unknown"
        return result

    status = (
        result["Delivery Status"]
        .astype("string")
        .str.strip()
        .str.casefold()
    )

    result["Delivery_Performance"] = "Unknown"
    result.loc[
        status.str.contains("late", na=False),
        "Delivery_Performance"
    ] = "Late"

    result.loc[
        status.str.contains("advance|on.?time", regex=True, na=False),
        "Delivery_Performance"
    ] = "On time"

    result.loc[
        status.str.contains("cancel", na=False),
        "Delivery_Performance"
    ] = "Canceled"

    return result


# --------------------------------------------------
# 6. KPI CALCULATIONS
# --------------------------------------------------

total_records = len(filtered_df)

total_sales = filtered_df["Sales"].sum()

total_orders = filtered_df["Order Id"].nunique()

total_products = filtered_df["Product Name"].nunique()

total_profit = filtered_df["Order Profit Per Order"].sum()

delivery_risk = (
    filtered_df["Late_delivery_risk"].mean() * 100
)

avg_shipping = (
    filtered_df["Days for shipping (real)"].mean()
)

scheduled_shipping = (
    filtered_df["Days for shipment (scheduled)"].mean()
)

# --------------------------------------------------
# 7. DISPLAY KPI CARDS
# --------------------------------------------------

st.subheader("Supply Chain Key Performance Indicators")

st.caption(f"Showing {total_records:,} filtered records")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Sales",
    f"${total_sales / 1_000_000:.2f}M"
)

col2.metric(
    "Unique Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Profit*",
    f"${total_profit / 1_000_000:.2f}M"
)

col4.metric(
    "Delivery Risk",
    f"{delivery_risk:.2f}%"
)

col5, col6, col7 = st.columns(3)

col5.metric(
    "Unique Products",
    f"{total_products:,}"
)

col6.metric(
    "Actual Shipping Days",
    f"{avg_shipping:.2f}"
)

col7.metric(
    "Scheduled Shipping Days",
    f"{scheduled_shipping:.2f}"
)

# Actual delivery outcome KPIs, based on Delivery Status.
filtered_delivery_df = add_delivery_performance_category(filtered_df)
delivered_status_df = filtered_delivery_df[
    filtered_delivery_df["Delivery_Performance"].isin(["On time", "Late"])
]

if not delivered_status_df.empty:
    on_time_rate = (
        delivered_status_df["Delivery_Performance"].eq("On time").mean() * 100
    )
    late_delivery_rate = (
        delivered_status_df["Delivery_Performance"].eq("Late").mean() * 100
    )
    on_time_col, late_col = st.columns(2)
    on_time_col.metric("On-Time Delivery Rate", f"{on_time_rate:.2f}%")
    late_col.metric("Late Delivery Rate", f"{late_delivery_rate:.2f}%")
    st.caption(
        "On-time delivery includes early and on-time statuses. "
        "Canceled and unrecognized statuses are excluded. Rates are calculated "
        "across dataset rows (order-item records), not distinct orders."
    )
else:
    st.info(
        "On-time and late delivery KPIs are unavailable. "
        "Check that the dataset contains a recognized 'Delivery Status' column."
    )

st.caption(
    "*Profit is currently a raw row-level sum and requires "
    "validation against the dataset's order-item grain."
)

st.divider()

# --------------------------------------------------
# 8. SALES BY MARKET
# --------------------------------------------------

st.subheader("Sales by Market")

sales_market = (
    filtered_df.groupby("Market", as_index=False)["Sales"]
    .sum()
    .sort_values("Sales", ascending=False)
)

fig_market = px.bar(
    sales_market,
    x="Market",
    y="Sales",
    title="Total Sales by Market",
    color="Sales",
    text_auto=".2s"
)

st.plotly_chart(
    fig_market,
    width="stretch"
)

# --------------------------------------------------
# 9. PROFIT BY CUSTOMER SEGMENT
# --------------------------------------------------

st.subheader("Profit by Customer Segment")

profit_segment = (
    filtered_df.groupby(
        "Customer Segment",
        as_index=False
    )["Order Profit Per Order"]
    .sum()
    .sort_values("Order Profit Per Order", ascending=False)
)

fig_profit = px.bar(
    profit_segment,
    x="Customer Segment",
    y="Order Profit Per Order",
    title="Profit by Customer Segment",
    color="Customer Segment"
)

st.plotly_chart(
    fig_profit,
    width="stretch"
)

# --------------------------------------------------
# 10. SHIPPING MODE ANALYSIS
# --------------------------------------------------

st.subheader("Shipping Mode Analysis")

shipping_data = (
    filtered_df["Shipping Mode"]
    .value_counts()
    .reset_index()
)

shipping_data.columns = [
    "Shipping Mode",
    "Total Records"
]

fig_shipping = px.pie(
    shipping_data,
    names="Shipping Mode",
    values="Total Records",
    title="Records by Shipping Mode",
    hole=0.4
)

st.plotly_chart(
    fig_shipping,
    width="stretch"
)

# --------------------------------------------------
# 11. DELIVERY RISK ANALYSIS
# --------------------------------------------------

st.subheader("Delivery Risk Analysis")

risk_data = (
    filtered_df["Late_delivery_risk"]
    .value_counts()
    .reindex([0, 1], fill_value=0)
    .reset_index()
)

risk_data.columns = [
    "Delivery Risk Flag",
    "Total Records"
]

risk_data["Delivery Risk Flag"] = (
    risk_data["Delivery Risk Flag"]
    .map({
        0: "No Risk Flag",
        1: "Risk Flagged"
    })
)

fig_risk = px.bar(
    risk_data,
    x="Delivery Risk Flag",
    y="Total Records",
    color="Delivery Risk Flag",
    title="Delivery Risk Flag Distribution"
)

st.plotly_chart(
    fig_risk,
    width="stretch"
)

# --------------------------------------------------
# 12. ORDER STATUS ANALYSIS
# --------------------------------------------------

st.subheader("Order Status Analysis")

status_data = (
    filtered_df["Order Status"]
    .value_counts()
    .reset_index()
)

status_data.columns = [
    "Order Status",
    "Total Records"
]

fig_status = px.bar(
    status_data,
    x="Order Status",
    y="Total Records",
    title="Order Status Distribution",
    color="Order Status"
)

st.plotly_chart(
    fig_status,
    width="stretch"
)

# --------------------------------------------------
# 13. CUSTOMER SEGMENT ANALYSIS
# --------------------------------------------------

st.subheader("Customer Segment Analysis")

customer_data = (
    filtered_df.groupby(
        "Customer Segment",
        as_index=False
    )
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Orders=("Order Id", "nunique")
    )
)

fig_customer = px.bar(
    customer_data,
    x="Customer Segment",
    y="Total_Sales",
    color="Customer Segment",
    title="Sales by Customer Segment"
)

st.plotly_chart(
    fig_customer,
    width="stretch"
)


# --------------------------------------------------
# DELIVERY PERFORMANCE BY SHIPPING MODE
# --------------------------------------------------

st.subheader("Delivery Performance by Shipping Mode")

delivery_data = (
    filtered_df.groupby("Shipping Mode", as_index=False)
    .agg(
        Actual_Days=("Days for shipping (real)", "mean"),
        Scheduled_Days=("Days for shipment (scheduled)", "mean")
    )
)

delivery_data = delivery_data.melt(
    id_vars="Shipping Mode",
    value_vars=["Actual_Days", "Scheduled_Days"],
    var_name="Shipping Type",
    value_name="Average Days"
)

fig_delivery = px.bar(
    delivery_data,
    x="Shipping Mode",
    y="Average Days",
    color="Shipping Type",
    barmode="group",
    title="Actual vs Scheduled Shipping Days"
)

st.plotly_chart(
    fig_delivery,
    width="stretch"
)

# --------------------------------------------------
# DELIVERY RISK BY SHIPPING MODE
# --------------------------------------------------

st.subheader("Delivery Risk by Shipping Mode")

risk_shipping = (
    filtered_df.groupby("Shipping Mode", as_index=False)
    .agg(
        Total_Records=("Late_delivery_risk", "count"),
        Risk_Flagged=("Late_delivery_risk", "sum")
    )
)

risk_shipping["Risk_Percentage"] = (
    risk_shipping["Risk_Flagged"] /
    risk_shipping["Total_Records"] * 100
)

fig_risk_shipping = px.bar(
    risk_shipping,
    x="Shipping Mode",
    y="Risk_Percentage",
    color="Shipping Mode",
    title="Delivery Risk Flag Percentage by Shipping Mode",
    text_auto=".2f"
)

fig_risk_shipping.update_layout(
    yaxis_title="Risk Flagged Records (%)",
    xaxis_title="Shipping Mode"
)

st.plotly_chart(
    fig_risk_shipping,
    width="stretch"
)

# --------------------------------------------------
# LATE DELIVERY ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("Late Delivery Analysis")
st.caption(
    "These charts use actual Delivery Status outcomes and are different from "
    "the Late_delivery_risk flag. Rates are calculated across dataset rows "
    "(order-item records), not distinct orders. Hover over a bar to see "
    "delivered and late record counts."
)

analysis_delivery_df = add_delivery_performance_category(filtered_df)
actual_delivery_df = analysis_delivery_df[
    analysis_delivery_df["Delivery_Performance"].isin(["On time", "Late"])
]

if actual_delivery_df.empty:
    st.info(
        "No recognized actual delivery outcomes were found. "
        "Confirm the values in the dataset's Delivery Status column."
    )
else:
    late_market = (
        actual_delivery_df.groupby("Market", as_index=False)
        .agg(
            Delivered_Records=("Delivery_Performance", "count"),
            Late_Records=(
                "Delivery_Performance",
                lambda values: values.eq("Late").sum()
            ),
        )
    )
    late_market["Late_Delivery_Rate"] = (
        late_market["Late_Records"] / late_market["Delivered_Records"] * 100
    )
    late_market = late_market.sort_values(
        "Late_Delivery_Rate", ascending=False
    )

    late_shipping = (
        actual_delivery_df.groupby("Shipping Mode", as_index=False)
        .agg(
            Delivered_Records=("Delivery_Performance", "count"),
            Late_Records=(
                "Delivery_Performance",
                lambda values: values.eq("Late").sum()
            ),
        )
    )
    late_shipping["Late_Delivery_Rate"] = (
        late_shipping["Late_Records"]
        / late_shipping["Delivered_Records"] * 100
    )
    late_shipping = late_shipping.sort_values(
        "Late_Delivery_Rate", ascending=False
    )

    late_col1, late_col2 = st.columns(2)

    with late_col1:
        fig_late_market = px.bar(
            late_market,
            x="Late_Delivery_Rate",
            y="Market",
            orientation="h",
            text=late_market["Late_Delivery_Rate"].map(
                lambda value: f"{value:.2f}%"
            ),
            color="Late_Delivery_Rate",
            hover_data={
                "Delivered_Records": ":,",
                "Late_Records": ":,",
                "Late_Delivery_Rate": ":.2f",
            },
            title="Actual Late Delivery Rate by Market",
            labels={
                "Late_Delivery_Rate": "Late delivery rate (%)",
                "Market": "Market",
                "Delivered_Records": "Delivered records",
                "Late_Records": "Late records",
            },
        )
        fig_late_market.update_layout(
            xaxis_title="Late delivery rate (%)",
            yaxis_title="",
            xaxis_ticksuffix="%",
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_late_market, width="stretch")
        st.dataframe(
            late_market.rename(
                columns={
                    "Delivered_Records": "Delivered Records",
                    "Late_Records": "Late Records",
                    "Late_Delivery_Rate": "Late Delivery Rate (%)",
                }
            ).round(2),
            use_container_width=True,
            hide_index=True,
        )

    with late_col2:
        fig_late_shipping = px.bar(
            late_shipping,
            x="Late_Delivery_Rate",
            y="Shipping Mode",
            orientation="h",
            text=late_shipping["Late_Delivery_Rate"].map(
                lambda value: f"{value:.2f}%"
            ),
            color="Late_Delivery_Rate",
            hover_data={
                "Delivered_Records": ":,",
                "Late_Records": ":,",
                "Late_Delivery_Rate": ":.2f",
            },
            title="Actual Late Delivery Rate by Shipping Mode",
            labels={
                "Late_Delivery_Rate": "Late delivery rate (%)",
                "Shipping Mode": "Shipping mode",
                "Delivered_Records": "Delivered records",
                "Late_Records": "Late records",
            },
        )
        fig_late_shipping.update_layout(
            xaxis_title="Late delivery rate (%)",
            yaxis_title="",
            xaxis_ticksuffix="%",
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_late_shipping, width="stretch")
        st.dataframe(
            late_shipping.rename(
                columns={
                    "Delivered_Records": "Delivered Records",
                    "Late_Records": "Late Records",
                    "Late_Delivery_Rate": "Late Delivery Rate (%)",
                }
            ).round(2),
            use_container_width=True,
            hide_index=True,
        )


# --------------------------------------------------
# MONTHLY DELIVERY PERFORMANCE TREND
# --------------------------------------------------

st.divider()
st.subheader("Monthly Delivery Performance Trend")
st.caption(
    "Monthly on-time and late delivery rates are calculated from actual "
    "Delivery Status values and grouped by order month. Canceled and "
    "unrecognized statuses are excluded from each month's denominator."
)

monthly_delivery_df = add_delivery_performance_category(filtered_df)

if "order date (DateOrders)" in monthly_delivery_df.columns:
    monthly_delivery_df["Order_Date_For_Trend"] = pd.to_datetime(
        monthly_delivery_df["order date (DateOrders)"],
        errors="coerce"
    )

    monthly_delivery_df = monthly_delivery_df[
        monthly_delivery_df["Delivery_Performance"].isin(["On time", "Late"])
        & monthly_delivery_df["Order_Date_For_Trend"].notna()
    ].copy()

    if monthly_delivery_df.empty:
        st.info(
            "There are no recognized delivery outcomes with valid order dates "
            "to display in the monthly trend."
        )
    else:
        monthly_delivery_df["Order_Month"] = (
            monthly_delivery_df["Order_Date_For_Trend"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_delivery_summary = (
            monthly_delivery_df.groupby("Order_Month")
            .agg(
                Delivered_Records=("Delivery_Performance", "count"),
                On_Time_Records=(
                    "Delivery_Performance",
                    lambda values: values.eq("On time").sum()
                ),
                Late_Records=(
                    "Delivery_Performance",
                    lambda values: values.eq("Late").sum()
                ),
            )
            .reset_index()
            .sort_values("Order_Month")
        )

        monthly_delivery_summary["On_Time_Rate"] = (
            monthly_delivery_summary["On_Time_Records"]
            / monthly_delivery_summary["Delivered_Records"] * 100
        )
        monthly_delivery_summary["Late_Rate"] = (
            monthly_delivery_summary["Late_Records"]
            / monthly_delivery_summary["Delivered_Records"] * 100
        )

        monthly_delivery_long = monthly_delivery_summary.melt(
            id_vars=["Order_Month", "Delivered_Records"],
            value_vars=["On_Time_Rate", "Late_Rate"],
            var_name="Delivery Outcome",
            value_name="Rate (%)"
        )
        monthly_delivery_long["Delivery Outcome"] = (
            monthly_delivery_long["Delivery Outcome"].map(
                {
                    "On_Time_Rate": "On time",
                    "Late_Rate": "Late",
                }
            )
        )

        fig_monthly_delivery = px.line(
            monthly_delivery_long,
            x="Order_Month",
            y="Rate (%)",
            color="Delivery Outcome",
            markers=True,
            title="Monthly On-Time vs Late Delivery Rate",
            hover_data=["Delivered_Records"],
            labels={
                "Order_Month": "Order month",
                "Rate (%)": "Delivery rate (%)",
                "Delivered_Records": "Delivered records",
            },
        )
        fig_monthly_delivery.update_yaxes(
            range=[0, 100],
            ticksuffix="%"
        )
        fig_monthly_delivery.update_layout(
            xaxis_title="Order month",
            yaxis_title="Delivery rate (%)",
            legend_title="Delivery outcome",
        )
        st.plotly_chart(fig_monthly_delivery, width="stretch")

        st.dataframe(
            monthly_delivery_summary.rename(
                columns={
                    "Order_Month": "Order Month",
                    "Delivered_Records": "Delivered Records",
                    "On_Time_Records": "On-Time Records",
                    "Late_Records": "Late Records",
                    "On_Time_Rate": "On-Time Rate (%)",
                    "Late_Rate": "Late Rate (%)",
                }
            ).round(2),
            use_container_width=True,
            hide_index=True,
        )
else:
    st.warning(
        "The order date column 'order date (DateOrders)' was not found, "
        "so the monthly delivery trend cannot be calculated."
    )


# --------------------------------------------------
# 14. MONTHLY SALES TREND
# --------------------------------------------------

st.subheader("Monthly Sales Trend")

trend_df = filtered_df.copy()

trend_df["Order Date"] = pd.to_datetime(
    trend_df["order date (DateOrders)"],
    errors="coerce"
)

monthly_sales = (
    trend_df.dropna(subset=["Order Date"])
    .assign(
        Month=lambda x: x["Order Date"].dt.to_period("M").astype(str)
    )
    .groupby("Month", as_index=False)["Sales"]
    .sum()
    .sort_values("Month")
)

fig_trend = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Sales Performance"
)

st.plotly_chart(
    fig_trend,
    width="stretch"
)

# --------------------------------------------------
# 15. AI-POWERED DELIVERY RISK PREDICTION
# --------------------------------------------------

st.divider()
st.subheader("AI-Powered Delivery Risk Prediction")
st.caption(
    "Estimate delivery-risk probability using the trained Random Forest model. "
    "The prediction uses order-planning information, not actual delivery outcomes."
)

# Feature Importance Chart
st.subheader("Top 10 Factors Influencing Delivery Risk")

feature_file = Path("reports/feature_importance.csv")

if feature_file.exists():
    importance_df = pd.read_csv(feature_file)

    top_features = importance_df.head(10).sort_values(
        by="Importance",
        ascending=True
    )

    fig_importance = px.bar(
        top_features,
        x="Importance",
        y="Feature",
        orientation="h",
        title="Top 10 Important Features",
        labels={
            "Importance": "Importance Score",
            "Feature": "Feature"
        }
    )

    st.plotly_chart(fig_importance, width="stretch")
else:
    st.warning("Feature importance file not found.")

MODEL_PATH = Path("models/delivery_risk_model.pkl")

@st.cache_resource
def load_delivery_risk_model(model_path):
    return joblib.load(model_path)

if not MODEL_PATH.exists():
    st.warning(
        "The trained model was not found at "
        "`models/delivery_risk_model.pkl`. Run "
        "`python src/06_delivery_risk_prediction.py` from the project root "
        "to train and save it."
    )
else:
    try:
        risk_model = load_delivery_risk_model(str(MODEL_PATH))

        with st.form("delivery_risk_prediction_form"):
            st.markdown("#### Enter order-planning details")

            pred_col1, pred_col2 = st.columns(2)

            with pred_col1:
                input_customer_segment = st.selectbox(
                    "Customer Segment",
                    options=sorted(df["Customer Segment"].dropna().unique())
                )
                input_market = st.selectbox(
                    "Market",
                    options=sorted(df["Market"].dropna().unique())
                )
                input_order_region = st.selectbox(
                    "Order Region",
                    options=sorted(df["Order Region"].dropna().unique())
                )
                input_shipping_mode = st.selectbox(
                    "Shipping Mode",
                    options=sorted(df["Shipping Mode"].dropna().unique())
                )

            with pred_col2:
                input_quantity = st.number_input(
                    "Order Item Quantity",
                    min_value=1,
                    max_value=100,
                    value=1,
                    step=1
                )
                input_product_price = st.number_input(
                    "Order Item Product Price",
                    min_value=0.0,
                    value=float(df["Order Item Product Price"].median()),
                    step=1.0
                )
                input_scheduled_days = st.number_input(
                    "Days for shipment (scheduled)",
                    min_value=0,
                    max_value=30,
                    value=int(df["Days for shipment (scheduled)"].median()),
                    step=1
                )

            submitted = st.form_submit_button(
                "Predict Delivery Risk",
                type="primary"
            )

        if submitted:
            prediction_input = pd.DataFrame([{
                "Customer Segment": input_customer_segment,
                "Market": input_market,
                "Order Region": input_order_region,
                "Shipping Mode": input_shipping_mode,
                "Order Item Quantity": input_quantity,
                "Order Item Product Price": input_product_price,
                "Days for shipment (scheduled)": input_scheduled_days
            }])

            predicted_class = int(risk_model.predict(prediction_input)[0])
            risk_probability = float(
                risk_model.predict_proba(prediction_input)[0][1]
            )

            result_col1, result_col2 = st.columns(2)
            result_col1.metric(
                "Estimated Delivery-Risk Probability",
                f"{risk_probability:.1%}"
            )

            if predicted_class == 1:
                result_col2.error("Model prediction: Higher delivery risk")
            else:
                result_col2.success("Model prediction: Lower delivery risk")

            st.progress(
                min(max(risk_probability, 0.0), 1.0),
                text=f"Estimated risk probability: {risk_probability:.1%}"
            )

            st.caption(
                "This is a machine-learning estimate, not a guarantee. "
                "Validate predictions against operational data before making "
                "shipping or customer-service decisions."
            )

    except Exception as error:
        st.error(f"Could not load or run the delivery-risk model: {error}")
        st.info(
            "If the model was trained with a different scikit-learn version, "
            "retrain it using the current project environment."
        )


# --------------------------------------------------
# 16. DASHBOARD FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Supply Chain Control Tower | "
    "Developed using Python, Pandas, Streamlit and Plotly"
)

st.caption(
    "Dataset: DataCo Global Supply Chain Dataset"
)

# --------------------------------------------------
# AI-POWERED SUPPLY CHAIN INSIGHTS
# --------------------------------------------------

st.divider()

st.header("🤖 AI-Powered Supply Chain Insights")

st.write(
    "Explore data-driven insights and recommendations "
    "based on your selected dashboard filters."
)

question = st.selectbox(
    "What would you like to analyze?",
    [
        "Give me an overall supply chain performance summary",
        "Why is delivery risk high?",
        "Which shipping mode has the highest delivery risk?",
        "Which market has the highest delivery risk?",
        "Are actual shipping times exceeding scheduled times?"
    ]
)

if st.button("Generate Supply Chain Insights"):

    st.subheader("📊 Analysis Results")

    # Overall performance summary
    if question == "Give me an overall supply chain performance summary":

        risk_rate = filtered_df["Late_delivery_risk"].mean() * 100
        actual_days = filtered_df["Days for shipping (real)"].mean()
        scheduled_days = filtered_df["Days for shipment (scheduled)"].mean()
        sales = filtered_df["Sales"].sum()
        orders = filtered_df["Order Id"].nunique()

        st.write(
            f"Your selected data contains **{len(filtered_df):,} records** "
            f"and **{orders:,} unique orders**."
        )

        st.write(f"Total sales: **${sales:,.2f}**")
        st.write(f"Delivery risk flag rate: **{risk_rate:.2f}%**")
        st.write(f"Average actual shipping time: **{actual_days:.2f} days**")
        st.write(f"Average scheduled shipping time: **{scheduled_days:.2f} days**")

        if actual_days > scheduled_days:
            st.warning(
                "Actual shipping time is higher than scheduled shipping time. "
                "Review transportation planning and carrier performance."
            )
        else:
            st.success(
                "Average actual shipping time is within the scheduled "
                "shipping time in this filtered dataset."
            )

    # Overall delivery risk analysis
    elif question == "Why is delivery risk high?":

        risk_rate = filtered_df["Late_delivery_risk"].mean() * 100

        actual_days = filtered_df["Days for shipping (real)"].mean()
        scheduled_days = filtered_df["Days for shipment (scheduled)"].mean()

        st.metric("Delivery Risk Flag Rate", f"{risk_rate:.2f}%")

        st.write(
            f"Average actual shipping time is **{actual_days:.2f} days**, "
            f"compared with **{scheduled_days:.2f} scheduled days**."
        )

        if risk_rate >= 50:
            st.warning(
                "More than half of the filtered records carry a delivery "
                "risk flag. This indicates a substantial risk level "
                "in the selected data."
            )
        else:
            st.info(
                "Less than half of the filtered records carry a delivery "
                "risk flag."
            )

        if actual_days > scheduled_days:
            st.write(
                "**Potential area to investigate:** Actual shipping time "
                "exceeds scheduled shipping time. Review carrier delays, "
                "transportation planning, and fulfillment processes."
            )
        else:
            st.write(
                "**Potential area to investigate:** Examine the records "
                "flagged as delivery risk even though average shipping "
                "time is within the scheduled time."
            )

    # Shipping mode analysis
    elif question == "Which shipping mode has the highest delivery risk?":

        shipping_insights = (
            filtered_df.groupby("Shipping Mode")
            .agg(
                Total_Records=("Late_delivery_risk", "count"),
                Risk_Rate=("Late_delivery_risk", "mean")
            )
            .reset_index()
        )

        shipping_insights["Risk_Rate"] *= 100

        shipping_insights = shipping_insights.sort_values(
            "Risk_Rate",
            ascending=False
        )

        st.dataframe(
            shipping_insights,
            use_container_width=True
        )

        highest = shipping_insights.iloc[0]

        st.warning(
            f"**{highest['Shipping Mode']}** has the highest delivery "
            f"risk flag rate at **{highest['Risk_Rate']:.2f}%** "
            f"among the selected shipping modes."
        )

        st.write(
            "Recommendation: Review carrier performance, shipping "
            "capacity, and transportation planning for this shipping mode."
        )

    # Market analysis
    elif question == "Which market has the highest delivery risk?":

        market_insights = (
            filtered_df.groupby("Market")
            .agg(
                Total_Records=("Late_delivery_risk", "count"),
                Risk_Rate=("Late_delivery_risk", "mean")
            )
            .reset_index()
        )

        market_insights["Risk_Rate"] *= 100

        market_insights = market_insights.sort_values(
            "Risk_Rate",
            ascending=False
        )

        st.dataframe(
            market_insights,
            use_container_width=True
        )

        highest = market_insights.iloc[0]

        st.warning(
            f"**{highest['Market']}** has the highest delivery risk "
            f"flag rate at **{highest['Risk_Rate']:.2f}%** "
            f"among the selected markets."
        )

        st.write(
            "Recommendation: Investigate regional transportation "
            "constraints, carrier reliability, and fulfillment processes."
        )

    # Actual vs scheduled shipping analysis
    elif question == "Are actual shipping times exceeding scheduled times?":

        shipping_comparison = (
            filtered_df.groupby("Shipping Mode")
            .agg(
                Actual_Days=("Days for shipping (real)", "mean"),
                Scheduled_Days=("Days for shipment (scheduled)", "mean")
            )
            .reset_index()
        )

        shipping_comparison["Difference_Days"] = (
            shipping_comparison["Actual_Days"]
            - shipping_comparison["Scheduled_Days"]
        )

        st.dataframe(
            shipping_comparison,
            use_container_width=True
        )

        delayed_modes = shipping_comparison[
            shipping_comparison["Difference_Days"] > 0
        ]

        if not delayed_modes.empty:
            st.warning(
                "Some shipping modes have average actual shipping times "
                "above their scheduled times. Review the modes shown "
                "in the table."
            )
        else:
            st.success(
                "No selected shipping mode has an average actual shipping "
                "time above its scheduled shipping time."
            )

    st.caption(
        "Insights are calculated from the selected dataset and filters. "
        "Delivery risk refers to the dataset's Late_delivery_risk flag; "
        "it is not a guarantee of future delivery outcomes."
    )


# --------------------------------------------------
# LOCAL AI SUPPLY CHAIN CHAT ASSISTANT
# PYTHON-POWERED BENCHMARKING + OLLAMA
# --------------------------------------------------

st.divider()
st.header("💬 AI Supply Chain Assistant")
st.write(
    "Ask questions about supply chain performance, market comparisons, "
    "shipping risks, and practical business recommendations."
)

# --------------------------------------------------
# 1. HELPER FUNCTION: CALCULATE PERFORMANCE METRICS
# --------------------------------------------------

def calculate_performance_summary(data, group_column):
    """Calculate delivery-risk and shipping-time metrics by group."""
    summary = (
        data.groupby(group_column, dropna=False)
        .agg(
            Records=("Late_delivery_risk", "count"),
            Risk_Rate=("Late_delivery_risk", "mean"),
            Actual_Days=("Days for shipping (real)", "mean"),
            Scheduled_Days=("Days for shipment (scheduled)", "mean"),
            Sales=("Sales", "sum"),
        )
        .reset_index()
    )

    summary["Risk_Rate"] = summary["Risk_Rate"] * 100
    summary["Shipping_Gap"] = (
        summary["Actual_Days"] - summary["Scheduled_Days"]
    )
    return summary


# --------------------------------------------------
# 2. SELECTED DASHBOARD PERFORMANCE
# --------------------------------------------------

selected_risk_rate = filtered_df["Late_delivery_risk"].mean() * 100
selected_actual_days = filtered_df["Days for shipping (real)"].mean()
selected_scheduled_days = filtered_df[
    "Days for shipment (scheduled)"
].mean()
selected_sales = filtered_df["Sales"].sum()
selected_orders = filtered_df["Order Id"].nunique()
selected_market_names = sorted(
    filtered_df["Market"].dropna().astype(str).unique().tolist()
)
selected_market_label = ", ".join(selected_market_names) or "None"

# --------------------------------------------------
# 3. ALL-MARKET BENCHMARKING
# Uses the complete dataset, independent of dashboard filters.
# --------------------------------------------------

market_benchmark = calculate_performance_summary(df, "Market")
market_benchmark = market_benchmark.sort_values(
    "Risk_Rate", ascending=False
).reset_index(drop=True)

highest_risk_market = market_benchmark.iloc[0]
lowest_risk_market = market_benchmark.iloc[-1]
all_market_average_risk = df["Late_delivery_risk"].mean() * 100
all_market_actual_days = df["Days for shipping (real)"].mean()
all_market_scheduled_days = df[
    "Days for shipment (scheduled)"
].mean()

# --------------------------------------------------
# 4. ALL-SHIPPING-MODE BENCHMARKING
# Uses the complete dataset, independent of dashboard filters.
# --------------------------------------------------

shipping_benchmark = calculate_performance_summary(df, "Shipping Mode")
shipping_benchmark = shipping_benchmark.sort_values(
    "Risk_Rate", ascending=False
).reset_index(drop=True)

highest_risk_shipping = shipping_benchmark.iloc[0]
lowest_risk_shipping = shipping_benchmark.iloc[-1]

# --------------------------------------------------
# 5. EUROPE VS ALL-MARKET PERFORMANCE
# Both figures use the complete dataset and all shipping modes.
# --------------------------------------------------

europe_data = df[df["Market"].astype(str).str.strip().str.casefold() == "europe"]

if not europe_data.empty:
    europe_risk_rate = europe_data["Late_delivery_risk"].mean() * 100
    europe_actual_days = europe_data["Days for shipping (real)"].mean()
    europe_scheduled_days = europe_data[
        "Days for shipment (scheduled)"
    ].mean()
    europe_sales = europe_data["Sales"].sum()
    europe_records = len(europe_data)
    europe_vs_average_pp = europe_risk_rate - all_market_average_risk
    europe_available = True
else:
    europe_risk_rate = None
    europe_actual_days = None
    europe_scheduled_days = None
    europe_sales = None
    europe_records = 0
    europe_vs_average_pp = None
    europe_available = False

# --------------------------------------------------
# 6. DISPLAY PYTHON-CALCULATED BENCHMARKS
# --------------------------------------------------

st.subheader("Python-Powered Benchmarking")
st.caption(
    "These values are calculated directly from the complete dataset. "
    "They are not generated by Ollama and do not change when dashboard filters change."
)

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric(
    "Highest-Risk Market",
    str(highest_risk_market["Market"]),
    f'{highest_risk_market["Risk_Rate"]:.2f}% risk',
)
metric_col2.metric(
    "Lowest-Risk Market",
    str(lowest_risk_market["Market"]),
    f'{lowest_risk_market["Risk_Rate"]:.2f}% risk',
)
metric_col3.metric(
    "Highest-Risk Shipping Mode",
    str(highest_risk_shipping["Shipping Mode"]),
    f'{highest_risk_shipping["Risk_Rate"]:.2f}% risk',
)
metric_col4.metric(
    "Lowest-Risk Shipping Mode",
    str(lowest_risk_shipping["Shipping Mode"]),
    f'{lowest_risk_shipping["Risk_Rate"]:.2f}% risk',
)

time_col1, time_col2 = st.columns(2)
time_col1.metric(
    "All-Market Actual Shipping",
    f"{all_market_actual_days:.2f} days",
)
time_col2.metric(
    "All-Market Scheduled Shipping",
    f"{all_market_scheduled_days:.2f} days",
)

with st.expander("View delivery risk by market"):
    market_display = market_benchmark.rename(
        columns={
            "Risk_Rate": "Delivery Risk (%)",
            "Actual_Days": "Actual Days",
            "Scheduled_Days": "Scheduled Days",
            "Shipping_Gap": "Actual - Scheduled (Days)",
        }
    )
    st.dataframe(
        market_display[
            [
                "Market",
                "Records",
                "Delivery Risk (%)",
                "Actual Days",
                "Scheduled Days",
                "Actual - Scheduled (Days)",
                "Sales",
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True,
    )

with st.expander("View delivery risk by shipping mode"):
    shipping_display = shipping_benchmark.rename(
        columns={
            "Risk_Rate": "Delivery Risk (%)",
            "Actual_Days": "Actual Days",
            "Scheduled_Days": "Scheduled Days",
            "Shipping_Gap": "Actual - Scheduled (Days)",
        }
    )
    st.dataframe(
        shipping_display[
            [
                "Shipping Mode",
                "Records",
                "Delivery Risk (%)",
                "Actual Days",
                "Scheduled Days",
                "Actual - Scheduled (Days)",
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Europe vs All-Market Performance")
if europe_available:
    europe_col1, europe_col2, europe_col3 = st.columns(3)
    europe_col1.metric(
        "Europe Delivery Risk",
        f"{europe_risk_rate:.2f}%",
        f"{europe_vs_average_pp:+.2f} percentage points vs all-market average",
    )
    europe_col2.metric(
        "Europe Actual Shipping",
        f"{europe_actual_days:.2f} days",
    )
    europe_col3.metric(
        "Europe Scheduled Shipping",
        f"{europe_scheduled_days:.2f} days",
    )

    europe_comparison = pd.DataFrame(
        [
            {
                "Scope": "Europe",
                "Records": europe_records,
                "Delivery Risk (%)": europe_risk_rate,
                "Actual Shipping Days": europe_actual_days,
                "Scheduled Shipping Days": europe_scheduled_days,
                "Sales": europe_sales,
            },
            {
                "Scope": "All Markets",
                "Records": len(df),
                "Delivery Risk (%)": all_market_average_risk,
                "Actual Shipping Days": all_market_actual_days,
                "Scheduled Shipping Days": all_market_scheduled_days,
                "Sales": df["Sales"].sum(),
            },
        ]
    )
    st.dataframe(
        europe_comparison.round(2),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info(
        "No rows with Market = 'Europe' were found, so the Europe comparison "
        "cannot be calculated."
    )

# --------------------------------------------------
# 7. BUILD A FACT-BASED CONTEXT FOR OLLAMA
# --------------------------------------------------

if europe_available:
    europe_context = (
        f"Europe records: {europe_records:,}\n"
        f"Europe delivery risk: {europe_risk_rate:.2f}%\n"
        f"All-market average delivery risk: {all_market_average_risk:.2f}%\n"
        f"Europe risk difference from all-market average: "
        f"{europe_vs_average_pp:+.2f} percentage points\n"
        f"Europe actual shipping days: {europe_actual_days:.2f}\n"
        f"Europe scheduled shipping days: {europe_scheduled_days:.2f}\n"
        f"Europe sales: ${europe_sales:,.2f}"
    )
else:
    europe_context = "Europe data is not available in this dataset."

supply_chain_context = f"""
You are a professional Supply Chain Analyst assistant.
Explain the supplied dataset in clear, simple business language.

IMPORTANT DATA RULES:
- The Python calculations below are the source of truth.
- Do not recalculate, alter, or guess any supplied percentages or rankings.
- A market and a shipping mode are different categories. Never mix them.
- The market benchmark includes all markets in the full dataset.
- The shipping-mode benchmark includes all shipping modes in the full dataset.
- Dashboard filters affect the selected-dashboard metrics only.
- Europe comparison uses all Europe records and all shipping modes.
- Delivery risk means the dataset's Late_delivery_risk flag rate. It is not
  proof that a future shipment will be late.
- Average shipping days are averages across dataset records, not guaranteed
  transit times for an individual order.
- Separate measured findings from possible explanations. Do not claim that
  distance, weather, customs, carrier capacity, or regulations caused a
  pattern unless the supplied data directly demonstrates it.
- Recommendations should be practical and clearly connected to the findings.

SELECTED DASHBOARD DATA (affected by current filters):
Selected markets: {selected_market_label}
Records: {len(filtered_df):,}
Unique orders: {selected_orders:,}
Sales: ${selected_sales:,.2f}
Delivery risk flag rate: {selected_risk_rate:.2f}%
Average actual shipping days: {selected_actual_days:.2f}
Average scheduled shipping days: {selected_scheduled_days:.2f}

ALL-MARKET BENCHMARK (full dataset):
Average delivery risk: {all_market_average_risk:.2f}%
Average actual shipping days: {all_market_actual_days:.2f}
Average scheduled shipping days: {all_market_scheduled_days:.2f}
Highest-risk market: {highest_risk_market['Market']} ({highest_risk_market['Risk_Rate']:.2f}%)
Lowest-risk market: {lowest_risk_market['Market']} ({lowest_risk_market['Risk_Rate']:.2f}%)

MARKET BENCHMARK TABLE:
{market_benchmark.to_string(index=False)}

ALL-SHIPPING-MODE BENCHMARK (full dataset):
Highest-risk shipping mode: {highest_risk_shipping['Shipping Mode']} ({highest_risk_shipping['Risk_Rate']:.2f}%)
Lowest-risk shipping mode: {lowest_risk_shipping['Shipping Mode']} ({lowest_risk_shipping['Risk_Rate']:.2f}%)

SHIPPING-MODE BENCHMARK TABLE:
{shipping_benchmark.to_string(index=False)}

EUROPE VS ALL MARKETS:
{europe_context}

When asked for the highest or lowest market or shipping mode, use the exact
Python-calculated rankings above. When asked why a risk rate is high, describe
what the data shows and label any possible causes as hypotheses to investigate.
Do not invent statistics or operational facts.
"""

# --------------------------------------------------
# 8. OLLAMA CHAT
# --------------------------------------------------

if "supply_chain_chat" not in st.session_state:
    st.session_state.supply_chain_chat = []

chat_controls_col1, chat_controls_col2 = st.columns([1, 5])
with chat_controls_col1:
    if st.button("Clear Conversation"):
        st.session_state.supply_chain_chat = []
        st.rerun()

for message in st.session_state.supply_chain_chat:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_question = st.chat_input(
    "Ask about market risk, shipping modes, Europe, or recommendations..."
)

if user_question:
    st.session_state.supply_chain_chat.append(
        {"role": "user", "content": user_question}
    )

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing the Python-calculated results..."):
            try:
                messages = [
                    {
                        "role": "system",
                        "content": supply_chain_context,
                    }
                ]
                messages.extend(st.session_state.supply_chain_chat[-8:])

                response = ollama.chat(
                    model="llama3.2:3b",
                    messages=messages,
                )
                ai_answer = response["message"]["content"]
                st.markdown(ai_answer)

                st.session_state.supply_chain_chat.append(
                    {"role": "assistant", "content": ai_answer}
                )

            except Exception as error:
                st.error(
                    "Unable to connect to Ollama. Make sure the Ollama "
                    "application is running and the llama3.2:3b model is installed."
                )
                st.caption(str(error))

st.caption(
    "Benchmark calculations are performed with Python. Ollama explains "
    "the results; validate operational decisions against current business data."
)

