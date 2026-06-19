from __future__ import annotations

import argparse

import pandas as pd

from .backtester import build_backtest_config
from .config import load_config
from .model_trainer import build_model_config
from .paths import resolve_project_path
from .visualizer import (
    build_report_config,
    generate_html_report,
    plot_backtest_metrics,
    plot_drawdown_curve,
    plot_model_metrics,
    plot_nav_curve,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate visualization charts and HTML research report.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML configuration file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    model_config = build_model_config(config.raw)
    backtest_config = build_backtest_config(config.raw)
    report_config = build_report_config(config.raw)

    model_metrics = pd.read_csv(resolve_project_path(model_config.metrics_path))
    backtest_metrics = pd.read_csv(resolve_project_path(backtest_config.metrics_path))
    portfolio = pd.read_csv(resolve_project_path(backtest_config.portfolio_path), parse_dates=["date"])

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

    print(f"NAV chart: {nav_chart}")
    print(f"Drawdown chart: {drawdown_chart}")
    print(f"Model metrics chart: {model_chart}")
    print(f"Backtest metrics chart: {backtest_chart}")
    print(f"HTML report: {report_path}")


if __name__ == "__main__":
    main()

