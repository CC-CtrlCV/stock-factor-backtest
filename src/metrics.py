from __future__ import annotations

import numpy as np
import pandas as pd


def mean_squared_error(actual: pd.Series, predicted: pd.Series) -> float:
    """Calculate mean squared error."""
    errors = actual.to_numpy() - predicted.to_numpy()
    return float(np.mean(errors**2))


def mean_absolute_error(actual: pd.Series, predicted: pd.Series) -> float:
    """Calculate mean absolute error."""
    errors = np.abs(actual.to_numpy() - predicted.to_numpy())
    return float(np.mean(errors))


def directional_accuracy(actual: pd.Series, predicted: pd.Series) -> float:
    """Calculate the share of observations with matching return direction."""
    actual_sign = np.sign(actual.to_numpy())
    predicted_sign = np.sign(predicted.to_numpy())
    return float(np.mean(actual_sign == predicted_sign))


def rank_ic_by_date(
    predictions: pd.DataFrame,
    actual_column: str = "actual_return",
    predicted_column: str = "predicted_return",
) -> pd.Series:
    """Calculate daily Spearman RankIC between predicted and actual returns."""
    required = {"date", actual_column, predicted_column}
    missing = sorted(required - set(predictions.columns))
    if missing:
        raise ValueError(f"Prediction data is missing required columns: {missing}")

    def calculate(group: pd.DataFrame) -> float:
        if group[actual_column].nunique(dropna=True) < 2 or group[predicted_column].nunique(dropna=True) < 2:
            return np.nan
        return float(group[actual_column].rank().corr(group[predicted_column].rank()))

    rank_ic = predictions.groupby("date", sort=True).apply(calculate, include_groups=False)
    rank_ic.name = "rank_ic"
    return rank_ic.dropna()


def summarize_rank_ic(rank_ic: pd.Series) -> dict[str, float]:
    """Summarize a RankIC time series."""
    if rank_ic.empty:
        return {"rank_ic_mean": np.nan, "rank_ic_std": np.nan, "rank_ic_ir": np.nan}

    rank_ic_std = float(rank_ic.std(ddof=1))
    rank_ic_mean = float(rank_ic.mean())
    rank_ic_ir = np.nan if rank_ic_std == 0 else rank_ic_mean / rank_ic_std
    return {
        "rank_ic_mean": rank_ic_mean,
        "rank_ic_std": rank_ic_std,
        "rank_ic_ir": float(rank_ic_ir),
    }


def evaluate_predictions(
    predictions: pd.DataFrame,
    actual_column: str = "actual_return",
    predicted_column: str = "predicted_return",
) -> dict[str, float]:
    """Evaluate prediction quality with regression and ranking metrics."""
    clean = predictions.dropna(subset=[actual_column, predicted_column]).copy()
    if clean.empty:
        raise ValueError("No valid predictions available for evaluation.")

    rank_ic = rank_ic_by_date(clean, actual_column=actual_column, predicted_column=predicted_column)
    rank_ic_summary = summarize_rank_ic(rank_ic)

    return {
        "mse": mean_squared_error(clean[actual_column], clean[predicted_column]),
        "mae": mean_absolute_error(clean[actual_column], clean[predicted_column]),
        "directional_accuracy": directional_accuracy(clean[actual_column], clean[predicted_column]),
        "prediction_count": float(len(clean)),
        "rank_ic_count": float(len(rank_ic)),
        **rank_ic_summary,
    }


def cumulative_return(returns: pd.Series) -> float:
    """Calculate cumulative compounded return."""
    clean = returns.dropna()
    if clean.empty:
        return np.nan
    return float((1 + clean).prod() - 1)


def annualized_return(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Calculate annualized return from periodic returns."""
    clean = returns.dropna()
    if clean.empty:
        return np.nan

    cumulative = (1 + clean).prod()
    if cumulative <= 0:
        return np.nan
    return float(cumulative ** (periods_per_year / len(clean)) - 1)


def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Calculate annualized volatility from periodic returns."""
    clean = returns.dropna()
    if clean.empty:
        return np.nan
    return float(clean.std(ddof=1) * np.sqrt(periods_per_year))


def sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """Calculate annualized Sharpe ratio."""
    ann_return = annualized_return(returns, periods_per_year=periods_per_year)
    ann_volatility = annualized_volatility(returns, periods_per_year=periods_per_year)
    if pd.isna(ann_volatility) or ann_volatility == 0:
        return np.nan
    return float((ann_return - risk_free_rate) / ann_volatility)


def max_drawdown(nav: pd.Series) -> float:
    """Calculate maximum drawdown from a NAV series."""
    clean = nav.dropna()
    if clean.empty:
        return np.nan
    drawdown = clean / clean.cummax() - 1
    return float(drawdown.min())


def calmar_ratio(returns: pd.Series, nav: pd.Series, periods_per_year: int = 252) -> float:
    """Calculate Calmar ratio as annualized return divided by absolute max drawdown."""
    ann_return = annualized_return(returns, periods_per_year=periods_per_year)
    drawdown = max_drawdown(nav)
    if pd.isna(drawdown) or drawdown == 0:
        return np.nan
    return float(ann_return / abs(drawdown))


def win_rate(returns: pd.Series) -> float:
    """Calculate the share of positive return periods."""
    clean = returns.dropna()
    if clean.empty:
        return np.nan
    return float((clean > 0).mean())


def evaluate_backtest(
    portfolio: pd.DataFrame,
    periods_per_year: int = 252,
) -> dict[str, float]:
    """Evaluate strategy and benchmark performance from backtest output."""
    required = {
        "strategy_return",
        "benchmark_return",
        "strategy_nav",
        "benchmark_nav",
        "turnover",
        "transaction_cost",
    }
    missing = sorted(required - set(portfolio.columns))
    if missing:
        raise ValueError(f"Backtest data is missing required columns: {missing}")

    strategy_returns = portfolio["strategy_return"]
    benchmark_returns = portfolio["benchmark_return"]
    strategy_nav = portfolio["strategy_nav"]
    benchmark_nav = portfolio["benchmark_nav"]

    strategy_cumulative = cumulative_return(strategy_returns)
    benchmark_cumulative = cumulative_return(benchmark_returns)

    return {
        "cumulative_return": strategy_cumulative,
        "benchmark_cumulative_return": benchmark_cumulative,
        "excess_cumulative_return": strategy_cumulative - benchmark_cumulative,
        "annualized_return": annualized_return(strategy_returns, periods_per_year=periods_per_year),
        "annualized_volatility": annualized_volatility(strategy_returns, periods_per_year=periods_per_year),
        "sharpe_ratio": sharpe_ratio(strategy_returns, periods_per_year=periods_per_year),
        "max_drawdown": max_drawdown(strategy_nav),
        "calmar_ratio": calmar_ratio(strategy_returns, strategy_nav, periods_per_year=periods_per_year),
        "win_rate": win_rate(strategy_returns),
        "benchmark_annualized_return": annualized_return(benchmark_returns, periods_per_year=periods_per_year),
        "benchmark_annualized_volatility": annualized_volatility(
            benchmark_returns,
            periods_per_year=periods_per_year,
        ),
        "benchmark_max_drawdown": max_drawdown(benchmark_nav),
        "average_turnover": float(portfolio["turnover"].mean()),
        "total_transaction_cost": float(portfolio["transaction_cost"].sum()),
        "backtest_days": float(len(portfolio)),
    }
