# 🌾 AgriCast: Mandi Intelligence System

**A data-driven agricultural market intelligence system that analyses historical mandi prices, compares agricultural markets, explores seasonal trends, and evaluates short-term commodity price forecasts.**

Built using **Python, Pandas, NumPy, Scikit-learn, Plotly and Streamlit**, AgriCast transforms historical agricultural market data into interactive insights through statistical analysis and machine learning.

---

## 🎯 Problem Statement

Agricultural commodity prices fluctuate across mandis and over time. Farmers and other agricultural stakeholders often have limited access to tools that help them understand historical price behaviour, compare market performance and explore potential price movements.

Simply identifying a mandi with the highest recorded price is not enough. Price variability, reporting frequency, historical coverage and data recency also matter when interpreting market performance.

**AgriCast addresses this challenge** by developing an interactive market intelligence platform that analyses historical mandi data, compares market-level price behaviour and evaluates whether machine learning models can provide useful short-term price forecasts.

The system focuses on transparent, data-backed analysis rather than guaranteed selling-price or profit recommendations.

---

## 🎯 Project Objectives

1. Collect, clean and process historical agricultural mandi price records.
2. Analyse commodity-wise and market-wise price distributions.
3. Compare mandis using historical modal prices and statistical indicators.
4. Study price volatility, variability and reporting coverage.
5. Explore seasonal patterns and historical price trends.
6. Develop short-term forecasting models for selected commodities.
7. Evaluate forecasting performance using chronological backtesting.
8. Build an interactive dashboard for exploring agricultural market intelligence.

---

## 🛠️ Tech Stack

| Technology   | Purpose                                    |
| ------------ | ------------------------------------------ |
| Python       | Core programming language                  |
| Pandas       | Data cleaning, transformation and analysis |
| NumPy        | Numerical and statistical operations       |
| Plotly       | Interactive data visualisation             |
| Scikit-learn | Machine learning and forecasting models    |
| Streamlit    | Interactive web application                |
| Pytest       | Automated testing                          |
| Git & GitHub | Version control and project management     |

---

## 🌱 Agricultural Data Coverage

**Geographical scope:** Selected districts and mandis in Madhya Pradesh.

**Commodity coverage:** Configured agricultural commodities, subject to validation against the actual source dataset.

The project configuration should be treated as the source of truth for the supported crop and district combinations. Coverage may differ across commodities and markets depending on available historical records.

---

## 🚀 Key Features

### 1. Data Cleaning & Processing

- Loads historical mandi price records.
- Validates required columns and data types.
- Standardises and prepares data for analysis.
- Handles invalid and missing observations according to the processing rules.
- Generates cleaned and intermediate datasets in Parquet format.
- Produces data coverage information for analysis.

### 2. Statistical & Exploratory Data Analysis

- Commodity-wise price distribution analysis.
- Market-level historical price comparisons.
- Mean and median modal price calculations.
- Price spread and variability analysis.
- Identification of differences in market reporting coverage.
- Historical price behaviour across selected commodities.

### 3. Mandi Intelligence & Market Comparison

Compares agricultural markets using transparent statistical indicators:

- **Median Modal Price:** Typical historical modal price.
- **Mean Modal Price:** Average recorded modal price.
- **Coefficient of Variation (CV):** Relative price variability.
- **Interquartile Range (IQR):** Spread of the middle 50% of observations.
- **Observation Count:** Number of available price records.
- **Active Days/Weeks:** Historical reporting coverage.
- **Latest Report Date:** Most recent available observation.
- **Days Since Last Report:** Recency of market information.

Markets are ordered primarily by historical median modal price, while variability, coverage and recency provide additional context.

**Methodological improvement:** The earlier arbitrary weighted scoring approach has been removed. AgriCast does not declare a universally best mandi or equate a higher historical price with higher farmer profit.

### 4. Seasonal Analysis

- Explore commodity price movements over time.
- Analyse historical seasonal behaviour.
- Identify recurring patterns where sufficient observations exist.
- Compare price behaviour across selected commodities and markets.

### 5. Historical Price Trends

- Interactive historical price trend visualisations.
- Commodity-wise and market-wise exploration.
- Examination of price movements and fluctuations.
- Comparison of historical market behaviour.

### 6. Price Forecasting — Machine Learning

AgriCast experiments with two forecasting approaches:

**Ridge Regression**

- Linear regression with L2 regularisation.
- Helps model relationships between selected forecasting features and historical prices.

**HistGradientBoosting**

- Tree-based gradient boosting model.
- Captures nonlinear relationships in structured data.

**Persistence Baseline**

- Assumes the future price remains equal to the latest available price.
- Provides a simple benchmark against which machine learning models are evaluated.

**Forecasting setup:**

- Weekly commodity price series.
- Weekly median price aggregation.
- Minimum three source reports per crop-district-week.
- One-week and four-week forecast horizons.
- Two chronological backtesting folds.
- Separate evaluation by commodity and forecast horizon.

### 7. Model Evaluation

Forecasting performance is evaluated using:

| Metric         | Purpose                                         |
| -------------- | ----------------------------------------------- |
| MAE            | Measures average absolute prediction error      |
| RMSE           | Penalises larger prediction errors more heavily |
| sMAPE          | Measures relative prediction error              |
| Baseline Skill | Compares model performance against persistence  |

