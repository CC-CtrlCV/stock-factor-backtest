from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class BacktestConfig:
    top_n: int
    rebalance_frequency: str
    transaction_cost: float
    initial_capital: float
    portfolio_path: str
    metrics_path: str


def build_backtest_config(raw_config: dict[str, Any]) -> BacktestConfig:
    """Build typed backtest configuration from the raw YAML mapping."""
    backtest = raw_config.get("backtest", {})
    if not isinstance(backtest, dict):
        raise ValueError("Configuration field 'backtest' must be a mapping.")

    return BacktestConfig(
        top_n=int(backtest.get("top_n", 5)),
        rebalance_frequency=str(backtest.get("rebalance_frequency", "W")),
        transaction_cost=float(backtest.get("transaction_cost", 0.001)),
        initial_capital=float(backtest.get("initial_capital", 1_000_000)),
        portfolio_path=str(backtest.get("portfolio_path", "reports/backtest_nav.csv")),
        metrics_path=str(backtest.get("metrics_path", "reports/backtest_metrics.csv")),
    )


def select_rebalance_dates(signal_dates: pd.Series, frequency: str) -> list[pd.Timestamp]:
    """Select rebalance dates from available signal dates."""
    dates = pd.Series(pd.to_datetime(signal_dates).drop_duplicates()).sort_values()
    if dates.empty:
        raise ValueError("No signal dates available for rebalancing.")

    normalized = frequency.upper()
    if normalized in {"D", "DAILY"}:
        return [pd.Timestamp(date) for date in dates]

    period_frequency = "M" if normalized in {"M", "ME", "MONTH", "MONTHLY"} else "W"
    frame = pd.DataFrame({"date": dates})
    frame["period"] = frame["date"].dt.to_period(period_frequency)
    selected = frame.groupby("period", sort=True)["date"].max()
    return [pd.Timestamp(date) for date in selected]


def build_rebalance_weights(
    predictions: pd.DataFrame,
    top_n: int,
    frequency: str,
) -> pd.DataFrame:
    """Convert model predictions into Top-N equal-weight rebalance weights."""
    required = {"date", "ticker", "predicted_return"}
    missing = sorted(required - set(predictions.columns))
    if missing:
        raise ValueError(f"Prediction data is missing required columns: {missing}")
    if top_n <= 0:
        raise ValueError("top_n must be positive.")

    signals = predictions.copy()
    signals["date"] = pd.to_datetime(signals["date"])
    rebalance_dates = select_rebalance_dates(signals["date"], frequency)
    signals = signals[signals["date"].isin(rebalance_dates)]

    rows: list[dict[str, object]] = []
    for rebalance_date, group in signals.groupby("date", sort=True):
        selected = group.sort_values("predicted_return", ascending=False).head(top_n)
        if selected.empty:
            continue
        weight = 1.0 / len(selected)
        for ticker in selected["ticker"]:
            rows.append(
                {
                    "rebalance_date": pd.Timestamp(rebalance_date),
                    "ticker": ticker,
                    "weight": weight,
                }
            )

    if not rows:
        raise ValueError("No portfolio weights generated from predictions.")
    return pd.DataFrame(rows)


