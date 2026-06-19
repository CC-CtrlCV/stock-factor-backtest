# Project Delivery Notes

## 1. Delivery Status

The MVP is complete.

Implemented workflow:

```text
Data loading
-> Data preprocessing
-> Factor engineering
-> Forward return label generation
-> Model training
-> Prediction evaluation
-> Top-N portfolio backtesting
-> Risk metric calculation
-> Chart and HTML report generation
```

## 2. Main Commands

Run the full pipeline with deterministic sample data:

```powershell
conda activate stock-factor
python -m src.run_full_pipeline --config config.yaml --sample-data
```

Run the full pipeline with Yahoo Finance data:

```powershell
conda activate stock-factor
python -m src.run_full_pipeline --config config.yaml --force-download
```

Run tests:

```powershell
python -m pytest -q
```

## 3. Generated Artifacts

Generated files are ignored by git and can be regenerated.

Expected outputs:

- `data/raw/market_data.csv`
- `data/processed/market_data.csv`
- `data/features/factor_dataset.csv`
- `data/features/model_predictions.csv`
- `reports/model_metrics.csv`
- `reports/backtest_nav.csv`
- `reports/backtest_metrics.csv`
- `reports/nav_curve.png`
- `reports/drawdown_curve.png`
- `reports/model_metrics.png`
- `reports/backtest_metrics.png`
- `reports/research_report.html`
- `frontend/index.html`

## 4. Real Data Run Status

Real Yahoo Finance download was attempted on 2026-05-28.

The first issue was a local yfinance cache database path error. This has been fixed by forcing yfinance to use a project-local cache directory:

```text
data/raw/yfinance_cache/
```

After that fix, Yahoo Finance returned:

```text
YFRateLimitError: Too Many Requests. Rate limited. Try after a while.
```

The downloader has since been upgraded to use batched yfinance requests first, then single-ticker fallback. Yahoo Finance still returned a rate-limit error during the latest retry.

Retry Yahoo Finance later with:

```powershell
python -m src.run_full_pipeline --config config.yaml --force-download
```

Stooq support has also been added as a real-data fallback. Stooq currently requires an API key for CSV downloads:

```text
Get your apikey:
1. Open https://stooq.com/q/d/?s=aapl.us&get_apikey
2. Enter the captcha code.
3. Copy the CSV download link at the bottom of the page.
```

After setting the key:

```powershell
$env:STOOQ_API_KEY="your_api_key"
python -m src.run_full_pipeline --config config.yaml --data-source stooq --force-download
```

Stooq does not provide a separate adjusted close column in this simple CSV endpoint, so the project maps `close` to `adj_close` for Stooq data and documents this as a limitation.

## 5. Resume-Safe Wording

Before real-data metrics are generated, use capability-focused wording:

```text
构建多因子股票收益预测与回测系统，完成从行情数据获取、因子构造、收益标签生成、模型训练、股票排序、Top-N 组合回测到风险收益报告生成的完整流程，支持 Ridge、Random Forest、LightGBM 模型比较，并通过 RankIC、Sharpe Ratio、最大回撤、年化收益和超额收益等指标评估信号质量与策略表现。
```

After real Yahoo Finance data runs successfully, replace this with result-focused wording using actual metrics from `reports/backtest_metrics.csv`.

Do not write sample-data metrics in a resume.

## 6. Interview Narrative

Recommended explanation:

```text
这个项目不是单纯预测某只股票涨跌，而是搭建了一个完整的量化研究闭环。我先获取日频 OHLCV 行情数据，完成清洗、复权收益和成交额计算；然后构造动量、波动率、均线偏离度、成交量变化等多因子特征，并用未来 5 日收益率作为标签。

建模部分用 Ridge、Random Forest 和 LightGBM 做基线对比，评估不仅看 MSE 和 MAE，也重点看 RankIC，因为选股更关心横截面排序能力。最后把预测值转成 Top-N 等权组合，按周调仓，加入交易成本，和 SPY 基准比较净值、Sharpe、最大回撤、Calmar 和超额收益。

这个项目体现的是金融数据处理、机器学习建模、回测逻辑和风险评估的完整工程能力。
```

## 7. Known Limitations

- Yahoo Finance may rate-limit requests.
- The MVP backtest uses simplified close-to-close execution.
- The current factor set focuses on price and volume factors.
- The MVP does not model market impact or liquidity constraints.
- If the stock universe uses current constituents, survivorship bias should be acknowledged.

## 8. Next Improvements

Good future extensions:

- Add walk-forward retraining.
- Add sector-neutral or beta-neutral portfolio construction.
- Add feature importance and SHAP analysis.
- Add fundamental factors.
- Add vectorbt or Qlib integration.
- Add report screenshots to README after real-data results are available.
