# User Guide

This guide explains how to install, configure, run, and customize the project.

## 1. Environment Setup

### Create Conda Environment

```powershell
conda env create -f environment.yml
conda activate stock-factor
```

### Update Existing Environment

```powershell
conda env update -f environment.yml --prune
conda activate stock-factor
```

### Verify Installation

```powershell
python -m pytest
```

Expected result:

```text
all tests passed
```

## 2. Fastest Demo Run

Use sample data:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
python -m src.serve_dashboard --config config.yaml
```

This creates:

```text
data/raw/market_data.csv
data/processed/market_data.csv
data/features/factor_dataset.csv
data/features/model_predictions.csv
reports/research_report.html
frontend/index.html
```

The browser dashboard opens at:

```text
http://127.0.0.1:8765/
```

## 3. User Entry Points

### Ordinary User

Run:

```text
start_dashboard.bat
```

This starts a browser dashboard for viewing results.

### Developer

Run:

```text
dev_summary.bat
```

This prints a terminal summary of the latest generated artifacts.

### AAPL Local CSV Demo

If `data/aapl_us_d.csv` exists:

```text
run_aapl_local.bat
```

### Multi-CSV Check

```text
check_local_csv.bat
```

### Multi-CSV Run

After all local CSV files are present:

```text
run_local_multi.bat
```

## 4. Running Step By Step

Instead of the full pipeline, each stage can be run independently:

```powershell
python -m src.run_data_pipeline --config config.yaml --sample-data
python -m src.run_feature_pipeline --config config.yaml
python -m src.run_model_pipeline --config config.yaml
python -m src.run_backtest_pipeline --config config.yaml
python -m src.run_report_pipeline --config config.yaml
python -m src.run_frontend_pipeline --config config.yaml
```

## 5. Configuration Files

### `config.yaml`

Default configuration. It supports sample mode, Yahoo Finance mode, and Stooq mode.

Use sample mode:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
```

Use Yahoo Finance:

```powershell
python -m src.run_full_pipeline --config config.yaml --force-download
```

Use Stooq API:

```powershell
$env:STOOQ_API_KEY="your_api_key"
python -m src.run_full_pipeline --config config.yaml --data-source stooq --force-download
```

### `config_local_aapl.yaml`

Single-stock local CSV example.

Use:

```powershell
python -m src.run_full_pipeline --config config_local_aapl.yaml
```

### `config_local_multi.yaml`

Multi-stock local CSV example.

Use after downloading the required CSV files:

```powershell
python -m src.run_full_pipeline --config config_local_multi.yaml
```

## 6. Where To Put Your Own Data

Put manually downloaded Stooq-style CSV files in:

```text
data/
```

Recommended file names:

```text
data/aapl_us_d.csv
data/msft_us_d.csv
data/googl_us_d.csv
data/amzn_us_d.csv
data/meta_us_d.csv
data/nvda_us_d.csv
data/jpm_us_d.csv
data/xom_us_d.csv
data/unh_us_d.csv
data/spy_us_d.csv
```

Expected CSV format:

```text
Date,Open,High,Low,Close,Volume
```

The project maps:

```text
adj_close = Close
```

## 7. Checking Local CSV Files

Run:

```powershell
python -m src.local_csv_tools check --config config_local_multi.yaml
```

It prints which files are present and which files are missing.

## 8. Changing Parameters

Edit the YAML config file.

### Change Tickers

```yaml
data:
  tickers: [AAPL, MSFT, SPY]
  benchmark: SPY
```

For local CSV mode, also update:

```yaml
local_files:
  AAPL: data/aapl_us_d.csv
  MSFT: data/msft_us_d.csv
  SPY: data/spy_us_d.csv
```

### Change Date Range

```yaml
data:
  start_date: "2015-01-01"
  end_date: "2025-12-31"
```

### Change Factor Windows

```yaml
features:
  momentum_windows: [5, 10, 20]
  volatility_windows: [10, 20]
  moving_average_windows: [5, 20]
  volume_windows: [5, 20]
```

### Change Prediction Horizon

```yaml
label:
  horizon: 5
```

This controls `future_return_5d`.

### Change Models

```yaml
model:
  models:
    - ridge
    - random_forest
    - lightgbm
```

Supported model names:

```text
ridge
random_forest
lightgbm
```

### Change Train/Test Split

```yaml
model:
  train_ratio: 0.6
  validation_ratio: 0.2
```

The remaining period is used as test data.

### Change Backtest Settings

```yaml
backtest:
  top_n: 5
  rebalance_frequency: W
  transaction_cost: 0.001
  initial_capital: 1000000
```

Common rebalance values:

```text
D = daily
W = weekly
M = monthly
```

## 9. Generated Outputs

Generated files:

```text
data/raw/market_data.csv
data/processed/market_data.csv
data/features/factor_dataset.csv
data/features/model_predictions.csv
reports/model_metrics.csv
reports/backtest_nav.csv
reports/backtest_metrics.csv
reports/nav_curve.png
reports/drawdown_curve.png
reports/model_metrics.png
reports/backtest_metrics.png
reports/research_report.html
frontend/index.html
```

These files are ignored by git.

## 10. Dashboard Usage

Start:

```powershell
python -m src.serve_dashboard --config config.yaml
```

Open:

```text
http://127.0.0.1:8765/
```

Dashboard features:

- User and Developer modes
- Overview, charts, and tables tabs
- Model filter
- Refresh button
- Report and CSV links
- Copy command buttons
- Developer API endpoint list

Stop:

```text
Ctrl+C
```

## 11. Terminal Summary

Run:

```powershell
python -m src.cli_summary --config config.yaml
```

This prints:

- Backtest period
- Benchmark
- Top-N and rebalance settings
- Best Sharpe model
- Best RankIC model
- Key artifact paths

## 12. Common Problems

### Yahoo Finance Rate Limit

If Yahoo returns `Too Many Requests`, retry later or use local CSV mode.

### Stooq API Key Not Available

Use local CSV files downloaded manually.

### Single-Stock Results Look Identical Across Models

This is expected. With one ticker and `top_n: 1`, every model selects the same stock. Use multiple tickers for real cross-sectional Top-N selection.

### Generated Data Should Not Be Committed

Do not commit:

```text
data/*.csv
data/raw/*
data/processed/*
data/features/*
reports/*
frontend/index.html
```

## 13. GitHub Publishing

Before pushing:

```powershell
python -m pytest
python -m src.run_full_pipeline --config config.yaml --sample-data
```

Then check:

```powershell
git status --short --ignored
```

Only source code, tests, configs, scripts, and documentation should be committed.

