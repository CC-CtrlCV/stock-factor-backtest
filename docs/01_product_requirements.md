# Product Requirements: Multi-Factor Stock Return Prediction and Backtesting System

## 1. Project Background

Financial institutions care about whether a candidate can connect data, models, and business evaluation metrics. A stock prediction project is only credible when it includes the full research chain: data acquisition, factor construction, model training, portfolio formation, backtesting, and risk analysis.

This project is designed to demonstrate that full chain. It should look like a small but complete quantitative research platform rather than a single notebook that predicts tomorrow's stock price.

## 2. Product Goal

Build an end-to-end system that uses historical stock market data and multi-factor features to predict future stock returns, construct a rule-based investment strategy from model outputs, and evaluate the strategy through financial risk and performance metrics.

The system should answer three business questions:

1. Do price-volume factors contain useful predictive information for future returns?
2. Which model produces more stable cross-sectional ranking signals?
3. Can a Top-N stock selection strategy outperform a benchmark after transaction costs?

## 3. Target Users

### Primary User

The primary user is a student or junior candidate applying for finance, banking, quant research, risk analytics, data science, or financial technology roles.

### Secondary User

The secondary user is an interviewer or reviewer who wants to quickly understand:

- The candidate's financial logic
- The candidate's data engineering ability
- The candidate's machine learning ability
- Whether the candidate understands backtesting and risk metrics
- Whether the project is more than a toy prediction script

## 4. Project Value

The project should create value in three ways:

- Business value: connect stock selection signals with portfolio returns and risk.
- Technical value: show a clean, modular machine learning pipeline.
- Resume value: provide charts, metrics, and talking points suitable for interviews.

## 5. MVP Scope

The MVP should include the minimum complete research loop.

### In Scope

- Download daily market data for a configurable stock universe.
- Clean missing values, align trading dates, and adjust prices.
- Construct factor features from price and volume data.
- Build future return labels.
- Train and evaluate multiple baseline models.
- Convert predictions into stock rankings.
- Build a Top-N long-only equal-weight portfolio.
- Rebalance weekly or monthly.
- Include simple transaction cost assumptions.
- Compare strategy performance with a benchmark index or ETF.
- Output risk and return metrics.
- Generate charts and a final report.

### Out of Scope

- Real-time trading.
- Broker API integration.
- Intraday or tick-level data.
- Order book modeling.
- Margin, short selling, leverage, and derivatives.
- Reinforcement learning in the first version.
- Complex deep learning models before the baseline pipeline is validated.

## 6. User Stories

### Data Research User

As a project user, I want to download historical data for a selected stock universe, so that I can quickly create a reliable research dataset.

### Factor Research User

As a project user, I want to generate common price-volume factors, so that I can analyze whether these factors have predictive power.

### Model Research User

As a project user, I want to train different machine learning models, so that I can compare prediction and ranking performance.

### Strategy Research User

As a project user, I want to transform model predictions into portfolio weights, so that I can evaluate whether the signal is tradable.

### Interview Reviewer

As an interviewer, I want to see clear metrics and charts, so that I can judge whether the candidate understands financial model evaluation.

## 7. Core Workflow

```text
Select stock universe and date range
-> Download daily OHLCV data
-> Clean and align data
-> Construct factor matrix
-> Build future return labels
-> Split train, validation, and test periods by time
-> Train baseline models
-> Generate out-of-sample predictions
-> Rank stocks by predicted return
-> Select Top-N stocks
-> Rebalance portfolio
-> Calculate daily portfolio NAV
-> Evaluate returns, drawdown, and signal quality
-> Generate final report
```

## 8. Functional Requirements

### 8.1 Data Module

The system should support:

- Input stock tickers.
- Input start and end dates.
- Download OHLCV data.
- Store raw data locally.
- Reuse existing local data when available.
- Validate missing values and date coverage.

Expected raw fields:

- date
- ticker
- open
- high
- low
- close
- adjusted close
- volume

### 8.2 Preprocessing Module

The system should support:

- Sorting by ticker and date.
- Removing duplicated records.
- Handling missing prices and volumes.
- Aligning securities by trading date.
- Calculating adjusted returns.
- Filtering stocks with insufficient history.

