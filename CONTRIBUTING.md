# Contributing

Thanks for your interest in improving this project.

## Development Setup

```powershell
conda env create -f environment.yml
conda activate stock-factor
python -m pytest
```

## Local Workflow

Run a deterministic workflow:

```powershell
python -m src.run_full_pipeline --config config.yaml --sample-data
python -m src.serve_dashboard --config config.yaml
```

## Guidelines

- Keep data, generated reports, and API keys out of git.
- Add or update tests for changes in data processing, model training, metrics, or backtesting.
- Avoid adding heavy dependencies unless they materially improve the project.
- Document finance assumptions clearly.

