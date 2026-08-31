# 🏦 Bank Risk & Fraud Analytics Platform

> An enterprise-grade, end-to-end risk intelligence platform combining real-time credit risk underwriting, machine learning fraud detection, transaction monitoring, and portfolio analytics.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://bank-risk-analytics-platform-hoyoheda9kf2m4sz2zrtpc.streamlit.app/)
[![XGBoost](https://img.shields.io/badge/Model-XGBoost%20%7C%20IsoForest-orange.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

🔗 **Live Interactive Demo:** [bank-risk-analytics-platform.streamlit.app](https://bank-risk-analytics-platform-hoyoheda9kf2m4sz2zrtpc.streamlit.app/)

---

## 🧭 System Architecture & Data Flow

```mermaid
flowchart TD
    A["Synthetic Data Generator / Database"] -->|"PostgreSQL / Data Pipelines"| B[("Relational Store")]
    B --> C["ML Feature Engineering Engine"]
    C -->|"Trained Models & SHAP Artifacts"| D["FastAPI Backend Gateway"]
    D -->|"REST Endpoints / Real-Time Scoring"| E["Streamlit Risk Intelligence UI"]
    
    subgraph UI_Modules ["Streamlit Dashboard Modules"]
        direction TB
        E1["1. Customer Behavioral View"]
        E2["2. Transaction Analytics View"]
        E3["3. Loan Performance View"]
        E4["4. Credit Risk Underwriting"]
        E5["5. Fraud Security SOC"]
    end
    E --> UI_Modules
```

---

## ⚡ Quick Navigation

| What are you looking for? | Jump To |
| :--- | :--- |
| 🚀 **Get running in 3 steps** | [Quickstart Guide](#-quickstart-guide) |
| 🧮 **Core calculations explained simply** | [Underlying Calculations Explained Simply](#-underlying-calculations-explained-simply) |
| 📊 **Dashboard Views & Capabilities** | [Dashboard Modules](#1--dashboard-modules) |
| 🧠 **ML Models & Feature Pipelines** | [Machine Learning Engine](#2--machine-learning-engine) |
| 🔌 **Backend REST API Endpoints** | [API Gateway & Services](#3--api-gateway--services) |
| 🗄️ **Database Schema & Synthetic Data** | [Database & Data Pipeline](#4--database--data-pipeline) |

---

## 🚀 Quickstart Guide

### Prerequisites
- Python `3.10+`
- PostgreSQL (or pre-generated CSV test mode in `data/raw/`)

### 1. Setup Environment
```bash
# Clone the repository
git clone https://github.com/samyaraj26/Bank-Risk-Analytics-Platform.git
cd Bank-Risk-Analytics-Platform

# Create and activate virtual environment
python -m venv .bankenv
# Windows:
.bankenv\Scripts\activate
# Linux/macOS:
source .bankenv/bin/activate

# install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
```bash
cp .env.example .env
```

### 3. Launch Services
Run the backend gateway and dashboard in two terminal windows:

**Terminal 1 (FastAPI Backend Gateway):**
```bash
uvicorn api.main:app --reload --port 8000
```
*Interactive Swagger API Docs available at: [http://localhost:8000/docs](http://localhost:8000/docs)*

**Terminal 2 (Streamlit Dashboard UI):**
```bash
streamlit run app.py
```
*Access the risk platform at: [http://localhost:8501](http://localhost:8501)*

---

## 🧮 Underlying Calculations Explained Simply

Here is how the core risk metrics, anomaly algorithms, and financial indicators work in plain English:

### 1. 💳 Credit Risk & Underwriting Calculations

```
[Borrower Financials] ──► [Financial Ratios] ──► [XGBoost Classifier] ──► [SHAP Explanations]
 (Income, FICO, DPD)      (DTI, LTI, CRI)        Probability of Default      Adverse Action Reasons
```

* **Debt-to-Income Ratio ($\text{DTI}$)**:
  $$\text{DTI} = \frac{\text{Monthly Loan Payment} + \text{Existing Monthly Debt}}{\frac{\text{Annual Income}}{12}}$$
  * **Simple Meaning**: Answers *"What fraction of the borrower's paycheck is already eaten up by debt?"* A ratio above $0.43$ ($43\%$) is considered high risk.
* **Credit Risk Index ($\text{CRI}$)**:
  $$\text{CRI} = 1.0 - \left(\frac{\text{FICO Score} - 300}{550}\right)$$
  * **Simple Meaning**: Converts traditional 300–850 credit scores into a continuous risk index from $0.0$ (best credit, score 850) to $1.0$ (maximum risk, score 300).
* **XGBoost Probability of Default ($\text{PD}$)**:
  * **Simple Meaning**: An ensemble of 150 gradient-boosted decision trees that analyzes 15 financial attributes simultaneously to output an exact default probability ($0.0\%$ to $100.0\%$) calibrated against class imbalance.
* **SHAP Explainability (Adverse Action Compliance)**:
  * **Simple Meaning**: Breaks down exactly how much each individual factor (e.g. recent late payments, high loan amount, or low tenure) pushed the borrower towards approval or rejection—satisfying legal adverse action notice requirements.

---

### 2. 🛡️ Fraud & Transaction Anomaly Calculations

```
[Transaction Stream] ──► [Geospatial & Velocity Metrics] ──► [Isolation Forest] ──► [SOC Alert Queue]
 (Lat/Lon, Amount, Time)   (Impossible Travel, Z-Score)        Anomaly Score (0 to 1)    Triage & Review
```

* **Impossible Travel Speed (Haversine Formula)**:
  $$\text{Speed} = \frac{\text{Haversine Distance between } (\text{Location}_1, \text{Location}_2)}{\text{Time Elapsed}}$$
  * **Simple Meaning**: If a customer's card is swiped in London 15 minutes after a swipe in New York, the implied physical travel speed exceeds commercial jet speeds ($>800\text{ km/h}$), automatically triggering an impossible travel fraud flag.
* **Amount $Z$-Score**:
  $$Z = \frac{\text{Transaction Amount} - \mu_{30\text{d}}}{\sigma_{30\text{d}}}$$
  * **Simple Meaning**: Measures how many standard deviations an amount deviates from the customer's personal 30-day baseline. A $Z$-score $> 3.0$ indicates an unusual spending spike.
* **Isolation Forest Anomaly Scoring**:
  * **Simple Meaning**: Isolates abnormal transactions by randomly cutting data dimensions with an ensemble of trees. Fraudulent transactions have rare, abnormal properties and are isolated very quickly (short path length), producing an anomaly score near $1.0$.

---

### 3. 📊 Loan Portfolio & Capital Risk Calculations

* **Portfolio Default Rate**:
  $$\text{Default Rate} = \left(\frac{\text{Count of Defaulted / Delinquent Loans}}{\text{Total Active Loans}}\right) \times 100$$
  * **Simple Meaning**: The real-time percentage of the entire loan book currently failing to meet payment schedules against the bank's internal $5.0\%$ safety threshold.
* **Expected Loss ($\text{EL}$)**:
  $$\text{EL} = \text{Probability of Default (PD)} \times \text{Loss Given Default (LGD)} \times \text{Exposure at Default (EAD)}$$
  * **Simple Meaning**: The foundational Basel banking formula estimating total monetary loss: *How likely is a default ($\text{PD}$)* $\times$ *What percentage cannot be recovered ($\text{LGD}$)* $\times$ *How much money is currently owed ($\text{EAD}$)*.

---

## 🔬 Core System Components

### 1. 📊 Dashboard Modules
The Streamlit frontend (`app.py`) provides 5 dedicated views styled with a modern fintech dark/light theme:

1. **Customer Behavioral View**: 360-degree demographic profiles, credit scores, account balances, and RFM spending patterns.
2. **Transaction Analytics View**: Velocity metrics, merchant distribution, and inflow vs. outflow trends.
3. **Loan Performance View**: Non-performing loans (NPL), vintage delinquency curves, and live facility drawdown tracking.
4. **Credit Risk Underwriting**: Real-time loan simulator with live XGBoost default probability and interactive SHAP waterfall explanations.
5. **Fraud Security SOC**: High-risk anomaly detection feed, flag severity ranking, and analyst resolution workflow.

---

### 2. 🧠 Machine Learning Engine
Located in `ml_engine/`:
* **Feature Engineering** (`credit_features.py`, `fraud_features.py`): Transforms raw transactional logs into normalized financial vectors (DTI, PTI, velocity ratios, $Z$-scores).
* **Credit XGBoost Model** (`credit_risk_xgb.py`): Trained with `scale_pos_weight` rebalancing and evaluated with ROC-AUC and PR-AUC.
* **Fraud Isolation Forest** (`fraud_iso_forest.py`): Unsupervised anomaly detection tuned to catch the top $2\%$ anomalous transactions.

---

### 3. 🔌 API Gateway & Services
The backend is built with FastAPI in `api/` to decouple model inference from the UI layer:

<details>
<summary><b>📡 Click to view Core API Endpoints</b></summary>

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/credit/predict` | Underwrites loan application and returns default probability + SHAP values |
| `POST` | `/api/v1/fraud/score` | Evaluates transaction for velocity, impossible travel, and anomaly score |
| `GET` | `/api/v1/customers/{id}` | Fetches 360-degree customer profile and aggregated metrics |
| `GET` | `/api/v1/loans/portfolio-summary` | Aggregated portfolio performance and delinquency metrics |
| `GET` | `/health` | Health check & model artifact loading status |

</details>

---

### 4. 🗄️ Database & Data Pipeline
* **Schema** (`database/schema.sql`): PostgreSQL DDL for `customers`, `accounts`, `loans`, `loan_utilization`, `transactions`, and `fraud_alerts`.
* **Synthetic Generator** (`database/generate_synthetic.py`): Uses `Faker` and `NumPy` to generate realistic transactional datasets with realistic delinquency and fraud patterns.

---

## 📁 Project Structure

```text
bank-risk-analytics/
├── api/                     # FastAPI Gateway & REST Controllers
│   ├── routes/              # Modular routes (credit, fraud, customer, loan)
│   ├── services/            # Business & inference services (dashboard_svc, prediction_svc)
│   ├── models/              # Pydantic schemas (requests.py, responses.py)
│   └── main.py              # API entry point & CORS configuration
├── dashboard/               # Streamlit Multi-View Frontend
│   ├── customer_view.py     # 360° Customer profiles & behavior
│   ├── transaction_view.py  # Anomaly & volume analytics
│   ├── loan_view.py         # Vintage analysis & delinquency tracking
│   ├── credit_view.py       # Real-time underwriting & SHAP waterfall
│   └── fraud_view.py        # Fraud SOC triage & alert queue
├── ml_engine/               # Machine Learning & AI Pipeline
│   ├── feature_engineering/ # Behavioral & transactional feature transformations
│   ├── models/              # Training scripts (XGBoost, Isolation Forest)
│   └── saved_models/        # Serialized model artifacts (.joblib)
├── database/                # Relational Schemas & Generators
│   ├── schema.sql           # DDL for customers, accounts, loans, transactions
│   └── generate_synthetic.py# Realistic banking data generation with Faker
├── notebooks/               # Exploratory data analysis & model experiments
├── app.py                   # Streamlit Main Shell & UI styling
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```

---

## ⚙️ Configuration (`.env`)

| Variable | Description | Default |
| :--- | :--- | :--- |
| `API_HOST` | FastAPI host interface | `0.0.0.0` |
| `API_PORT` | FastAPI listening port | `8000` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost:5432/bank_risk` |
| `MODEL_PATH` | Path to trained model joblib directory | `./ml_engine/saved_models` |

---

