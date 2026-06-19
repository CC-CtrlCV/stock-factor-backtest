from __future__ import annotations

import pandas as pd

from src.label_builder import (
    add_forward_return_labels,
    excess_return_column,
    future_return_column,
    outperform_median_column,
)


def test_add_forward_return_labels_uses_future_prices_by_ticker() -> None:
    data = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                ]
            ),
            "ticker": ["AAA", "AAA", "AAA", "BBB", "BBB", "BBB"],
            "adj_close": [100.0, 110.0, 121.0, 200.0, 210.0, 231.0],
        }
    )

    labeled = add_forward_return_labels(data, 1)
    label_col = future_return_column(1)
    excess_col = excess_return_column(1)
    outperform_col = outperform_median_column(1)

    first_day = labeled[labeled["date"].eq(pd.Timestamp("2024-01-01"))].sort_values("ticker")

    assert first_day[label_col].round(6).tolist() == [0.1, 0.05]
    assert first_day[excess_col].round(6).tolist() == [0.025, -0.025]
    assert first_day[outperform_col].tolist() == [1.0, 0.0]
    assert labeled.groupby("ticker")[label_col].tail(1).isna().all()

