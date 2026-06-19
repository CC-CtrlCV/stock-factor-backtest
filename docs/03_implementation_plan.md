# Implementation Plan

## Phase 0: Project Definition

Goal: Turn the idea into a clear finance-oriented project.

Deliverables:

- Product requirements document.
- Technical design document.
- Implementation roadmap.
- Initial repository structure.

Current status: completed.

## Phase 1: Project Skeleton

Goal: Create a runnable Python project structure.

Tasks:

- Add `requirements.txt`.
- Add `config.yaml`.
- Add source files under `src/`.
- Add notebook placeholders.
- Add basic logging and path utilities if needed.

Expected output:

- The repository has a clean structure and can be installed or run locally.

Current status: completed.

Implemented:

- `requirements.txt`
- `config.yaml`
- Initial `src/` Python package
- Data pipeline command entry
- Basic tests

## Phase 2: Data Pipeline

Goal: Build the data acquisition and preprocessing layer.

Tasks:

- Implement `data_loader.py`.
- Download OHLCV data from `yfinance`.
- Save raw data under `data/raw/`.
- Implement data cleaning in `preprocessing.py`.
- Produce processed panel data under `data/processed/`.

Acceptance criteria:

- Given a list of tickers and a date range, the system can produce a clean daily panel dataset.
- Missing and duplicated rows are handled.
- Adjusted returns are calculated correctly.

Current status: partially completed.

Implemented:

- `src/data_loader.py`
- `src/preprocessing.py`
- `src/sample_data.py`
- `python -m src.run_data_pipeline`
- Offline sample data mode for repeatable local validation

Remaining:

- Run and save a real Yahoo Finance dataset once the external API is not rate-limited.
- Add richer data quality summary output.
- Add optional retry/backoff behavior for external data downloads.

## Phase 3: Factor and Label Pipeline

Goal: Generate model-ready features and labels.

Tasks:

- Implement momentum factors.
- Implement volatility factors.
- Implement moving-average deviation factors.
- Implement volume factors.
- Implement future return labels.
- Save feature dataset under `data/features/`.

Acceptance criteria:

- Each row contains `date`, `ticker`, factor columns, and label columns.
- Feature construction uses only historical information.
- Label shifting is correct.

Current status: completed for MVP.

Implemented:

- `src/factor_engine.py`
- `src/label_builder.py`
- `src/run_feature_pipeline.py`
- Momentum factors
- Volatility factors
- Moving-average deviation factors
- Volume change factors
- Future return labels
- Cross-sectional excess return labels
- Median-outperformance labels
- Unit tests for factor and label behavior

## Phase 4: Model Training

Goal: Train baseline models and compare prediction quality.

Tasks:

- Implement time-based train, validation, and test split.
- Train Ridge Regression.
- Train Random Forest.
- Train LightGBM.
- Generate out-of-sample predictions.
- Calculate MSE, MAE, directional accuracy, and RankIC.

Acceptance criteria:

- At least three models can be trained from the same feature dataset.
- Prediction results include `date`, `ticker`, actual return, and predicted return.
- Model comparison table is generated.

Current status: completed for MVP.

Implemented:

- `src/model_trainer.py`
- `src/metrics.py`
- `src/run_model_pipeline.py`
- Time-based train, validation, and test split
- Ridge Regression
- Random Forest
- LightGBM
- MSE
- MAE
- Directional accuracy
- RankIC mean, standard deviation, and information ratio
- Prediction output under `data/features/model_predictions.csv`
- Model metrics output under `reports/model_metrics.csv`
- Unit tests for time split, model prediction, and RankIC

## Phase 5: Backtesting

Goal: Convert predictions into a tradable portfolio strategy.

Tasks:

- Rank stocks by predicted return on each rebalance date.
- Select Top-N stocks.
- Generate equal weights.
- Simulate close-to-close portfolio returns.
- Add transaction cost based on turnover.
- Compare against benchmark.

Acceptance criteria:

- Strategy daily returns and NAV are generated.
- Benchmark NAV is generated.
- Transaction cost is included.
- Backtest assumptions are visible in the report.

Current status: completed for MVP.

Implemented:

- `src/backtester.py`
- `src/run_backtest_pipeline.py`
- Top-N equal-weight portfolio construction
- Weekly or daily rebalance support based on available signal dates
- Close-to-close holding-period simulation
- Transaction cost based on turnover
- Benchmark comparison
- Strategy NAV and benchmark NAV output under `reports/backtest_nav.csv`
- Backtest metrics output under `reports/backtest_metrics.csv`
- Cumulative return
- Annualized return
- Annualized volatility
- Sharpe ratio
- Maximum drawdown
- Calmar ratio
- Win rate
- Benchmark excess return
- Unit tests for portfolio weights, turnover, signal timing, and backtest metrics

## Phase 6: Risk Metrics and Visualization

Goal: Make the project readable for finance interviews.

Tasks:

- Implement annualized return.
- Implement annualized volatility.
- Implement Sharpe ratio.
- Implement maximum drawdown.
- Implement Calmar ratio.
- Implement win rate.
- Plot NAV curve.
- Plot drawdown curve.
- Plot model comparison table.
- Plot RankIC curve.

Acceptance criteria:

- A final report can explain strategy performance and risk.
- Charts are clear enough to be used in a README or interview presentation.

Current status: completed for MVP.

Implemented:

- `src/visualizer.py`
- `src/run_report_pipeline.py`
- Normalized strategy NAV chart
- Drawdown chart
- Model prediction metrics chart
- Backtest metrics chart
- Compact HTML research report under `reports/research_report.html`
- Unit tests for drawdown calculation, chart generation, and HTML report generation

## Phase 7: Project Packaging

Goal: Turn the system into a polished resume project.

Tasks:

- Complete README usage instructions.
- Add example result screenshots.
- Add a final research report.
- Add interview explanation notes.
- Add known limitations and future improvements.

Acceptance criteria:

- A reviewer can understand the project in five minutes.
- The full pipeline can be run from configuration.
- The project has a clear resume bullet and interview narrative.

Current status: completed for MVP.

Implemented:

- `src/run_full_pipeline.py`
- One-command sample-data pipeline
- One-command Yahoo Finance pipeline
- Real-data retry path with `--force-download`
- Project-local yfinance cache directory
- Batched yfinance downloads with single-ticker fallback
- Optional Stooq data source with `STOOQ_API_KEY`
- Delivery notes under `docs/06_project_delivery.md`
- Resume-safe wording before real metrics are available
- Interview narrative and known limitations

## Recommended First Development Order

1. Create `requirements.txt` and `config.yaml`.
2. Implement data download and preprocessing.
3. Implement factor and label generation.
4. Train one baseline model first.
5. Add LightGBM after the pipeline works.
6. Build the simple backtester.
7. Add metrics and charts.
8. Polish README and final report.

## Milestone Definition

### Milestone 1: Data Ready

The system can download and clean market data.

### Milestone 2: Features Ready

The system can generate factor and label datasets.

### Milestone 3: Model Ready

The system can train models and produce predictions.

### Milestone 4: Backtest Ready

The system can generate strategy NAV and risk metrics.

### Milestone 5: Resume Ready

The project has charts, report, README, and polished resume wording.

Current status: completed for MVP. Real-data metrics should be regenerated once Yahoo Finance rate limits clear.
