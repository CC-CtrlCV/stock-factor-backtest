from __future__ import annotations

import numpy as np
import pandas as pd


def add_forward_return_labels(data: pd.DataFrame, horizons: int | list[int]) -> pd.DataFrame:
    """Add future return, excess return, and median-outperformance labels."""
    if isinstance(horizons, int):
        horizon_values = [horizons]
    else:
        horizon_values = [int(horizon) for horizon in horizons]

    labeled = data.copy()
    labeled["date"] = pd.to_datetime(labeled["date"])
    labeled = labeled.sort_values(["ticker", "date"]).reset_index(drop=True)
    grouped_close = labeled.groupby("ticker")["adj_close"]

    for horizon in horizon_values:
        if horizon <= 0:
            raise ValueError("Label horizon must be positive.")

        label_column = future_return_column(horizon)
        future_close = grouped_close.shift(-horizon)
        labeled[label_column] = future_close / labeled["adj_close"] - 1

        cross_section_mean = labeled.groupby("date")[label_column].transform("mean")
        labeled[excess_return_column(horizon)] = labeled[label_column] - cross_section_mean

        cross_section_median = labeled.groupby("date")[label_column].transform("median")
        valid_mask = labeled[label_column].notna() & cross_section_median.notna()
        labeled[outperform_median_column(horizon)] = np.where(
            valid_mask,
            (labeled[label_column] > cross_section_median).astype(int),
            np.nan,
        )

    return labeled


def future_return_column(horizon: int) -> str:
    return f"future_return_{int(horizon)}d"


def excess_return_column(horizon: int) -> str:
    return f"excess_future_return_{int(horizon)}d"


def outperform_median_column(horizon: int) -> str:
    return f"outperform_median_{int(horizon)}d"

