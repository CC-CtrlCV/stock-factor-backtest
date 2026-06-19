from __future__ import annotations

import argparse
from pathlib import Path

from .dashboard_data import dashboard_summary, load_dashboard_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print terminal summary for generated research artifacts.")
    parser.add_argument("--config", default="config.yaml", help="Path to YAML configuration file.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = load_dashboard_data(args.config)
    summary = dashboard_summary(data)

    print("Multi-Factor Stock Research Summary")
    print("=" * 42)
    print(f"Backtest period      : {summary['start_date']} to {summary['end_date']}")
    print(f"Benchmark            : {summary['benchmark']}")
    print(f"Top-N / Rebalance    : {summary['top_n']} / {summary['rebalance_frequency']}")
    print(f"Transaction cost     : {summary['transaction_cost']:.4f}")
    print(f"Models               : {', '.join(summary['models'])}")
    print()
    print("Best Backtest Model")
    print("-" * 42)
    print(f"Model                : {summary['best_sharpe_model']}")
    print(f"Sharpe ratio         : {summary['best_sharpe']:.4f}")
    print(f"Cumulative return    : {_pct(summary['best_model_cumulative_return'])}")
    print(f"Max drawdown         : {_pct(summary['best_model_max_drawdown'])}")
    print(f"Benchmark return     : {_pct(summary['benchmark_cumulative_return'])}")
    print()
    print("Best Signal Model")
    print("-" * 42)
    print(f"Model                : {summary['best_rank_ic_model']}")
    print(f"RankIC mean          : {summary['best_rank_ic']:.4f}")
    print()
    print("Artifacts")
    print("-" * 42)
    for name, path in data.paths.items():
        print(f"{name:<22}: {Path(path)}")


def _pct(value: float) -> str:
    return f"{value * 100:.2f}%"


if __name__ == "__main__":
    main()