### 8.3 Factor Module

The system should generate factors such as:

- 5-day, 10-day, and 20-day momentum.
- 10-day and 20-day volatility.
- Moving average deviation.
- Volume change rate.
- Turnover-style volume factor when volume data is available.
- RSI and MACD in later versions.

Each factor should avoid future information leakage.

### 8.4 Label Module

The system should support:

- Future 1-day return.
- Future 5-day return.
- Optional binary label: whether a stock outperforms the cross-sectional median.
- Optional benchmark-relative return.

Labels must be shifted forward correctly so that features at date `t` only predict returns after date `t`.

### 8.5 Model Module

The MVP should support:

- Ridge Regression as a linear baseline.
- Random Forest as a nonlinear baseline.
- LightGBM as the main tree-based model.

Model evaluation should include:

- Mean squared error or mean absolute error for return prediction.
- RankIC for cross-sectional ranking quality.
- Directional accuracy as a supplementary metric.

### 8.6 Portfolio Construction Module

The system should support:

- Ranking stocks by predicted return.
- Selecting Top-N stocks.
- Equal-weight allocation.
- Configurable rebalance frequency.
- Configurable transaction cost.
- Optional benchmark ETF comparison.

### 8.7 Backtesting Module

The backtester should calculate:

- Daily portfolio value.
- Daily strategy return.
- Turnover.
- Transaction cost impact.
- Benchmark return.
- Excess return.

The first version can use a simplified close-to-close backtest.

### 8.8 Metrics Module

The system should calculate:

- Cumulative return.
- Annualized return.
- Annualized volatility.
- Sharpe ratio.
- Maximum drawdown.
- Calmar ratio.
- Win rate.
- Benchmark excess return.
- RankIC mean.
- RankIC information ratio.

### 8.9 Visualization Module

The report should include:

- Strategy NAV curve.
- Benchmark NAV curve.
- Drawdown curve.
- Monthly return heatmap in a later version.
- Factor correlation heatmap in a later version.
- Model comparison table.
- Risk metric summary table.

## 9. Non-Functional Requirements

### Reproducibility

The project should use a configuration file for universe, date range, model type, rebalance frequency, and transaction cost.

### Explainability

Factors and metrics should be named clearly. The final report should explain what each major metric means in finance terms.

### Maintainability

Each module should have a single responsibility. Data loading, factor generation, model training, backtesting, and visualization should be separated.

### Interview Readability

The README and report should make the full workflow understandable within five minutes.

## 10. Success Criteria

The MVP is successful when:

- A user can run the full workflow from raw data to report.
- At least three models can be compared.
- The backtest produces a valid NAV curve.
- Risk metrics are calculated correctly.
- The strategy is compared with a benchmark.
- The project can be described clearly in a resume bullet and in a 2-minute interview answer.

## 11. Key Risks

### Data Leakage

Features may accidentally use future information. The project must use strict shifting and time-based splits.

### Overfitting

Model performance may look good in-sample but fail out-of-sample. The project should emphasize test-period performance.

### Survivorship Bias

Using only current large-cap stocks may overstate historical performance. The MVP can acknowledge this limitation in the report.

### Transaction Cost Ignored

Ignoring costs can make frequent rebalancing look unrealistically profitable. The MVP should include a simple cost model.

### Misleading Prediction Metrics

Low prediction error does not necessarily mean good investment performance. The project should evaluate both prediction quality and portfolio results.

## 12. Resume Storyline

The final resume story should emphasize:

- Full quantitative research pipeline.
- Multi-factor feature engineering.
- Time-series train/test split to avoid leakage.
- Machine learning model comparison.
- Portfolio backtesting and benchmark comparison.
- Financial risk metrics such as Sharpe ratio and maximum drawdown.

Suggested resume bullet:

Built an end-to-end multi-factor stock return prediction and backtesting system using daily market data, engineered momentum, volatility, volume, and moving-average factors, trained Ridge, Random Forest, and LightGBM models for forward return prediction, and evaluated Top-N stock selection strategies using RankIC, annualized return, Sharpe ratio, maximum drawdown, and benchmark excess return.

