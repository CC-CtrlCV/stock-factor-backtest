# Technical Design: Multi-Factor Stock Return Prediction and Backtesting System

## 1. Architecture Overview

```mermaid
flowchart LR
    A["Config"] --> B["Data Loader"]
    B --> C["Preprocessing"]
    C --> D["Factor Engine"]
    D --> E["Label Builder"]
    E --> F["Train/Test Split"]
    F --> G["Model Trainer"]
    G --> H["Predictor"]
    H --> I["Portfolio Builder"]
    I --> J["Backtester"]
    J --> K["Metrics"]
    K --> L["Visualizer"]
    L --> M["Research Report"]
```

The system is organized as a modular research pipeline. Each module produces a clear output that becomes the input of the next module.

## 2. Technology Stack

### MVP Stack

- Language: Python
- Data processing: pandas, numpy
- Market data: yfinance
- Modeling: scikit-learn, LightGBM
- Visualization: matplotlib, plotly
- Report format: Jupyter Notebook and HTML export
- Configuration: YAML

### Possible Later Additions

- Qlib for professional AI quant research workflows.
- vectorbt for faster vectorized backtesting.
- Backtrader for event-driven strategy simulation.
- LSTM or Transformer models after the baseline system is stable.

## 3. Data Design

### Raw Market Data

Expected table schema:

| Column | Type | Description |
| --- | --- | --- |
| date | datetime | Trading date |
| ticker | string | Security identifier |
| open | float | Opening price |
| high | float | Highest price |
| low | float | Lowest price |
| close | float | Closing price |
| adj_close | float | Adjusted closing price |
| volume | float | Trading volume |

### Processed Data

Additional processed fields:

| Column | Description |
| --- | --- |
| return_1d | Daily adjusted return |
| dollar_volume | Adjusted close multiplied by volume |
| is_valid | Whether the row passes data quality checks |

### Feature Matrix

Feature data should use a long-table format:

| date | ticker | factor_1 | factor_2 | ... | label |
| --- | --- | --- | --- | --- | --- |

This format is easier for cross-sectional ranking and time-based splitting.

## 4. Factor Engineering

All features at date `t` must use information available on or before date `t`.

### Momentum Factors

```text
momentum_5d = adj_close_t / adj_close_t-5 - 1
momentum_10d = adj_close_t / adj_close_t-10 - 1
momentum_20d = adj_close_t / adj_close_t-20 - 1
```

### Volatility Factors

```text
volatility_10d = std(return_1d over previous 10 trading days)
volatility_20d = std(return_1d over previous 20 trading days)
```

### Moving Average Factors

```text
ma_5 = mean(adj_close over previous 5 trading days)
ma_20 = mean(adj_close over previous 20 trading days)
ma_gap_5 = adj_close_t / ma_5 - 1
ma_gap_20 = adj_close_t / ma_20 - 1
```

### Volume Factors

```text
volume_change_5d = volume_t / mean(volume over previous 5 trading days) - 1
volume_change_20d = volume_t / mean(volume over previous 20 trading days) - 1
```

### Technical Factors for Later Versions

- RSI
- MACD
- Bollinger Band position
- Price-volume correlation

## 5. Label Design

The primary label is future return.

```text
future_return_1d = adj_close_t+1 / adj_close_t - 1
future_return_5d = adj_close_t+5 / adj_close_t - 1
```

Optional ranking label:

```text
excess_future_return = stock_future_return - cross_section_mean_future_return
```

Important rule:

Features must not include data after date `t`. Labels intentionally use data after date `t`, but they are only used as training targets.

## 6. Train, Validation, and Test Split

The split must be based on time, not random sampling.

Example:

```text
Train:      2015-01-01 to 2020-12-31
Validation: 2021-01-01 to 2022-12-31
Test:       2023-01-01 to 2025-12-31
```

This avoids leakage from the future into the past.

## 7. Model Design

### Baseline 1: Ridge Regression

Purpose:

- Establish a simple linear baseline.
- Make factor direction easier to interpret.

### Baseline 2: Random Forest

Purpose:

