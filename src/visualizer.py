from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from .paths import ensure_parent_dir, resolve_project_path


@dataclass(frozen=True)
class ReportConfig:
    output_path: str
    nav_chart_path: str
    drawdown_chart_path: str
    model_metrics_chart_path: str
    backtest_metrics_chart_path: str


def build_report_config(raw_config: dict[str, Any]) -> ReportConfig:
    """Build typed report configuration from the raw YAML mapping."""
    report = raw_config.get("report", {})
    if not isinstance(report, dict):
        raise ValueError("Configuration field 'report' must be a mapping.")

    return ReportConfig(
        output_path=str(report.get("output_path", "reports/research_report.html")),
        nav_chart_path=str(report.get("nav_chart_path", "reports/nav_curve.png")),
        drawdown_chart_path=str(report.get("drawdown_chart_path", "reports/drawdown_curve.png")),
        model_metrics_chart_path=str(report.get("model_metrics_chart_path", "reports/model_metrics.png")),
        backtest_metrics_chart_path=str(report.get("backtest_metrics_chart_path", "reports/backtest_metrics.png")),
    )


def drawdown_series(nav: pd.Series) -> pd.Series:
    """Calculate a drawdown series from NAV."""
    return nav / nav.cummax() - 1


def plot_nav_curve(portfolio: pd.DataFrame, output_path: str | Path) -> Path:
    """Plot normalized strategy and benchmark NAV curves."""
    required = {"date", "model", "strategy_nav", "benchmark_nav"}
    _validate_columns(portfolio, required, "portfolio")

    output = ensure_parent_dir(output_path)
    data = portfolio.copy()
    data["date"] = pd.to_datetime(data["date"])

    fig, axis = plt.subplots(figsize=(11, 6))
    for model_name, group in data.groupby("model", sort=True):
        group = group.sort_values("date")
        normalized_nav = group["strategy_nav"] / group["strategy_nav"].iloc[0]
        axis.plot(group["date"], normalized_nav, label=f"{model_name} strategy", linewidth=1.8)

    benchmark = data.sort_values("date").drop_duplicates("date")
    normalized_benchmark = benchmark["benchmark_nav"] / benchmark["benchmark_nav"].iloc[0]
    axis.plot(
        benchmark["date"],
        normalized_benchmark,
        label="benchmark",
        linewidth=2.2,
        linestyle="--",
        color="#222222",
    )

    axis.set_title("Normalized Strategy NAV vs Benchmark")
    axis.set_xlabel("Date")
    axis.set_ylabel("Normalized NAV")
    axis.grid(alpha=0.25)
    axis.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def plot_drawdown_curve(portfolio: pd.DataFrame, output_path: str | Path) -> Path:
    """Plot strategy and benchmark drawdown curves."""
    required = {"date", "model", "strategy_nav", "benchmark_nav"}
    _validate_columns(portfolio, required, "portfolio")

    output = ensure_parent_dir(output_path)
    data = portfolio.copy()
    data["date"] = pd.to_datetime(data["date"])

    fig, axis = plt.subplots(figsize=(11, 6))
    for model_name, group in data.groupby("model", sort=True):
        group = group.sort_values("date")
        axis.plot(group["date"], drawdown_series(group["strategy_nav"]), label=f"{model_name} strategy", linewidth=1.8)

    benchmark = data.sort_values("date").drop_duplicates("date")
    axis.plot(
        benchmark["date"],
        drawdown_series(benchmark["benchmark_nav"]),
        label="benchmark",
        linewidth=2.2,
        linestyle="--",
        color="#222222",
    )

    axis.set_title("Drawdown Curve")
    axis.set_xlabel("Date")
    axis.set_ylabel("Drawdown")
    axis.grid(alpha=0.25)
    axis.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def plot_model_metrics(model_metrics: pd.DataFrame, output_path: str | Path) -> Path:
    """Plot model prediction quality metrics."""
    required = {"model", "rank_ic_mean", "mae"}
    _validate_columns(model_metrics, required, "model_metrics")

    output = ensure_parent_dir(output_path)
    data = model_metrics.sort_values("rank_ic_mean", ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(data["model"], data["rank_ic_mean"], color="#2f6f9f")
    axes[0].axhline(0, color="#222222", linewidth=0.8)
    axes[0].set_title("RankIC Mean")
    axes[0].set_ylabel("RankIC")
    axes[0].grid(axis="y", alpha=0.25)

    mae_data = model_metrics.sort_values("mae", ascending=True)
    axes[1].bar(mae_data["model"], mae_data["mae"], color="#7c5c2e")
    axes[1].set_title("MAE")
    axes[1].set_ylabel("Mean Absolute Error")
    axes[1].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def plot_backtest_metrics(backtest_metrics: pd.DataFrame, output_path: str | Path) -> Path:
    """Plot key backtest metrics."""
    required = {"model", "sharpe_ratio", "max_drawdown", "cumulative_return"}
    _validate_columns(backtest_metrics, required, "backtest_metrics")

    output = ensure_parent_dir(output_path)
    data = backtest_metrics.sort_values("sharpe_ratio", ascending=False)

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    axes[0].bar(data["model"], data["sharpe_ratio"], color="#2f6f9f")
    axes[0].set_title("Sharpe Ratio")
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].bar(data["model"], data["cumulative_return"], color="#4c7f3b")
    axes[1].axhline(0, color="#222222", linewidth=0.8)
    axes[1].set_title("Cumulative Return")
    axes[1].grid(axis="y", alpha=0.25)

    axes[2].bar(data["model"], data["max_drawdown"], color="#a04444")
    axes[2].axhline(0, color="#222222", linewidth=0.8)
    axes[2].set_title("Max Drawdown")
    axes[2].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)
    return output