A forecast is labelled **trusted** only when sufficient evaluation observations are available and the selected model outperforms the persistence baseline on MAE in both backtesting folds.

This is a conservative historical evaluation rule, not a guarantee of future forecasting accuracy.

---

## 📁 Project Structure

```text
AgriCast/
│
├── app.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── .gitignore
│
├── data/
│   └── Local source and processed datasets
│
├── models/
│   └── Generated model artifacts
│
├── reports/
│   └── Forecast evaluation outputs
│
├── docs/
│   ├── market_comparison_methodology.md
│   └── forecast_evaluation_methodology.md
│
├── tests/
│   └── Automated test files
│
├── scripts/
│   ├── build_dataset.py
│   └── run_forecast.py
│
└── src/
    ├── config.py
    ├── data_loader.py
    ├── data_pipeline.py
    ├── recommendations.py
    ├── forecasting.py
    ├── analysis.py
    ├── ui.py
    │
    └── pages/
        ├── market_recommendations.py
        ├── seasonal_analysis.py
        ├── price_trends.py
        ├── forecast_lab.py
        └── about.py
```

---

## ▶️ How to Run

### 1. Clone the Repository

```bash
git clone < https://github.com/shreyashpatel19/AgriCast-Mandi-Intelligence-System.git >

cd AgriCast-Mandi-Intelligence-System
```

### 2. Create a Virtual Environment

```bash
py -m venv .venv
```

### 3. Install Dependencies

```bash
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For development and testing:

```bash
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

### 4. Add the Source Dataset

Place the original historical mandi dataset at:

```text
data/mandi_prices.csv
```

The raw dataset is not included in the repository by default. Obtain it from its authorised source and follow the dataset's applicable redistribution terms.

### 5. Build the Dataset

```bash
.venv\Scripts\python.exe -m scripts.build_dataset
```

### 6. Generate Forecasts

```bash
.venv\Scripts\python.exe -m scripts.run_forecast
```

### 7. Launch AgriCast

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

`http://localhost:8501`

### 8. Run Automated Tests

```bash
.venv\Scripts\python.exe -m pytest -q
```

---

## 📊 Sample Output & Dashboard

AgriCast provides interactive analytical views for:

1. Mandi market comparison.
2. Seasonal price analysis.
3. Historical price trends.
4. Forecast evaluation and price predictions.
5. Project methodology and limitations.

## 📸 Application Screenshots

### Main Dashboard

![AgriCast Dashboard](assets/screenshots/dashboard.png)

### Mandi Market Comparison

![Mandi Comparison](assets/screenshots/market_comparison.png)

### Seasonal Analysis

![Seasonal Analysis](assets/screenshots/seasonal_analysis.png)

### Historical Price Trends

![Price Trends](assets/screenshots/price_trends.png)

### Forecasting & Evaluation

![Forecast Lab](assets/screenshots/forecast_lab.png)

---

## 🔬 Methodological Considerations

AgriCast is designed around transparent analytical interpretation.

- Historical median price is used as the primary market comparison metric.
- Variability and reporting coverage are displayed alongside price levels.
- Weekly price observations are based on median aggregation.
- Forecast models are evaluated using chronological backtesting.
- A persistence baseline is included to establish a meaningful benchmark.
- Forecast trust is based on historical evaluation rather than prediction availability alone.

Detailed documentation:

- `docs/market_comparison_methodology.md`
- `docs/forecast_evaluation_methodology.md`

---

## ⚠️ Limitations

- Historical prices do not guarantee future market prices.
- Reporting frequency and data availability may vary between mandis.
- Forecast performance may differ across commodities and forecast horizons.
- Transportation expenses, market fees and commissions are not included.
- Crop quality, grading, quantity and farmer-specific selling conditions are not modelled.
- Market comparisons do not represent guaranteed profit or net realisation.
- Experimental forecasts should not be treated as assured trading or selling advice.

AgriCast is intended for historical market exploration and analytical decision support.

---

## 🔮 Future Scope

- Integration of additional verified agricultural market datasets.
- Automated data updates from authorised market data sources.
- More extensive chronological forecasting evaluation.
- Investigation of additional weather and seasonal explanatory variables.
- Model performance monitoring and forecast error analysis.
- Expansion to additional commodities, markets and geographical regions.
- Improved deployment and data pipeline automation.

Future improvements will be introduced only when supported by suitable data and meaningful evaluation.

---

## 👨‍💻 About the Project

AgriCast is a practical agricultural data analytics and machine learning project developed to demonstrate an end-to-end analytical workflow.

**Skills demonstrated:**

- Data Collection & Preprocessing
- Exploratory Data Analysis (EDA)
- Statistical Analysis
- Market Intelligence
- Time-Series Data Preparation
- Machine Learning
- Forecast Evaluation
- Interactive Data Visualisation
- Python Application Development

**Project Name:** AgriCast — Mandi Intelligence System  
**Domain:** Agricultural Data Analytics  
**Application:** Streamlit  
**Language:** Python

---

## 📄 License

This project's source code is licensed under the [MIT License](LICENSE).

Dataset licensing and project-code licensing are separate; this project licence does not grant permission to redistribute the underlying source dataset.
