from __future__ import annotations

import pandas as pd

from src.run_frontend_pipeline import generate_dashboard


class _ReportConfig:
    nav_chart_path = "reports/nav_curve.png"
    drawdown_chart_path = "reports/drawdown_curve.png"
    model_metrics_chart_path = "reports/model_metrics.png"
    backtest_metrics_chart_path = "reports/backtest_metrics.png"


def test_generate_dashboard_writes_static_html(tmp_path) -> None:
    model_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "mse": [0.1, 0.2],
            "mae": [0.01, 0.02],
            "directional_accuracy": [0.55, 0.45],
            "rank_ic_mean": [0.1, 0.2],
            "rank_ic_ir": [0.3, 0.4],
        }
    )
    backtest_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "cumulative_return": [0.1, 0.2],
            "benchmark_cumulative_return": [0.05, 0.05],
            "annualized_return": [0.3, 0.4],
            "sharpe_ratio": [1.0, 2.0],
            "max_drawdown": [-0.1, -0.05],
            "excess_cumulative_return": [0.05, 0.15],
            "win_rate": [0.5, 0.6],
        }
    )
    portfolio = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "model": ["ridge", "ridge"],
        }
    )

    output = generate_dashboard(
        model_metrics=model_metrics,
        backtest_metrics=backtest_metrics,
        portfolio=portfolio,
        output_path=tmp_path / "index.html",
        report_config=_ReportConfig(),
        raw_config={"data": {"benchmark": "SPY"}, "backtest": {"top_n": 5, "rebalance_frequency": "W"}},
    )

    html = output.read_text(encoding="utf-8")
    assert "Stock Return Prediction Dashboard" in html
    assert "lightgbm" in html
    assert "../reports/nav_curve.png" in html

