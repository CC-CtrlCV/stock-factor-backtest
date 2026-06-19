from __future__ import annotations

import pandas as pd

from src.backtester import (
    BacktestConfig,
    backtest_model,
    build_rebalance_weights,
    calculate_turnover,
)


def _market_data() -> pd.DataFrame:
    dates = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"])
    rows = []
    returns = {
        "AAA": [0.0, 0.01, 0.02, 0.03, 0.04],
        "BBB": [0.0, 0.02, 0.01, 0.00, -0.01],
        "SPY": [0.0, 0.005, 0.006, 0.007, 0.008],
    }
    for ticker, ticker_returns in returns.items():
        for date, daily_return in zip(dates, ticker_returns, strict=True):
            rows.append({"date": date, "ticker": ticker, "return_1d": daily_return})
    return pd.DataFrame(rows)


def _predictions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-01-01", "2024-01-03", "2024-01-03"]),
            "ticker": ["AAA", "BBB", "AAA", "BBB"],
            "predicted_return": [0.10, 0.02, 0.01, 0.20],
        }
    )


def test_build_rebalance_weights_selects_top_n_equal_weight() -> None:
    weights = build_rebalance_weights(_predictions(), top_n=1, frequency="D")

    assert weights["rebalance_date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-01", "2024-01-03"]
    assert weights["ticker"].tolist() == ["AAA", "BBB"]
    assert weights["weight"].tolist() == [1.0, 1.0]


def test_calculate_turnover_includes_enter_and_exit_weights() -> None:
    turnover = calculate_turnover({"AAA": 1.0}, {"BBB": 1.0})

    assert turnover == 2.0


def test_backtest_model_applies_weights_after_signal_date() -> None:
    config = BacktestConfig(
        top_n=1,
        rebalance_frequency="D",
        transaction_cost=0.001,
        initial_capital=1000.0,
        portfolio_path="reports/test_nav.csv",
        metrics_path="reports/test_metrics.csv",
    )

    portfolio = backtest_model(
        predictions=_predictions(),
        market_data=_market_data(),
        benchmark="SPY",
        config=config,
    )

    assert portfolio["date"].dt.strftime("%Y-%m-%d").tolist() == [
        "2024-01-02",
        "2024-01-03",
        "2024-01-04",
        "2024-01-05",
    ]
    assert portfolio["strategy_return"].round(6).tolist() == [0.009, 0.02, -0.002, -0.01]
    assert portfolio["turnover"].tolist() == [1.0, 0.0, 2.0, 0.0]
    assert portfolio["strategy_nav"].iloc[-1] > 0

