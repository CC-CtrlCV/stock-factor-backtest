from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "adj_close",
    "volume",
]


def validate_market_data(data: pd.DataFrame) -> None:
    """Validate the minimum schema required by the project."""
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Market data is missing required columns: {missing}")


def clean_market_data(data: pd.DataFrame, min_history: int = 60) -> pd.DataFrame:
    """Clean market data and calculate core daily fields."""
    validate_market_data(data)

    cleaned = data.copy()
    cleaned["date"] = pd.to_datetime(cleaned["date"])
    cleaned["ticker"] = cleaned["ticker"].astype(str).str.upper()

    numeric_columns = ["open", "high", "low", "close", "adj_close", "volume"]
    for column in numeric_columns:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned = cleaned.drop_duplicates(subset=["date", "ticker"], keep="last")
    cleaned = cleaned.sort_values(["ticker", "date"]).reset_index(drop=True)

    positive_price_mask = cleaned[["open", "high", "low", "close", "adj_close"]].gt(0).all(axis=1)
    non_negative_volume_mask = cleaned["volume"].ge(0)
    cleaned = cleaned[positive_price_mask & non_negative_volume_mask].copy()

    cleaned["return_1d"] = cleaned.groupby("ticker")["adj_close"].pct_change()
    cleaned["dollar_volume"] = cleaned["adj_close"] * cleaned["volume"]

    history_count = cleaned.groupby("ticker")["date"].transform("count")
    cleaned = cleaned[history_count >= min_history].copy()

    cleaned = cleaned.replace([np.inf, -np.inf], np.nan)
    cleaned = cleaned.dropna(subset=["return_1d"]).reset_index(drop=True)
    cleaned["is_valid"] = True

    return cleaned

