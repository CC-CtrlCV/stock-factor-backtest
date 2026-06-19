from __future__ import annotations

import pandas as pd

from src.preprocessing import clean_market_data


def test_clean_market_data_calculates_returns_and_filters_short_history() -> None:
    dates = pd.bdate_range("2024-01-01", periods=65)
    rows = []

    for ticker in ["AAA", "BBB"]:
        for index, date in enumerate(dates):
            price = 100 + index
            rows.append(
                {
                    "date": date,
                    "ticker": ticker,
                    "open": price,
                    "high": price + 1,
                    "low": price - 1,
                    "close": price,
                    "adj_close": price,
                    "volume": 1000 + index,
                }
            )

    short_rows = rows[:10]
    for row in short_rows:
        row = row.copy()
        row["ticker"] = "CCC"
        rows.append(row)

    cleaned = clean_market_data(pd.DataFrame(rows), min_history=60)

    assert set(cleaned["ticker"].unique()) == {"AAA", "BBB"}
    assert "return_1d" in cleaned.columns
    assert "dollar_volume" in cleaned.columns
    assert cleaned["return_1d"].isna().sum() == 0
    assert cleaned["is_valid"].all()

