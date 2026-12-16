# AI-Powered Supply Chain Control Tower

An interactive supply chain analytics dashboard built with **Python, SQL, machine learning, Streamlit, Plotly, and a locally hosted Ollama assistant**. The project analyzes historical supply chain records to monitor sales, profitability, shipping performance, and delivery outcomes.

> **Project status:** Analytics dashboard, delivery-risk model, Python-powered benchmarking, and local AI assistant implemented. Cloud deployment and a personal portfolio website are planned next.

## Dashboard Preview

![Supply Chain Dashboard](Screenshots/supply_chain_dashboard.png)

## Project Overview

The Control Tower brings together exploratory data analysis, SQL reporting, interactive visualizations, and machine-learning predictions in one application.

It is designed to help explore questions such as:

- Which markets and customer segments contribute the most sales?
- How do shipping modes compare?
- What proportion of delivery records are flagged as at risk?
- How do actual delivery outcomes vary by market and shipping mode?
- How has on-time and late delivery performance changed month by month?
- What does the trained model estimate for a new order's delivery risk?

The project uses the **DataCo Global Supply Chain Dataset**. The analysis is based on historical records and should not be interpreted as a live connection to a logistics operation.

## Live Demo

[Open the AI-Powered Supply Chain Control Tower](https://ai-supply-chain-control-tower.streamlit.app/)

## Key Features

### Interactive supply chain dashboard
- KPI cards for sales, unique orders, profit, delivery-risk flag rate, products, and shipping days.
- Interactive filters for market and shipping mode.
- Sales, profit, customer segment, shipping mode, and order-status analysis.
- Interactive Plotly charts.

### Delivery performance analytics
- On-time and late delivery rates based on actual `Delivery Status` outcomes.
- Actual late-delivery rate by market.
- Actual late-delivery rate by shipping mode.
- Monthly on-time versus late delivery trend.
- Record counts alongside delivery-rate summaries.

**Metric definition:** The actual on-time/late delivery measures are derived from recognized delivery-status values. Canceled and unrecognized statuses are excluded from those rate denominators. These rates are calculated across dataset rows (order-item records), not distinct orders. They are different from the dataset's `Late_delivery_risk` flag.

### Python-powered benchmarking
- Market-level delivery-risk comparisons.
- Shipping-mode delivery-risk comparisons.
- Highest- and lowest-risk groups calculated in Python.
- Europe-versus-overall-market performance comparison.
- Actual versus scheduled shipping-day comparisons.

### Machine-learning delivery-risk prediction
A Random Forest classification pipeline estimates the probability of the dataset's `Late_delivery_risk` label using order-planning and market information.

The current model uses:
- Customer Segment
- Market
- Order Region
- Shipping Mode
- Order Item Quantity
- Order Item Product Price
- Scheduled shipping days

The preprocessing pipeline handles categorical and numerical features before classification.

**Important:** The model estimates the probability of the historical dataset label. It is not a guarantee of a future delivery outcome and should not be used as the sole basis for operational decisions.

### Local AI supply chain assistant
- Conversational analysis using **Ollama** and the `llama3.2:3b` model.
- Uses dashboard data and calculated benchmark summaries as context.
- Can explain market and shipping-mode comparisons and suggest areas to investigate.
- Runs locally; it does not require an OpenAI API key.

AI-generated explanations should be checked against the dashboard's Python-calculated tables. Recommendations are exploratory and do not establish causation.

## Technology Stack

| Area | Tools |
|---|---|
| Programming | Python |
| Data analysis | Pandas, NumPy |
| Database and querying | SQLite, SQL |
| Machine learning | Scikit-learn, Random Forest |
| Visualization | Plotly, Matplotlib, Seaborn |
| Dashboard | Streamlit |
| Local language model | Ollama, Llama 3.2 3B |
| Version control | Git, GitHub |

## Machine-Learning Evaluation

The current Random Forest model evaluation results are:

| Metric | Score |
|---|---:|
| Accuracy | 69.60% |
| Precision | 84.07% |
| Recall | 54.99% |
| F1 Score | 66.49% |
| ROC AUC | 73.23% |

These are the recorded results from the current train/test evaluation. Performance may vary if the data, preprocessing, features, or model settings change.

## Repository Structure

```text
AI-Supply-Chain-Control-Tower/
│
├── app/
│   └── streamlit_app.py
│
├── src/
│   └── 06_delivery_risk_prediction.py
│
├── reports/
│   ├── exploratory analysis charts
│   ├── feature_importance.csv
│   └── delivery_risk_predictions.csv
│
├── Screenshots/
│   └── supply_chain_dashboard.png
│
├── 01_data_exploration.py
├── 02_data_preprocessing.py
├── 03_exploratory_data_analysis.py
├── 04_sql_database_setup.py
├── 05_sql_analysis.py
├── requirements.txt
├── README.md
└── .gitignore
```

The `data/`, `models/`, and SQLite database files are generated or supplied locally and are not committed to this repository. The scripts may create additional output files and folders as they run.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Katragaddalikitha85/AI-Supply-Chain-Control-Tower.git
cd AI-Supply-Chain-Control-Tower
```

### 2. Create and activate a virtual environment

On macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Add the dataset

Download or obtain the DataCo Global Supply Chain Dataset from its authorized source. Place the raw CSV in the location expected by `01_data_exploration.py` and `02_data_preprocessing.py`.

The raw and processed datasets are excluded from GitHub. Check the input path configured in the scripts and update it if your local dataset filename or folder differs.

### 5. Generate the data and analysis outputs

Run the project scripts from the repository root, following their numbered workflow and any input/output paths configured inside them:

```bash
python 01_data_exploration.py
python 02_data_preprocessing.py
python 03_exploratory_data_analysis.py
python 04_sql_database_setup.py
python 05_sql_analysis.py
python src/06_delivery_risk_prediction.py
```

These steps prepare the cleaned data, analysis outputs, SQL database, and trained model used by the application. The data, model, and database artifacts are not included in the GitHub repository, so they must be generated locally.

### 6. Install and start Ollama (for the local AI chat assistant)

Install Ollama from [https://ollama.com/download](https://ollama.com/download), then pull the model:

```bash
ollama pull llama3.2:3b
```

Make sure the Ollama application/service is running before using the local AI chat assistant. The dashboard's non-chat analytics and Python-powered benchmark calculations do not require an OpenAI API key.

### 7. Run the Streamlit dashboard

From the repository root:

```bash
python -m streamlit run app/streamlit_app.py
```

Streamlit will print a local URL in the terminal (typically `http://localhost:8501`). Open that address in your browser.

## Data and Interpretation Notes

- The dataset contains historical supply chain records; the dashboard is an analytical project, not a live control-tower integration.
- Many calculations operate on order-item rows. A row count is not the same as a count of unique orders.
- `Late_delivery_risk` is a dataset label used by the classification model and risk-flag analysis.
- Actual late/on-time delivery rates are calculated separately from recognized `Delivery Status` outcomes.
- The model's probability is an estimate for the target label, not a guaranteed delivery outcome.
- The local AI assistant may generate incorrect or unsupported explanations. Validate numerical claims against the Python-generated tables and treat operational recommendations as hypotheses to investigate.

## Data Source

**DataCo Global Supply Chain Dataset.** The dataset is not included in this repository. Users must obtain it from an authorized source and follow any applicable dataset license or usage terms.

## Future Enhancements

- Cloud deployment and application monitoring.
- Real-time supply chain data integration.
- Advanced delivery forecasting.
- Inventory optimization.
- More operational KPIs and alerting.
- Further model evaluation and validation.

## Author

**Katragadda Likhitha**

[GitHub Profile](https://github.com/Katragaddalikitha85)
