# AI-Powered Supply Chain Control Tower

An interactive supply chain analytics and delivery risk prediction platform built using Python, SQL, Machine Learning, and Streamlit.

## Project Overview

The AI-Powered Supply Chain Control Tower analyzes historical supply chain data to provide insights into sales performance, shipping operations, customer segments, and delivery risk.

It combines exploratory data analysis, SQL analytics, machine learning, and interactive visualizations to support data-driven supply chain decisions.

## Dashboard Preview

![Supply Chain Dashboard](screenshots/supply_chain_dashboard.png)
## Business Problem

Supply chain teams need better visibility into operational performance and potential delivery risks. This project explores historical supply chain data and builds a machine learning model to estimate delivery risk using order-planning information.

## Key Features

- Supply chain sales and profit analysis
- Market, product, and customer segment insights
- Shipping mode and order status analysis
- Interactive Streamlit dashboard
- Machine learning-based delivery risk prediction
- Feature importance analysis
- Interactive filters and visualizations

## Technology Stack

- **Programming:** Python
- **Data Analysis:** Pandas, NumPy
- **Database:** SQLite, SQL
- **Machine Learning:** Scikit-learn, Random Forest
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Dashboard:** Streamlit
- **Version Control:** Git, GitHub

## Machine Learning Model

A Random Forest classification model estimates delivery-risk probability based on order-planning information.

**Model evaluation results:**

| Metric | Score |
|---|---:|
| Accuracy | 69.60% |
| Precision | 84.07% |
| Recall | 54.99% |
| F1 Score | 66.49% |
| ROC AUC | 73.23% |

These results are from the current model evaluation. Predictions are estimates, not guarantees of actual delivery outcomes.

## Project Structure

```text
AI-Supply-Chain-Control-Tower/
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
│   └── analysis charts
│
├── sql/
├── src/
│   └── 06_delivery_risk_prediction.py
│
├── README.md
└── requirements.txt
```

## How to Run the Project

1. Clone the repository:

```bash
git clone https://github.com/Katragaddalikitha85/AI-Supply-Chain-Control-Tower.git
```

2. Navigate to the project directory:

```bash
cd AI-Supply-Chain-Control-Tower
```

3. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run the Streamlit dashboard:

```bash
streamlit run app/streamlit_app.py
```

**Note:** The raw and processed datasets and trained model are excluded from GitHub. You will need to provide the required data and model files locally before running the complete application.

## Dataset

DataCo Global Supply Chain Dataset.

## Future Enhancements

- Real-time supply chain data integration
- Advanced delivery forecasting
- Inventory optimization
- AI-generated operational recommendations
- Cloud deployment and monitoring

## Author

Katragadda Likhitha

[GitHub Profile](https://github.com/Katragaddalikitha85)
