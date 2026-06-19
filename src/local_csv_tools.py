from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from .config import load_config
from .paths import resolve_project_path


DEFAULT_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "JPM", "XOM", "UNH", "SPY"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect and generate local CSV configuration files.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="Check local CSV files referenced by a config.")
    check.add_argument("--config", default="config_local_multi.yaml", help="Config file to inspect.")

    generate = subparsers.add_parser("generate-config", help="Generate a local_csv config from ticker symbols.")
    generate.add_argument("--output", default="config_local_multi.yaml", help="Output YAML config path.")
    generate.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS, help="Ticker symbols to include.")
    generate.add_argument("--benchmark", default="SPY", help="Benchmark ticker.")
    generate.add_argument("--start-date", default="2015-01-01", help="Backtest start date.")
    generate.add_argument("--end-date", default="2025-12-31", help="Backtest end date.")

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command == "check":
        check_local_csv_files(args.config)
    elif args.command == "generate-config":
        generate_local_config(
            output=args.output,
            tickers=args.tickers,
            benchmark=args.benchmark,
            start_date=args.start_date,
            end_date=args.end_date,
        )


def check_local_csv_files(config_path: str | Path) -> None:
    config = load_config(config_path)
    local_files = config.data.local_files or {}

    print(f"Config: {config_path}")
    print(f"Data source: {config.data.source}")
    print(f"Tickers: {', '.join(config.data.tickers)}")
    print()

    missing: list[str] = []
    present: list[str] = []
    for ticker in config.data.tickers:
        path_text = local_files.get(ticker)
        if not path_text:
            missing.append(f"{ticker}: not configured")
            continue

        path = resolve_project_path(path_text)
        if path.exists():
            present.append(f"{ticker}: {path}")
        else:
            missing.append(f"{ticker}: {path}")

    print("Present files:")
    for line in present:
        print(f"  OK  {line}")

    print()
    print("Missing files:")
    if missing:
        for line in missing:
            print(f"  NO  {line}")
        print()
        print("Download missing Stooq CSV files and place them in data/ with names like msft_us_d.csv.")
    else:
        print("  None. Local CSV config is ready.")


def generate_local_config(
    output: str | Path,
    tickers: list[str],
    benchmark: str,
    start_date: str,
    end_date: str,
) -> Path:
    normalized_tickers = [ticker.upper() for ticker in tickers]
    benchmark = benchmark.upper()
    if benchmark not in normalized_tickers:
        normalized_tickers.append(benchmark)

    config = {
        "data": {
            "source": "local_csv",
            "tickers": normalized_tickers,
            "benchmark": benchmark,
            "start_date": start_date,
            "end_date": end_date,
            "raw_path": "data/raw/market_data.csv",
            "processed_path": "data/processed/market_data.csv",
            "feature_path": "data/features/factor_dataset.csv",
            "local_files": {
                ticker: f"data/{ticker.lower()}_us_d.csv" for ticker in normalized_tickers
            },
            "use_cache": False,
        },
        "features": {
            "momentum_windows": [5, 10, 20],
            "volatility_windows": [10, 20],
            "moving_average_windows": [5, 20],
            "volume_windows": [5, 20],
        },
        "label": {"horizon": 5},
        "model": {
            "models": ["ridge", "random_forest", "lightgbm"],
            "train_ratio": 0.6,
            "validation_ratio": 0.2,
            "random_state": 42,
            "prediction_path": "data/features/model_predictions.csv",
            "metrics_path": "reports/model_metrics.csv",
        },
        "backtest": {
            "top_n": min(5, len(normalized_tickers)),
            "rebalance_frequency": "W",
            "transaction_cost": 0.001,
            "initial_capital": 1_000_000,
            "portfolio_path": "reports/backtest_nav.csv",
            "metrics_path": "reports/backtest_metrics.csv",
        },
        "report": {
            "output_path": "reports/research_report.html",
            "nav_chart_path": "reports/nav_curve.png",
            "drawdown_chart_path": "reports/drawdown_curve.png",
            "model_metrics_chart_path": "reports/model_metrics.png",
            "backtest_metrics_chart_path": "reports/backtest_metrics.png",
        },
        "frontend": {"output_path": "frontend/index.html"},
    }

    output_path = resolve_project_path(output)
    output_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    print(f"Generated local CSV config: {output_path}")
    return output_path


if __name__ == "__main__":
    main()

