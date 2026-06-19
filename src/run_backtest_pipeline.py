from __future__ import annotations

import argparse

import pandas as pd

from .backtester import backtest_all_models, build_backtest_config
from .config import load_config
from .metrics import evaluate_backtest
from .paths import ensure_parent_dir, resolve_project_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Top-N portfolio backtests from model predictions.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML configuration file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    backtest_config = build_backtest_config(config.raw)
    model_config = config.raw.get("model", {})

    prediction_path = resolve_project_path(model_config.get("prediction_path", "data/features/model_predictions.csv"))
    processed_path = resolve_project_path(config.data.processed_path)

    predictions = pd.read_csv(prediction_path, parse_dates=["date"])
    market_data = pd.read_csv(processed_path, parse_dates=["date"])

    portfolio = backtest_all_models(
        predictions=predictions,
        market_data=market_data,
        benchmark=config.data.benchmark,
        config=backtest_config,
    )

    portfolio_path = ensure_parent_dir(backtest_config.portfolio_path)
    portfolio.to_csv(portfolio_path, index=False)

    metric_rows = []
    for model_name, model_portfolio in portfolio.groupby("model", sort=True):
        row = evaluate_backtest(model_portfolio)
        row["model"] = model_name
        metric_rows.append(row)

    metrics = pd.DataFrame(metric_rows)
    metric_columns = [
        "model",
        "cumulative_return",
        "benchmark_cumulative_return",
        "excess_cumulative_return",
        "annualized_return",
        "annualized_volatility",
        "sharpe_ratio",
        "max_drawdown",
        "calmar_ratio",
        "win_rate",
        "benchmark_annualized_return",
        "benchmark_annualized_volatility",
        "benchmark_max_drawdown",
        "average_turnover",
        "total_transaction_cost",
        "backtest_days",
    ]
    metrics = metrics[metric_columns].sort_values("sharpe_ratio", ascending=False)

    metrics_path = ensure_parent_dir(backtest_config.metrics_path)
    metrics.to_csv(metrics_path, index=False)

    print(f"Portfolio rows: {len(portfolio):,}")
    print(f"Models: {', '.join(sorted(portfolio['model'].unique()))}")
    print(f"Top-N: {backtest_config.top_n}")
    print(f"Rebalance frequency: {backtest_config.rebalance_frequency}")
    print(f"Transaction cost: {backtest_config.transaction_cost}")
    print(f"Portfolio saved to: {portfolio_path}")
    print(f"Metrics saved to: {metrics_path}")
    print(metrics.to_string(index=False))


if __name__ == "__main__":
    main()