def generate_html_report(
    model_metrics: pd.DataFrame,
    backtest_metrics: pd.DataFrame,
    output_path: str | Path,
    chart_paths: dict[str, str | Path],
    raw_config: dict[str, Any],
) -> Path:
    """Generate a compact HTML research report."""
    output = ensure_parent_dir(output_path)
    best_rank_ic = model_metrics.sort_values("rank_ic_mean", ascending=False).iloc[0]
    best_sharpe = backtest_metrics.sort_values("sharpe_ratio", ascending=False).iloc[0]
    backtest = raw_config.get("backtest", {})
    data_config = raw_config.get("data", {})

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Multi-Factor Stock Return Prediction Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; color: #1f2933; line-height: 1.45; }}
    h1, h2 {{ color: #102a43; }}
    .note {{ background: #f3f6f8; border-left: 4px solid #2f6f9f; padding: 12px 16px; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
    .card {{ border: 1px solid #d9e2ec; border-radius: 6px; padding: 14px 16px; }}
    img {{ max-width: 100%; border: 1px solid #d9e2ec; border-radius: 6px; }}
    table {{ border-collapse: collapse; width: 100%; margin: 12px 0 24px; font-size: 14px; }}
    th, td {{ border: 1px solid #d9e2ec; padding: 8px 10px; text-align: right; }}
    th:first-child, td:first-child {{ text-align: left; }}
    th {{ background: #f3f6f8; }}
    code {{ background: #f3f6f8; padding: 2px 4px; border-radius: 4px; }}
  </style>
</head>
<body>
  <h1>Multi-Factor Stock Return Prediction and Backtesting Report</h1>
  <p class="note">This report reflects the currently saved pipeline outputs. If generated with sample data, use it for workflow validation only, not as a real market conclusion.</p>

  <h2>Executive Summary</h2>
  <div class="grid">
    <div class="card">
      <strong>Best RankIC model</strong><br>
      {escape(str(best_rank_ic["model"]))}: {best_rank_ic["rank_ic_mean"]:.4f}
    </div>
    <div class="card">
      <strong>Best Sharpe model</strong><br>
      {escape(str(best_sharpe["model"]))}: {best_sharpe["sharpe_ratio"]:.4f}
    </div>
  </div>

  <h2>Backtest Assumptions</h2>
  <ul>
    <li>Benchmark: <code>{escape(str(data_config.get("benchmark", "")))}</code></li>
    <li>Top-N: <code>{escape(str(backtest.get("top_n", "")))}</code></li>
    <li>Rebalance frequency: <code>{escape(str(backtest.get("rebalance_frequency", "")))}</code></li>
    <li>Transaction cost: <code>{escape(str(backtest.get("transaction_cost", "")))}</code></li>
    <li>Initial capital: <code>{escape(str(backtest.get("initial_capital", "")))}</code></li>
  </ul>

  <h2>Charts</h2>
  <h3>Strategy NAV</h3>
  <img src="{_relative_chart_path(output, chart_paths["nav"])}" alt="Strategy NAV chart">
  <h3>Drawdown</h3>
  <img src="{_relative_chart_path(output, chart_paths["drawdown"])}" alt="Drawdown chart">
  <h3>Model Prediction Metrics</h3>
  <img src="{_relative_chart_path(output, chart_paths["model_metrics"])}" alt="Model metrics chart">
  <h3>Backtest Metrics</h3>
  <img src="{_relative_chart_path(output, chart_paths["backtest_metrics"])}" alt="Backtest metrics chart">

  <h2>Model Metrics</h2>
  {_table_html(model_metrics)}

  <h2>Backtest Metrics</h2>
  {_table_html(backtest_metrics)}

  <h2>Limitations</h2>
  <ul>
    <li>Yahoo Finance data is convenient for demos but not institutional-grade.</li>
    <li>The current backtest uses simplified close-to-close execution.</li>
    <li>Sample-data results are only a pipeline smoke test.</li>
    <li>Real resume metrics should be regenerated from real market data.</li>
  </ul>
</body>
</html>
"""
    output.write_text(html, encoding="utf-8")
    return output


def _table_html(data: pd.DataFrame) -> str:
    return data.to_html(index=False, border=0, float_format=lambda value: f"{value:.4f}")


def _relative_chart_path(output_path: Path, chart_path: str | Path) -> str:
    resolved_chart = resolve_project_path(chart_path)
    return escape(Path(resolved_chart).relative_to(output_path.parent).as_posix())


def _validate_columns(data: pd.DataFrame, required: set[str], name: str) -> None:
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"{name} is missing required columns: {missing}")
