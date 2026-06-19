# Multi-Factor Stock Return Prediction and Backtesting System

An end-to-end quantitative finance project that covers market data loading, factor engineering, forward-return prediction, model comparison, Top-N portfolio backtesting, risk analysis, report generation, and a local interactive dashboard.

This project is designed for finance, banking, securities, quant research, financial data science, and fintech resume portfolios.

## Highlights

- Complete research workflow from raw OHLCV data to HTML report.
- Multiple data modes: deterministic sample data, Yahoo Finance, Stooq API, and local Stooq-style CSV files.
- Multi-factor feature engineering with momentum, volatility, moving-average deviation, and volume factors.
- Machine learning baselines: Ridge Regression, Random Forest, and LightGBM.
- Prediction metrics: MSE, MAE, directional accuracy, RankIC, and RankIC information ratio.
- Top-N equal-weight portfolio backtesting with rebalance frequency and transaction cost settings.
- Risk metrics: cumulative return, annualized return, annualized volatility, Sharpe ratio, maximum drawdown, Calmar ratio, win rate, turnover, and excess return.
- Local browser dashboard for non-technical users.
- Terminal summary and modular command-line tools for developers.
- Tests and GitHub-ready documentation.

## Screens And Interfaces

Run the dynamic browser dashboard:

```powershell
conda activate stock-factor
python -m src.serve_dashboard --config config.yaml
```

Or double-click:

```text
start_dashboard.bat
```

Developer terminal summary:

```powershell
python -m src.cli_summary --config config.yaml
```

Or double-click:

```text
dev_summary.bat
```

## Quick Start

Create the environment:

```powershell
conda env create -f environment.yml
conda activate stock-factor
```

If the environment already exists:

```powershell
conda env update -f environment.yml --prune
conda activate stock-factor
```

Run the full deterministic sample workflow:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
python -m src.serve_dashboard --config config.yaml
```

Run tests:

```powershell
python -m pytest
```

## Real Data Options

### Option 1: Yahoo Finance

Yahoo Finance does not require an API key, but it may rate-limit requests.

```powershell
python -m src.run_full_pipeline --config config.yaml --force-download
```

### Option 2: Stooq API

Set a Stooq API key if available:

```powershell
$env:STOOQ_API_KEY="your_api_key"
python -m src.run_full_pipeline --config config.yaml --data-source stooq --force-download
```

### Option 3: Local CSV Files

Use manually downloaded Stooq-style CSV files. A single AAPL example is supported:

```powershell
python -m src.run_full_pipeline --config config_local_aapl.yaml
python -m src.serve_dashboard --config config_local_aapl.yaml
```

For a proper multi-stock Top-N strategy, place CSV files such as:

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

Then check readiness:

```powershell
python -m src.local_csv_tools check --config config_local_multi.yaml
```

Run:

```powershell
python -m src.run_full_pipeline --config config_local_multi.yaml
python -m src.serve_dashboard --config config_local_multi.yaml
```

## Pipeline Commands

You can run the pipeline step by step:

```powershell
python -m src.run_data_pipeline --config config.yaml --sample-data
python -m src.run_feature_pipeline --config config.yaml
python -m src.run_model_pipeline --config config.yaml
python -m src.run_backtest_pipeline --config config.yaml
python -m src.run_report_pipeline --config config.yaml
python -m src.run_frontend_pipeline --config config.yaml
```

Or run everything:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
```

## Project Structure

```text
.
|-- config.yaml
|-- config_local_aapl.yaml
|-- config_local_multi.yaml
|-- environment.yml
|-- requirements.txt
|-- src/
|   |-- data_loader.py
|   |-- preprocessing.py
|   |-- factor_engine.py
|   |-- label_builder.py
|   |-- model_trainer.py
|   |-- metrics.py
|   |-- backtester.py
|   |-- visualizer.py
|   |-- serve_dashboard.py
|   `-- run_full_pipeline.py
|-- tests/
|-- docs/
|-- data/
|-- reports/
|-- frontend/
|-- start_dashboard.bat
|-- dev_summary.bat
|-- run_aapl_local.bat
|-- run_local_multi.bat
`-- check_local_csv.bat
```

Generated files under `data/`, `reports/`, and `frontend/index.html` are ignored by git.

## Documentation

- [Project Overview](docs/09_project_overview.md)
- [User Guide](docs/10_user_guide.md)
- [Technical Design](docs/02_technical_design.md)
- [Environment Setup](docs/05_environment_setup.md)
- [Local CSV Usage](docs/08_local_csv_usage.md)
- [Resume and Interview Notes](docs/04_resume_interview_notes.md)
- [GitHub Release Checklist](docs/07_github_release_checklist.md)

## Important Notes

- Sample-data metrics are only for workflow validation. Do not use them as real investment results.
- Local single-stock CSV mode is useful for testing real downloaded data, but true Top-N cross-sectional selection requires multiple tickers.
- This project is for research and education only. It is not investment advice.

## License

MIT License. See [LICENSE](LICENSE).