- Capture nonlinear relationships.
- Provide feature importance.

### Main MVP Model: LightGBM

Purpose:

- Strong performance on tabular features.
- Efficient training.
- Supports feature importance and robust baseline comparison.

## 8. Prediction and Ranking

For each rebalance date:

1. Use the trained model to predict future return for all valid stocks.
2. Sort stocks by predicted return.
3. Select the Top-N stocks.
4. Assign equal portfolio weights.

Example:

```text
Top 10 stocks, equal weight:
each selected stock weight = 10%
```

## 9. Backtesting Logic

### MVP Backtest Assumptions

- Long-only strategy.
- Equal-weight allocation.
- Rebalance weekly or monthly.
- Execute at close price or next available close price.
- No leverage.
- No short selling.
- Fixed transaction cost rate.

### Portfolio Return

For each day:

```text
portfolio_return_t = sum(weight_i,t-1 * stock_return_i,t) - transaction_cost_t
```

### Transaction Cost

```text
turnover_t = sum(abs(weight_i,t - weight_i,t-1))
transaction_cost_t = turnover_t * cost_rate
```

## 10. Metrics Design

### Cumulative Return

```text
cumulative_return = final_nav / initial_nav - 1
```

### Annualized Return

```text
annualized_return = (final_nav / initial_nav) ** (252 / trading_days) - 1
```

### Annualized Volatility

```text
annualized_volatility = std(daily_returns) * sqrt(252)
```

### Sharpe Ratio

```text
sharpe = (annualized_return - risk_free_rate) / annualized_volatility
```

### Maximum Drawdown

```text
drawdown_t = nav_t / running_max_nav_t - 1
max_drawdown = min(drawdown_t)
```

### RankIC

RankIC measures whether predicted return ranking is consistent with actual future return ranking.

```text
RankIC_t = SpearmanCorrelation(predicted_return_t, actual_future_return_t)
```

### ICIR

```text
ICIR = mean(RankIC) / std(RankIC)
```

## 11. Configuration Design

The project should use a configuration file similar to:

```yaml
data:
  tickers: ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "JPM", "XOM", "UNH", "SPY"]
  benchmark: "SPY"
  start_date: "2015-01-01"
  end_date: "2025-12-31"

features:
  momentum_windows: [5, 10, 20]
  volatility_windows: [10, 20]
  moving_average_windows: [5, 20]
  volume_windows: [5, 20]

label:
  horizon: 5

model:
  type: "lightgbm"
  random_state: 42

backtest:
  top_n: 5
  rebalance_frequency: "W"
  transaction_cost: 0.001
  initial_capital: 1000000
```

## 12. Module Responsibilities

### `src/data_loader.py`

- Download raw data.
- Load cached raw data.
- Save raw data.

### `src/preprocessing.py`

- Clean price and volume data.
- Calculate daily returns.
- Filter invalid records.

### `src/factor_engine.py`

- Generate factor columns.
- Normalize or winsorize features in later versions.

### `src/label_builder.py`

- Generate forward return labels.
- Generate classification labels if needed.

### `src/model_trainer.py`

- Split data by time.
- Train selected models.
- Save model outputs.

### `src/predictor.py`

- Generate out-of-sample predictions.
- Rank stocks by date.

### `src/backtester.py`

- Convert rankings into portfolio weights.
- Simulate rebalancing.
- Calculate strategy returns.

### `src/metrics.py`

- Calculate performance metrics.
- Calculate RankIC and ICIR.

### `src/visualizer.py`

- Plot NAV curve.
- Plot drawdown curve.
- Plot model comparison tables.

## 13. Testing Strategy

The MVP should include focused tests for:

- Feature shifting and leakage prevention.
- Label generation.
- Maximum drawdown calculation.
- Annualized metric calculation.
- Portfolio weight generation.
- Transaction cost calculation.

## 14. Engineering Principles

- Keep data flow explicit.
- Avoid hidden global state.
- Use time-based splits only.
- Make backtest assumptions visible.
- Prefer simple models before complex models.
- Treat prediction performance and investment performance as separate evaluations.

