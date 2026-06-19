from __future__ import annotations

import pandas as pd

from src.visualizer import (
    drawdown_series,
    generate_html_report,
    plot_backtest_metrics,
    plot_model_metrics,
    plot_nav_curve,
)


def test_drawdown_series_calculates_running_peak_drawdown() -> None:
    nav = pd.Series([100.0, 90.0, 110.0, 99.0])

    drawdown = drawdown_series(nav)

    assert drawdown.round(4).tolist() == [0.0, -0.1, 0.0, -0.1]


def test_plot_functions_create_chart_files(tmp_path) -> None:
    portfolio = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-01", "2024-01-02"]),
            "model": ["ridge", "ridge", "lightgbm", "lightgbm"],
            "strategy_nav": [100.0, 101.0, 100.0, 102.0],
            "benchmark_nav": [100.0, 100.5, 100.0, 100.5],
        }
    )
    model_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "rank_ic_mean": [0.1, 0.2],
            "mae": [0.03, 0.02],
        }
    )
    backtest_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "sharpe_ratio": [1.0, 2.0],
            "max_drawdown": [-0.1, -0.05],
            "cumulative_return": [0.1, 0.2],
        }
    )

    nav_path = plot_nav_curve(portfolio, tmp_path / "nav.png")
    model_path = plot_model_metrics(model_metrics, tmp_path / "model.png")
    backtest_path = plot_backtest_metrics(backtest_metrics, tmp_path / "backtest.png")

    assert nav_path.exists()
    assert model_path.exists()
    assert backtest_path.exists()


def test_generate_html_report_writes_summary(tmp_path) -> None:
    model_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "rank_ic_mean": [0.1, 0.2],
            "mae": [0.03, 0.02],
        }
    )
    backtest_metrics = pd.DataFrame(
        {
            "model": ["ridge", "lightgbm"],
            "sharpe_ratio": [1.0, 2.0],
            "cumulative_return": [0.1, 0.2],
            "max_drawdown": [-0.1, -0.05],
        }
    )
    output_path = tmp_path / "report.html"

    report_path = generate_html_report(
        model_metrics=model_metrics,
        backtest_metrics=backtest_metrics,
        output_path=output_path,
        chart_paths={
            "nav": tmp_path / "nav.png",
            "drawdown": tmp_path / "drawdown.png",
            "model_metrics": tmp_path / "model.png",
            "backtest_metrics": tmp_path / "backtest.png",
        },
        raw_config={"data": {"benchmark": "SPY"}, "backtest": {"top_n": 5}},
    )

    html = report_path.read_text(encoding="utf-8")

    assert "Best RankIC model" in html
    assert "lightgbm" in html
    assert "<table" in html

