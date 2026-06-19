# GitHub Release Checklist

## Before Publishing

- Confirm `python -m pytest` passes.
- Confirm `python -m src.run_full_pipeline --config config.yaml --sample-data` completes.
- Confirm `python -m src.serve_dashboard --config config.yaml` opens the local dashboard.
- Confirm generated files under `data/`, `reports/`, and `frontend/index.html` are not committed.
- Confirm no API keys or private files are committed.

## Recommended Commit Contents

Commit:

- `src/`
- `tests/`
- `docs/`
- `README.md`
- `config.yaml`
- `config_local_aapl.yaml`
- `config_local_multi.yaml`
- `environment.yml`
- `requirements.txt`
- `pytest.ini`
- `.gitignore`
- `.env.example`
- `LICENSE`
- `start_dashboard.bat`
- `dev_summary.bat`
- `run_aapl_local.bat`
- `run_local_multi.bat`
- `check_local_csv.bat`

Do not commit:

- `data/raw/market_data.csv`
- `data/*.csv`
- `data/processed/market_data.csv`
- `data/features/*.csv`
- `reports/*`
- `frontend/index.html`
- `.venv/`
- `.pytest_cache/`
- `.pytest_tmp/`

## Suggested Repository Description

```text
End-to-end multi-factor stock return prediction and Top-N portfolio backtesting system with ML models, risk metrics, reports, and a local dashboard.
```

## Suggested Topics

```text
quantitative-finance, machine-learning, backtesting, stock-prediction, lightgbm, portfolio-analysis, python
```

## GitHub README Screenshot Plan

After real or sample artifacts are generated locally:

1. Open the dashboard.
2. Capture one screenshot of the Overview tab.
3. Capture one screenshot of the Charts tab.
4. Add screenshots only if you are comfortable committing image assets.

For resume use, do not show sample-data performance as real investment results.
