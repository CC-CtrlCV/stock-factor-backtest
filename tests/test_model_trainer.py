from __future__ import annotations

import pandas as pd

from src.model_trainer import split_by_time, train_and_predict


def _model_dataset() -> pd.DataFrame:
    dates = pd.bdate_range("2024-01-01", periods=12)
    rows = []
    for ticker_index, ticker in enumerate(["AAA", "BBB", "CCC"]):
        for date_index, date in enumerate(dates):
            factor = date_index + ticker_index
            rows.append(
                {
                    "date": date,
                    "ticker": ticker,
                    "momentum_5d": float(factor),
                    "volatility_5d": float(date_index + 1),
                    "future_return_5d": 0.01 * factor,
                }
            )
    return pd.DataFrame(rows)


def test_split_by_time_preserves_chronological_order() -> None:
    split = split_by_time(_model_dataset(), train_ratio=0.5, validation_ratio=0.25)

    assert split.train["date"].max() < split.validation["date"].min()
    assert split.validation["date"].max() < split.test["date"].min()
    assert len(split.train) == 18
    assert len(split.validation) == 9
    assert len(split.test) == 9


def test_train_and_predict_returns_test_predictions() -> None:
    split = split_by_time(_model_dataset(), train_ratio=0.5, validation_ratio=0.25)

    predictions = train_and_predict(
        model_name="ridge",
        split=split,
        feature_columns=["momentum_5d", "volatility_5d"],
        label_column="future_return_5d",
        random_state=7,
    )

    assert len(predictions) == len(split.test)
    assert set(predictions.columns) == {
        "date",
        "ticker",
        "model",
        "actual_return",
        "predicted_return",
    }
    assert predictions["model"].eq("ridge").all()
    assert predictions["predicted_return"].notna().all()