def backtest_model(
    predictions: pd.DataFrame,
    market_data: pd.DataFrame,
    benchmark: str,
    config: BacktestConfig,
) -> pd.DataFrame:
    """Run a close-to-close Top-N long-only backtest for one model."""
    weights = build_rebalance_weights(
        predictions=predictions,
        top_n=config.top_n,
        frequency=config.rebalance_frequency,
    )

    returns = _prepare_return_matrix(market_data)
    benchmark_returns = _prepare_benchmark_returns(market_data, benchmark)
    market_dates = list(returns.index)
    rebalance_dates = sorted(weights["rebalance_date"].unique())

    previous_weights: dict[str, float] = {}
    rows: list[dict[str, object]] = []

    for index, rebalance_date in enumerate(rebalance_dates):
        next_rebalance = rebalance_dates[index + 1] if index + 1 < len(rebalance_dates) else None
        active_dates = [
            date
            for date in market_dates
            if date > rebalance_date and (next_rebalance is None or date <= next_rebalance)
        ]
        if not active_dates:
            continue

        rebalance_slice = weights[weights["rebalance_date"].eq(rebalance_date)]
        current_weights = dict(zip(rebalance_slice["ticker"], rebalance_slice["weight"], strict=True))
        turnover = calculate_turnover(previous_weights, current_weights)
        cost = turnover * config.transaction_cost

        for offset, date in enumerate(active_dates):
            strategy_return = calculate_weighted_return(returns.loc[date], current_weights)
            transaction_cost = cost if offset == 0 else 0.0
            rows.append(
                {
                    "date": date,
                    "strategy_return": strategy_return - transaction_cost,
                    "benchmark_return": float(benchmark_returns.get(date, 0.0)),
                    "transaction_cost": transaction_cost,
                    "turnover": turnover if offset == 0 else 0.0,
                    "holding_count": len(current_weights),
                }
            )

        previous_weights = current_weights

    if not rows:
        raise ValueError("Backtest produced no daily return rows.")

    portfolio = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    portfolio["strategy_nav"] = config.initial_capital * (1 + portfolio["strategy_return"]).cumprod()
    portfolio["benchmark_nav"] = config.initial_capital * (1 + portfolio["benchmark_return"]).cumprod()
    portfolio["excess_return"] = portfolio["strategy_return"] - portfolio["benchmark_return"]
    return portfolio


def backtest_all_models(
    predictions: pd.DataFrame,
    market_data: pd.DataFrame,
    benchmark: str,
    config: BacktestConfig,
) -> pd.DataFrame:
    """Run the backtest for every model in a prediction table."""
    if "model" not in predictions.columns:
        raise ValueError("Prediction data must contain a 'model' column.")

    frames: list[pd.DataFrame] = []
    for model_name, model_predictions in predictions.groupby("model", sort=True):
        portfolio = backtest_model(
            predictions=model_predictions,
            market_data=market_data,
            benchmark=benchmark,
            config=config,
        )
        portfolio.insert(1, "model", model_name)
        frames.append(portfolio)

    return pd.concat(frames, ignore_index=True)


def calculate_turnover(previous_weights: dict[str, float], current_weights: dict[str, float]) -> float:
    """Calculate one-way portfolio turnover from old and new weights."""
    tickers = set(previous_weights) | set(current_weights)
    return float(sum(abs(current_weights.get(ticker, 0.0) - previous_weights.get(ticker, 0.0)) for ticker in tickers))


def calculate_weighted_return(daily_returns: pd.Series, weights: dict[str, float]) -> float:
    """Calculate one day's portfolio return from fixed weights."""
    return float(sum(weight * daily_returns.get(ticker, 0.0) for ticker, weight in weights.items()))


def _prepare_return_matrix(market_data: pd.DataFrame) -> pd.DataFrame:
    required = {"date", "ticker", "return_1d"}
    missing = sorted(required - set(market_data.columns))
    if missing:
        raise ValueError(f"Market data is missing required columns: {missing}")

    returns = market_data.copy()
    returns["date"] = pd.to_datetime(returns["date"])
    matrix = returns.pivot_table(index="date", columns="ticker", values="return_1d", aggfunc="last")
    return matrix.sort_index().fillna(0.0)


def _prepare_benchmark_returns(market_data: pd.DataFrame, benchmark: str) -> pd.Series:
    benchmark_data = market_data[market_data["ticker"].eq(benchmark)].copy()
    if benchmark_data.empty:
        raise ValueError(f"Benchmark ticker not found in market data: {benchmark}")

    benchmark_data["date"] = pd.to_datetime(benchmark_data["date"])
    return benchmark_data.set_index("date")["return_1d"].sort_index().fillna(0.0)

