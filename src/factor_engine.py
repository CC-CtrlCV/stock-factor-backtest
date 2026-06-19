from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FactorConfig:
    momentum_windows: list[int]
    volatility_windows: list[int]
    moving_average_windows: list[int]
    volume_windows: list[int]


FACTOR_PREFIXES = (
    "momentum_",
    "volatility_",
    "ma_gap_",
    "volume_change_",
)


def build_factor_config(raw_config: dict[str, Any]) -> FactorConfig:
    """Build a typed factor configuration from the raw YAML mapping."""
    features = raw_config.get("features", {})
    if not isinstance(features, dict):
        raise ValueError("Configuration field 'features' must be a mapping.")

    return FactorConfig(
        momentum_windows=_int_list(features.get("momentum_windows", [5, 10, 20])),
        volatility_windows=_int_list(features.get("volatility_windows", [10, 20])),
        moving_average_windows=_int_list(features.get("moving_average_windows", [5, 20])),
        volume_windows=_int_list(features.get("volume_windows", [5, 20])),
    )


def build_factors(data: pd.DataFrame, config: FactorConfig) -> pd.DataFrame:
    """Generate price-volume factors using only current and historical observations."""
    required = {"date", "ticker", "adj_close", "volume", "return_1d"}
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"Factor input data is missing required columns: {missing}")

    factors = data.copy()
    factors["date"] = pd.to_datetime(factors["date"])
    factors = factors.sort_values(["ticker", "date"]).reset_index(drop=True)
    grouped = factors.groupby("ticker", group_keys=False)

    for window in config.momentum_windows:
        factors[f"momentum_{window}d"] = grouped["adj_close"].pct_change(periods=window)

    for window in config.volatility_windows:
        factors[f"volatility_{window}d"] = grouped["return_1d"].transform(
            lambda series: series.rolling(window=window, min_periods=window).std()
        )

    for window in config.moving_average_windows:
        moving_average = grouped["adj_close"].transform(
            lambda series: series.rolling(window=window, min_periods=window).mean()
        )
        factors[f"ma_gap_{window}d"] = factors["adj_close"] / moving_average - 1

    for window in config.volume_windows:
        average_volume = grouped["volume"].transform(
            lambda series: series.rolling(window=window, min_periods=window).mean()
        )
        factors[f"volume_change_{window}d"] = factors["volume"] / average_volume - 1

    factors = factors.replace([np.inf, -np.inf], np.nan)
    return factors


def get_factor_columns(data: pd.DataFrame) -> list[str]:
    """Return generated factor columns in a stable order."""
    return [column for column in data.columns if column.startswith(FACTOR_PREFIXES)]


def drop_missing_factor_rows(
    data: pd.DataFrame,
    factor_columns: list[str],
    required_label_columns: list[str] | None = None,
) -> pd.DataFrame:
    """Drop rows that cannot be used for model training."""
    required_columns = list(factor_columns)
    if required_label_columns:
        required_columns.extend(required_label_columns)
    return data.dropna(subset=required_columns).reset_index(drop=True)


def _int_list(values: Any) -> list[int]:
    if not isinstance(values, list):
        raise ValueError("Factor window configuration must be a list.")
    return [int(value) for value in values]

