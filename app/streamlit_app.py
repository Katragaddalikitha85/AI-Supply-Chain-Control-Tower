

import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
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
    f"${total_sales:,.2f}"
)

col2.metric(
    "Unique Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Profit*",
    f"${total_profit:,.2f}"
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
