# Resume and Interview Notes

## 1. Resume Positioning

This project should be positioned as a quantitative research and financial machine learning project.

Recommended Chinese project title:

```text
多因子股票收益预测与策略回测系统
```

Recommended English project title:

```text
Multi-Factor Stock Return Prediction and Backtesting System
```

Suitable target roles:

- 银行金融科技岗
- 银行数据分析岗
- 证券 / 基金量化研究助理
- 金融数据科学岗
- 风险建模 / 市场风险分析岗
- Python 数据分析岗

## 2. Core Resume Bullet

Chinese version:

```text
构建多因子股票收益预测与回测系统，基于 Yahoo Finance 日频行情数据构造动量、波动率、成交量、均线偏离度等量价因子，使用 Ridge Regression、Random Forest、LightGBM 等模型预测未来收益，并基于 Top-N 选股策略进行组合回测，通过 RankIC、年化收益、Sharpe Ratio、最大回撤、超额收益等指标评估模型信号质量与策略稳定性。
```

English version:

```text
Built an end-to-end multi-factor stock return prediction and backtesting system using daily market data, engineered momentum, volatility, volume, and moving-average deviation factors, trained Ridge Regression, Random Forest, and LightGBM models to predict forward returns, and evaluated Top-N portfolio strategies using RankIC, annualized return, Sharpe ratio, maximum drawdown, and benchmark excess return.
```

## 3. Stronger Resume Version After Results Are Available

After the project produces real metrics, replace placeholders with actual numbers:

```text
在 2015-2025 年美股大盘股样本上完成多因子收益预测实验，LightGBM 模型在测试集取得 RankIC 均值 X.XX，Top-N 策略年化收益 X.XX%，Sharpe Ratio X.XX，最大回撤 X.XX%，相较 SPY 基准实现 X.XX% 超额收益。
```

Do not invent metrics. Only use this version after the backtest results are generated.

Important:

```text
Do not use sample-data metrics in a resume. Sample data is only for validating the engineering workflow.
```

Before real Yahoo Finance metrics are available, use this safer version:

```text
构建多因子股票收益预测与回测系统，实现从行情数据获取、因子工程、收益标签生成、模型训练、股票排序、Top-N 组合回测到 HTML 研究报告生成的完整流程；支持 Ridge、Random Forest、LightGBM 模型对比，并通过 MSE、MAE、RankIC、年化收益、Sharpe Ratio、最大回撤、Calmar Ratio 和超额收益等指标评估信号质量与策略表现。
```

## 4. Two-Minute Interview Explanation

Recommended answer:

```text
这个项目的目标不是简单预测某只股票涨跌，而是搭建一个完整的量化研究流程。我先用 yfinance 获取多只股票的日频行情数据，然后做数据清洗和复权收益计算。接着从价格和成交量里构造动量、波动率、成交量变化、均线偏离度等多因子特征，并用未来 5 日收益率作为预测标签。

建模部分我没有直接上复杂深度学习，而是先用 Ridge、Random Forest 和 LightGBM 做基线比较，重点看模型的横截面排序能力，所以除了 MSE 之外还会看 RankIC。最后我把模型预测结果转化成 Top-N 选股组合，按周或按月调仓，加入交易成本，并和 SPY 基准比较年化收益、Sharpe、最大回撤和超额收益。

这个项目重点体现的是从金融数据、因子工程、机器学习预测到策略回测和风险评估的完整闭环。
```

## 5. Interview Questions and Talking Points

### Q1: 为什么不用随机划分训练集和测试集？

Stock data is time-dependent. Random splitting can leak future market information into training. The project uses chronological train, validation, and test splits to better simulate real investment research.

### Q2: 为什么不能只看预测误差？

In finance, low prediction error does not always create a profitable strategy. The ranking of stocks is often more important than point prediction accuracy. Therefore, the project evaluates RankIC and backtest performance in addition to MSE or MAE.

### Q3: RankIC 是什么？

RankIC measures the Spearman correlation between predicted return ranking and actual future return ranking on each date. A positive average RankIC means the model has some ability to rank future winners above future losers.

### Q4: 这个项目如何避免未来函数？

All factors are constructed using data available on or before date `t`. Future returns are shifted forward and used only as labels. The train-test split is also time-based.

### Q5: 为什么要加入交易成本？

Without transaction cost, a high-turnover strategy may look unrealistically profitable. The project subtracts cost based on portfolio turnover at each rebalance.

### Q6: 为什么选择 LightGBM？

LightGBM performs well on structured tabular data, handles nonlinear relationships, trains efficiently, and provides feature importance. It is a strong baseline for factor-based prediction.

## 6. Project Highlights to Emphasize

- End-to-end financial machine learning workflow.
- Clear separation between prediction evaluation and strategy evaluation.
- Time-based validation to reduce leakage.
- Factor engineering based on financial intuition.
- Model comparison instead of relying on one model.
- Backtesting with transaction costs.
- Finance-native metrics such as RankIC, Sharpe ratio, maximum drawdown, and excess return.

## 7. Limitations to Acknowledge

Being honest about limitations makes the project more credible.

Possible limitations:

- The MVP may use current stock constituents, which can introduce survivorship bias.
- Yahoo Finance data is convenient but not institutional-grade.
- The first backtester uses simplified close-to-close execution.
- Market impact is not modeled.
- Factor set is based mainly on price and volume, not fundamentals or alternative data.

## 8. Future Extensions

Good extension directions:

- Add fundamental factors such as valuation, profitability, and growth.
- Use Qlib for a more professional quant research workflow.
- Use vectorbt for large-scale parameter experiments.
- Add sector-neutral ranking.
- Add risk constraints and position limits.
- Add LSTM or Transformer only after baseline models are stable.
- Add walk-forward validation.
- Add model explainability through feature importance and SHAP.
