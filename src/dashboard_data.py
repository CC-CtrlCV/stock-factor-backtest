from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from .backtester import build_backtest_config
from .config import load_config
from .model_trainer import build_model_config
from .paths import resolve_project_path
from .visualizer import build_report_config


@dataclass(frozen=True)
class DashboardData:
    model_metrics: pd.DataFrame
    backtest_metrics: pd.DataFrame
    portfolio: pd.DataFrame
    paths: dict[str, Path]
    raw_config: dict[str, Any]


def load_dashboard_data(config_path: str | Path = "config.yaml") -> DashboardData:
    """Load all generated artifacts needed by the dashboard and CLI summary."""
    config = load_config(config_path)
    model_config = build_model_config(config.raw)
    backtest_config = build_backtest_config(config.raw)
    report_config = build_report_config(config.raw)

    paths = {
        "model_metrics": resolve_project_path(model_config.metrics_path),
        "backtest_metrics": resolve_project_path(backtest_config.metrics_path),
        "portfolio": resolve_project_path(backtest_config.portfolio_path),
        "research_report": resolve_project_path(report_config.output_path),
        "nav_chart": resolve_project_path(report_config.nav_chart_path),
        "drawdown_chart": resolve_project_path(report_config.drawdown_chart_path),
        "model_metrics_chart": resolve_project_path(report_config.model_metrics_chart_path),
        "backtest_metrics_chart": resolve_project_path(report_config.backtest_metrics_chart_path),
    }

    missing = [str(path) for path in paths.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing generated artifacts. Run the full pipeline first: "
            "python -m src.run_full_pipeline --config config.yaml --sample-data. "
            f"Missing: {missing}"
        )

    return DashboardData(
        model_metrics=pd.read_csv(paths["model_metrics"]),
        backtest_metrics=pd.read_csv(paths["backtest_metrics"]),
        portfolio=pd.read_csv(paths["portfolio"], parse_dates=["date"]),
        paths=paths,
        raw_config=config.raw,
    )


def dashboard_summary(data: DashboardData) -> dict[str, Any]:
    """Build a compact summary suitable for API responses and terminal output."""
    best_sharpe = data.backtest_metrics.sort_values("sharpe_ratio", ascending=False).iloc[0]
    best_rank_ic = data.model_metrics.sort_values("rank_ic_mean", ascending=False).iloc[0]
    portfolio_dates = pd.to_datetime(data.portfolio["date"])
    data_config = data.raw_config.get("data", {})
    backtest_config = data.raw_config.get("backtest", {})

    return {
        "best_sharpe_model": str(best_sharpe["model"]),
        "best_sharpe": float(best_sharpe["sharpe_ratio"]),
        "best_model_cumulative_return": float(best_sharpe["cumulative_return"]),
        "best_model_max_drawdown": float(best_sharpe["max_drawdown"]),
        "benchmark_cumulative_return": float(best_sharpe["benchmark_cumulative_return"]),
        "best_rank_ic_model": str(best_rank_ic["model"]),
        "best_rank_ic": float(best_rank_ic["rank_ic_mean"]),
        "benchmark": str(data_config.get("benchmark", "")),
        "top_n": int(backtest_config.get("top_n", 0)),
        "rebalance_frequency": str(backtest_config.get("rebalance_frequency", "")),
        "transaction_cost": float(backtest_config.get("transaction_cost", 0.0)),
        "start_date": str(portfolio_dates.min().date()),
        "end_date": str(portfolio_dates.max().date()),
        "models": sorted(data.backtest_metrics["model"].astype(str).unique().tolist()),
    }


def dataframe_records(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert a dataframe to JSON-safe records."""
    clean = dataframe.copy()
    for column in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[column]):
            clean[column] = clean[column].dt.strftime("%Y-%m-%d")
    return clean.to_dict(orient="records")

