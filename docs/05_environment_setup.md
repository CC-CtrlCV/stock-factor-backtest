# Environment Setup

## Recommended Environment

The project uses a dedicated conda environment:

```text
stock-factor
```

The environment has been configured locally with Python 3.11 and the project dependencies from `requirements.txt`.

## Create Environment

For a new machine:

```powershell
conda env create -f environment.yml
conda activate stock-factor
```

## Update Environment

If the environment already exists:

```powershell
conda env update -f environment.yml --prune
conda activate stock-factor
```

## Run Project Commands

After activation:

```powershell
python -m src.run_data_pipeline --config config.yaml --sample-data
python -m src.run_feature_pipeline --config config.yaml
python -m src.run_model_pipeline --config config.yaml
python -m src.run_backtest_pipeline --config config.yaml
python -m src.run_report_pipeline --config config.yaml
python -m src.run_frontend_pipeline --config config.yaml
python -m src.serve_dashboard --config config.yaml
python -m src.cli_summary --config config.yaml
python -m pytest -q
```

The same sample-data workflow can be run in one command:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
```

For real Yahoo Finance data:

```powershell
python -m src.run_full_pipeline --config config.yaml --force-download
```

If Yahoo Finance is rate-limited and a Stooq API key is available:

```powershell
$env:STOOQ_API_KEY="your_api_key"
python -m src.run_full_pipeline --config config.yaml --data-source stooq --force-download
```

Without activation, commands can also be run through conda:

```powershell
conda run -n stock-factor python -m src.run_data_pipeline --config config.yaml --sample-data
conda run -n stock-factor python -m src.run_feature_pipeline --config config.yaml
conda run -n stock-factor python -m src.run_model_pipeline --config config.yaml
conda run -n stock-factor python -m src.run_backtest_pipeline --config config.yaml
conda run -n stock-factor python -m src.run_report_pipeline --config config.yaml
conda run -n stock-factor python -m src.run_frontend_pipeline --config config.yaml
conda run -n stock-factor python -m src.cli_summary --config config.yaml
conda run -n stock-factor python -m src.run_full_pipeline --config config.yaml --sample-data
conda run -n stock-factor python -m pytest -q
```

## Notes

- Use `--sample-data` for stable local development.
- Use the normal data pipeline without `--sample-data` when downloading real Yahoo Finance data.
- Real Yahoo Finance downloads may fail temporarily because of network restrictions or API rate limits.
- Generated files under `data/raw/`, `data/processed/`, `data/features/`, and `reports/` are ignored by git.
