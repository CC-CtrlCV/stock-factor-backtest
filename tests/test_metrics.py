from __future__ import annotations

import pandas as pd

from src.metrics import evaluate_predictions, rank_ic_by_date
from src.metrics import evaluate_backtest


def test_rank_ic_by_date_calculates_cross_sectional_rank_correlation() -> None:
    predictions = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01"] * 3 + ["2024-01-02"] * 3),
            "ticker": ["A", "B", "C", "A", "B", "C"],
            "actual_return": [0.03, 0.02, 0.01, 0.01, 0.02, 0.03],
            "predicted_return": [0.30, 0.20, 0.10, 0.30, 0.20, 0.10],
        }
    )

    rank_ic = rank_ic_by_date(predictions)
    summary = evaluate_predictions(predictions)

    assert rank_ic.round(6).tolist() == [1.0, -1.0]
    assert summary["rank_ic_mean"] == 0.0
    assert summary["prediction_count"] == 6.0


def test_evaluate_backtest_returns_financial_metrics() -> None:
    portfolio = pd.DataFrame(
        {
            "strategy_return": [0.01, -0.02, 0.03],
            "benchmark_return": [0.005, -0.01, 0.02],
            "strategy_nav": [101.0, 98.98, 101.9494],
            "benchmark_nav": [100.5, 99.495, 101.4849],
            "turnover": [1.0, 0.0, 0.5],
            "transaction_cost": [0.001, 0.0, 0.0005],
        }
    )

    metrics = evaluate_backtest(portfolio)

    assert metrics["backtest_days"] == 3.0
    assert metrics["win_rate"] == 2 / 3
    assert metrics["max_drawdown"] < 0
    assert metrics["excess_cumulative_return"] > 0
