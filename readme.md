# Poland Energy Demand Forecasting Pipeline



## Project Overview
This project presents an end-to-end Machine Learning pipeline designed to forecast hourly electricity demand (MW) in Poland (National Power System). 

By leveraging historical load data, calendar events, and meteorological metrics, the champion **XGBoost model achieved a Mean Absolute Percentage Error (MAPE) of just  2,31% and RMSE = 592,52**. This performance closely trails the highly confidential, official forecasts provided by the transmission system operator (MAPE = 2.21% and RMSE = 543,12), demonstrating the immense power of robust Feature Engineering.

## Architecture & Data Flow

The solution is built with a production-ready mindset, featuring automated data processing, rigorous testing, and a centralized Data Warehouse.

1. **Extraction:** Raw CSV ingestion (ENTSO-E/PSE load data and regional weather).
2. **Transformation (ETL):** Data cleansing, handling missing values, and unifying time zones (UTC to Local Warsaw Time).
3. **Storage:** Storing structured tables (Star Schema: `Fact_Energy_Hourly`, `Dim_Date`) in a **Microsoft SQL Server** database.
4. **Feature Engineering:** Creating autoregressive lags (24h, 168h), 24h rolling means, holiday flags (`holidays` library), and cyclical trigonometric time encoding (Sin/Cos).
5. **Modeling:** Expanding-Window Cross-Validation applied to tree-based models (XGBoost, Random Forest), deep learning (LSTM), and linear baselines.
6. **Reporting:** Predictions are pushed back to SQL, feeding an interactive **Power BI** management dashboard.

---

## Model Performance

The models were evaluated on an out-of-sample test set (2024+ data) to prevent future data leakage.

| Model | RMSE [MW] | MAE [MW] | R² Score | MAPE | Mean Error [MW] |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *PSE Forecast (Benchmark)* | 543.12 | 403.81 | 0.971 | 2.21% | -113.65 |
| **XGBoost** | **592.52** | **423.23** | **0.966** | **2.31%** | **-35.36** |
| Random Forest | 605.68 | 429.19 | 0.964 | 2.36% | -70.26 |
| LSTM (Deep Learning) | 641.99 | 473.46 | 0.960 | 2.60% | -51.24 |
| ElasticNet + Poly | 748.68 | 545.67 | 0.946 | 2.97% | -113.32 |
| Linear Regression | 1009.32 | 733.61 | 0.901 | 4.04% | -18.14 |

*Insight: The XGBoost model proved to be highly accurate and the most unbiased (Mean Error closest to 0), whereas the official PSE benchmark systematically overestimates demand as a safety margin.*

---

## Feature Importance & Interpretability
To ensure business trust, the model's decision-making was visualized using Feature Gain.


* **`Lag_168h`**: The demand exactly one week prior is the strongest predictor, proving the grid operates on a strict 7-day loop.
* **`IsHoliday`**: Acts as an "emergency brake". Non-working days cause a drastic reduction in power consumption.
* **Short-term Lags**: `Lag_24h` and rolling means help the model adjust to sudden momentum shifts (e.g., unexpected weather anomalies).


Energy-Demand-Forecasting-PL/
│
├── data/                          # Local data storage (ignored by git)
│   ├── load/                      # Raw energy demand CSV files (PSE / ENTSO-E)
│   └── weather/                   # Raw weather CSV files (Warsaw, Cracow, Gdansk)
│
├── sql/
│   └── init_database.sql          # Database schema initialization
│
├── src/                           # Source code
│   ├── __init__.py
│   ├── config.py                  # Project configuration
│   ├── ETL.py                     # Data extraction & transformation pipeline
│   ├── load_and_clean_data.py     # Data loading & preprocessing
│   ├── sql_connector.py           # Database connection handler
│   ├── features_engineering.py    # Feature creation
│   └── model_training.py          # ML training & evaluation
│
├── notebooks/
│   └── Energy_Demand_Forecasting_Pipeline.ipynb
│
├── tests/            # Unit tests
│   ├── __init__.py             
│   ├── conftest.py
│   ├── test_energy_data.py
│   ├── test_weather_data.py
│   └── test_merge_data.py
│
├── reports/
│   ├── Executive_Summary_EN.pdf
│   ├── Executive_Summary_PL.pdf
│   ├── Report_EN.pdf
│   └── Report_PL.pdf
│
├── model_saved/
│   └── xgb_model_energy.pkl       # Trained model artifact
│
├── .env.example                   # Environment variables template (DB credentials)
├── .gitignore
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation


Data Format Requirements:
All input CSV files (load and weather data) must have timestamps in UTC+0 (Universal Time Coordinated).
The ETL pipeline (src/etl.py) is designed to perform the conversion to Polish local time (CET/CEST) automatically, but it expects the source timezone to be UTC+0.