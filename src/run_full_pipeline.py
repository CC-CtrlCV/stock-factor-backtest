from __future__ import annotations

import argparse
from dataclasses import replace

import pandas as pd

from .backtester import backtest_all_models, build_backtest_config
from .config import load_config
from .data_loader import get_market_data, save_market_data
from .factor_engine import build_factor_config, build_factors, drop_missing_factor_rows, get_factor_columns
from .label_builder import add_forward_return_labels, future_return_column
from .metrics import evaluate_backtest, evaluate_predictions
from .model_trainer import build_model_config, split_by_time, train_models
from .paths import ensure_parent_dir
from .preprocessing import clean_market_data
from .sample_data import generate_sample_market_data
from .run_frontend_pipeline import build_frontend_config, generate_dashboard
from .visualizer import (
    build_report_config,
    generate_html_report,
    plot_backtest_metrics,
    plot_drawdown_curve,
    plot_model_metrics,
    plot_nav_curve,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the full research pipeline end to end.")
    parser.add_argument("--config", default="config.yaml", help="Path to YAML configuration file.")
    parser.add_argument("--sample-data", action="store_true", help="Use deterministic sample data.")
    parser.add_argument("--sample-periods", type=int, default=260, help="Business-day rows per ticker for sample data.")
    parser.add_argument("--min-history", type=int, default=60, help="Minimum observations required per ticker.")
    parser.add_argument("--force-download", action="store_true", help="Ignore raw cache for yfinance downloads.")
    parser.add_argument(
        "--data-source",
        choices=["yfinance", "stooq", "local_csv"],
        default=None,
        help="Override the configured market data source.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    data_config = config.data
    if args.data_source:
        data_config = replace(data_config, source=args.data_source)
    if args.force_download:
        data_config = replace(data_config, use_cache=False)

    if args.sample_data:
        raw_data = generate_sample_market_data(
            tickers=data_config.tickers,
            start_date=data_config.start_date,
            periods=args.sample_periods,
        )
        raw_path = save_market_data(raw_data, data_config.raw_path)
        print(f"[1/5] Generated sample raw data: {raw_path}")
    else:
        raw_data = get_market_data(data_config)
        print(f"[1/5] Loaded raw market data rows: {len(raw_data):,}")

    processed_data = clean_market_data(raw_data, min_history=args.min_history)
    processed_path = save_market_data(processed_data, data_config.processed_path)
    print(f"[1/5] Processed data saved: {processed_path}")

    factor_config = build_factor_config(config.raw)
    horizon = int(config.raw.get("label", {}).get("horizon", 5))
    label_column = future_return_column(horizon)
    factor_data = build_factors(processed_data, factor_config)
    labeled_data = add_forward_return_labels(factor_data, horizon)
    factor_columns = get_factor_columns(labeled_data)
    dataset = drop_missing_factor_rows(labeled_data, factor_columns, [label_column])
    feature_path = save_market_data(dataset, data_config.feature_path)
    print(f"[2/5] Feature dataset saved: {feature_path}")

    model_config = build_model_config(config.raw)
    split = split_by_time(
        dataset,
        train_ratio=model_config.train_ratio,
        validation_ratio=model_config.validation_ratio,
    )
    predictions = train_models(
        model_names=model_config.models,
        split=split,
        feature_columns=factor_columns,
        label_column=label_column,
        random_state=model_config.random_state,
    )
    prediction_path = save_market_data(predictions, model_config.prediction_path)
    model_metrics = _evaluate_models(predictions)
    model_metrics_path = ensure_parent_dir(model_config.metrics_path)
    model_metrics.to_csv(model_metrics_path, index=False)
    print(f"[3/5] Predictions saved: {prediction_path}")
    print(f"[3/5] Model metrics saved: {model_metrics_path}")

    backtest_config = build_backtest_config(config.raw)
    portfolio = backtest_all_models(
        predictions=predictions,
        market_data=processed_data,
        benchmark=data_config.benchmark,
        config=backtest_config,
    )
    portfolio_path = ensure_parent_dir(backtest_config.portfolio_path)
    portfolio.to_csv(portfolio_path, index=False)
    backtest_metrics = _evaluate_backtests(portfolio)
    backtest_metrics_path = ensure_parent_dir(backtest_config.metrics_path)
    backtest_metrics.to_csv(backtest_metrics_path, index=False)
    print(f"[4/5] Backtest NAV saved: {portfolio_path}")
    print(f"[4/5] Backtest metrics saved: {backtest_metrics_path}")

    report_config = build_report_config(config.raw)
    nav_chart = plot_nav_curve(portfolio, report_config.nav_chart_path)
    drawdown_chart = plot_drawdown_curve(portfolio, report_config.drawdown_chart_path)
    model_chart = plot_model_metrics(model_metrics, report_config.model_metrics_chart_path)
    backtest_chart = plot_backtest_metrics(backtest_metrics, report_config.backtest_metrics_chart_path)
    report_path = generate_html_report(
        model_metrics=model_metrics,
        backtest_metrics=backtest_metrics,
        output_path=report_config.output_path,
        chart_paths={
            "nav": nav_chart,
            "drawdown": drawdown_chart,
            "model_metrics": model_chart,
            "backtest_metrics": backtest_chart,
        },
        raw_config=config.raw,
    )
    print(f"[5/5] HTML report saved: {report_path}")
    frontend_config = build_frontend_config(config.raw)
    dashboard_path = generate_dashboard(
        model_metrics=model_metrics,
        backtest_metrics=backtest_metrics,
        portfolio=portfolio,
        output_path=frontend_config.output_path,
        report_config=report_config,
        raw_config=config.raw,
    )
    print(f"[5/5] Frontend dashboard saved: {dashboard_path}")
    print("Full pipeline completed.")


def _evaluate_models(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model_name, model_predictions in predictions.groupby("model", sort=True):
        row = evaluate_predictions(model_predictions)
        row["model"] = model_name
        rows.append(row)

    columns = [
        "model",
        "mse",
        "mae",
        "directional_accuracy",
        "rank_ic_mean",
        "rank_ic_std",
        "rank_ic_ir",
        "rank_ic_count",
        "prediction_count",
    ]
    return pd.DataFrame(rows)[columns].sort_values("rank_ic_mean", ascending=False)


def _evaluate_backtests(portfolio: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model_name, model_portfolio in portfolio.groupby("model", sort=True):
        row = evaluate_backtest(model_portfolio)
        row["model"] = model_name
        rows.append(row)

    columns = [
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
    return pd.DataFrame(rows)[columns].sort_values("sharpe_ratio", ascending=False)


if __name__ == "__main__":
    main()
