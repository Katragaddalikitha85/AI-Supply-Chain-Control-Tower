# AI-Powered Supply Chain Control Tower

## Project Overview

The AI-Powered Supply Chain Control Tower is an interactive analytics and machine learning project designed to monitor supply chain performance, analyze business operations, and predict potential delivery risks.

The project combines data analytics, SQL, interactive visualization, and machine learning to support data-driven supply chain decisions.

## Business Problem

Supply chain teams need visibility into sales performance, profitability, shipping operations, and delivery risks. This project uses historical supply chain data to explore these areas and estimate the likelihood of delivery risk based on order-planning information.

## Technologies Used

- Python
- Pandas and NumPy
- SQL and SQLite
- Scikit-learn
- Random Forest Classifier
- Streamlit
- Plotly
- Matplotlib and Seaborn

## Dataset

**DataCo Global Supply Chain Dataset**

The dataset contains approximately 180,519 records and includes information about customers, products, markets, orders, sales, shipping methods, and delivery performance.

## Project Features

### 1. Data Cleaning and Preparation
- Inspected dataset structure and data quality.
- Handled missing values.
- Removed unnecessary columns.
- Prepared data for analysis and modeling.

### 2. Exploratory Data Analysis
- Monthly sales trends.
- Sales and profitability by market.
- Customer segment analysis.
- Product performance.
- Order status distribution.
- Shipping mode analysis.

### 3. SQL Analysis
- Sales and profit by market.
- Sales by product category.
- Order status distribution.
- Shipping mode performance.
- Customer segment analysis.
- Top-performing products.

### 4. Interactive Supply Chain Dashboard
- Market and shipping mode filters.
- Supply chain performance KPIs.
- Monthly sales trend.
- Shipping performance comparisons.
- Delivery risk analysis.

### 5. AI-Powered Delivery Risk Prediction
- Trained a Random Forest classification model.
- Evaluated model performance.
- Analyzed important prediction features.
- Built an interactive prediction interface using Streamlit.

## Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 69.60% |
| Precision | 84.07% |
| Recall | 54.99% |
| F1 Score | 66.49% |
| ROC-AUC | 73.23% |

These are the current model evaluation results. Performance should be interpreted in the context of the dataset and the selected prediction features.

## Project Structure

```text
AI_Supply_Chain_Control_Tower/
│
├── app/
│   └── streamlit_app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│   └── delivery_risk_model.pkl
│
├── reports/
│   ├── delivery_risk_predictions.csv
│   ├── feature_importance.csv
│   └── visualizations
│
├── sql/
│   └── supply_chain.db
│
├── src/
│   └── 06_delivery_risk_prediction.py
│
└── README.md
```

## How to Run the Project

1. Clone or download the repository.
2. Create and activate a Python virtual environment.
3. Install the required dependencies.
4. Run the Streamlit application.

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## Project Objective

The objective is to demonstrate how data analytics and machine learning can be applied to supply chain operations to improve visibility, understand delivery risks, and support operational decision-making.

---

**Developed as a Supply Chain Analytics and AI portfolio project.**