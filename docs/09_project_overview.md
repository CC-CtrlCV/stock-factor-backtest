# Project Overview

## 1. Project Purpose

This project builds a complete multi-factor stock return prediction and backtesting system.

It is not a single stock-price prediction script. It is a full quantitative research workflow:

```text
Market data
-> Data cleaning
-> Factor engineering
-> Forward-return label generation
-> Model training
-> Prediction evaluation
-> Stock ranking
-> Top-N portfolio construction
-> Backtesting
-> Risk metric calculation
-> Report and dashboard generation
```

The project is suitable for:

- Finance and banking data analysis portfolios
- Quant research internship portfolios
- Financial machine learning practice
- Python data engineering practice
- Backtesting and risk analytics demonstrations

## 2. Main Features

### Data Sources

The system supports four data modes:

| Source | Key Required | Usage |
| --- | --- | --- |
| Sample data | No | Stable local demo and tests |
| Yahoo Finance via yfinance | No | Real market data, may be rate-limited |
| Stooq API | Yes | Real market data when `STOOQ_API_KEY` is available |
| Local CSV | No | Manually downloaded Stooq-style CSV files |

### Data Processing

The preprocessing module:

- Standardizes OHLCV schema.
- Removes duplicate ticker-date rows.
- Filters invalid prices and volumes.
- Calculates adjusted daily return.
- Calculates dollar volume.
- Filters tickers with insufficient history.

Expected internal schema:

```text
date, ticker, open, high, low, close, adj_close, volume
```

For Stooq-style CSV files without `Adj Close`, the project maps:

```text
adj_close = close
```

### Factor Engineering

The factor engine creates price-volume factors:

| Factor Type | Examples |
| --- | --- |
| Momentum | 5-day, 10-day, 20-day return |
| Volatility | 10-day, 20-day rolling volatility |
| Moving-average deviation | close / MA - 1 |
| Volume change | volume / rolling average volume - 1 |

The factors are generated using current and historical data only.

### Label Generation

The label builder creates:

- Future return label, such as `future_return_5d`
- Cross-sectional excess future return
- Median outperformance label

The key target is:

```text
future_return_5d = adj_close(t+5) / adj_close(t) - 1
```

### Models

The model training module supports:

| Model | Role |
| --- | --- |
| Ridge Regression | Linear baseline |
| Random Forest | Nonlinear tree baseline |
| LightGBM | Gradient boosting model for tabular factors |

The dataset is split by time, not random sampling:

```text
Train period -> Validation period -> Test period
```

This reduces future-information leakage.

### Prediction Evaluation

The model metrics include:

- MSE
- MAE
- Directional accuracy
- RankIC
- RankIC standard deviation
- RankIC information ratio

RankIC is important in stock selection because the model's ranking ability is often more useful than exact point prediction.

### Portfolio Backtesting

The backtester converts predictions into a strategy:

1. Rank stocks by predicted future return.
2. Select Top-N stocks.
3. Allocate equal weight.
4. Rebalance weekly or monthly.
5. Subtract transaction cost based on turnover.
6. Compare with benchmark.

Backtest assumptions:

- Long-only portfolio
- Equal-weight Top-N selection
- Close-to-close return simulation
- No leverage
- No short selling
- Fixed transaction cost rate

### Risk Metrics

The backtest report includes:

- Cumulative return
- Annualized return
- Annualized volatility
- Sharpe ratio
- Maximum drawdown
- Calmar ratio
- Win rate
- Benchmark return
- Excess return
- Average turnover
- Total transaction cost

### Reports And Dashboards

The project generates:

- `reports/research_report.html`
- `reports/nav_curve.png`
- `reports/drawdown_curve.png`
- `reports/model_metrics.png`
- `reports/backtest_metrics.png`
- `frontend/index.html`
- A dynamic local dashboard from `src.serve_dashboard`
- A terminal summary from `src.cli_summary`

## 3. Technology Stack

| Area | Tools |
| --- | --- |
| Language | Python |
| Data processing | pandas, numpy |
| Market data | yfinance, requests, local CSV |
| Machine learning | scikit-learn, LightGBM |
| Visualization | matplotlib |
| Dashboard | Python standard library HTTP server, HTML, CSS, JavaScript |
| Configuration | YAML |
| Testing | pytest |
| Environment | conda, pip |

## 4. Repository Modules

| File | Responsibility |
| --- | --- |
| `src/data_loader.py` | Data sources and schema normalization |
| `src/preprocessing.py` | Data cleaning and daily return calculation |
| `src/factor_engine.py` | Factor generation |
| `src/label_builder.py` | Forward-return labels |
| `src/model_trainer.py` | Time split, model training, prediction |
| `src/metrics.py` | Prediction and backtest metrics |
| `src/backtester.py` | Top-N portfolio simulation |
| `src/visualizer.py` | Charts and HTML report |
| `src/serve_dashboard.py` | Dynamic browser dashboard |
| `src/cli_summary.py` | Terminal summary |
| `src/local_csv_tools.py` | Local CSV readiness checks and config generation |
| `src/run_full_pipeline.py` | End-to-end workflow |

## 5. Data Modes

### Sample Data Mode

This mode generates deterministic synthetic OHLCV data.

Use it to verify:

- Code environment
- Pipeline logic
- Reports
- Dashboard
- Tests

Do not use sample metrics as investment results.

### Yahoo Finance Mode

Yahoo mode uses yfinance. It requires no API key, but Yahoo may rate-limit requests.

### Stooq API Mode

Stooq mode uses `STOOQ_API_KEY`.

Set it in PowerShell:

```powershell
$env:STOOQ_API_KEY="your_api_key"
```

### Local CSV Mode

Local CSV mode is recommended when you manually download historical CSV files.

For proper Top-N stock selection, use multiple tickers.

## 6. Current Limitations

- The MVP uses price-volume factors only.
- It does not model market impact.
- It does not support live trading.
- It does not include broker integration.
- Local Stooq-style CSV files do not include adjusted close.
- Single-stock mode cannot demonstrate true cross-sectional stock selection.
- Real-data quality depends on the data source.

## 7. Future Improvements

Good extensions:

- Add Alpha Vantage as another official API data source.
- Add walk-forward retraining.
- Add feature importance and SHAP.
- Add sector-neutral ranking.
- Add portfolio constraints.
- Add vectorbt or Qlib integration.
- Add a richer frontend with interactive charts.

