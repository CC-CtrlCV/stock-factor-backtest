from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import pandas as pd

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

try:
    from lightgbm import LGBMRegressor
except ImportError:  # pragma: no cover - handled at runtime for clearer error messages
    LGBMRegressor = None


@dataclass(frozen=True)
class ModelConfig:
    models: list[str]
    train_ratio: float
    validation_ratio: float
    random_state: int
    prediction_path: str
    metrics_path: str


@dataclass(frozen=True)
class TimeSplit:
    train: pd.DataFrame
    validation: pd.DataFrame
    test: pd.DataFrame


def build_model_config(raw_config: dict[str, Any]) -> ModelConfig:
    """Build typed model configuration from the raw YAML mapping."""
    model = raw_config.get("model", {})
    if not isinstance(model, dict):
        raise ValueError("Configuration field 'model' must be a mapping.")

    configured_models = model.get("models", ["ridge", "random_forest", "lightgbm"])
    if isinstance(configured_models, str):
        configured_models = [configured_models]

    return ModelConfig(
        models=[str(name).lower() for name in configured_models],
        train_ratio=float(model.get("train_ratio", 0.6)),
        validation_ratio=float(model.get("validation_ratio", 0.2)),
        random_state=int(model.get("random_state", 42)),
        prediction_path=str(model.get("prediction_path", "data/features/model_predictions.csv")),
        metrics_path=str(model.get("metrics_path", "reports/model_metrics.csv")),
    )


def split_by_time(
    data: pd.DataFrame,
    train_ratio: float = 0.6,
    validation_ratio: float = 0.2,
) -> TimeSplit:
    """Split a panel dataset by chronological date order."""
    if not 0 < train_ratio < 1:
        raise ValueError("train_ratio must be between 0 and 1.")
    if not 0 <= validation_ratio < 1:
        raise ValueError("validation_ratio must be between 0 and 1.")
    if train_ratio + validation_ratio >= 1:
        raise ValueError("train_ratio + validation_ratio must be less than 1.")

    sorted_data = data.copy()
    sorted_data["date"] = pd.to_datetime(sorted_data["date"])
    sorted_data = sorted_data.sort_values(["date", "ticker"]).reset_index(drop=True)
    unique_dates = sorted(sorted_data["date"].unique())

    if len(unique_dates) < 5:
        raise ValueError("At least five unique dates are required for time-based splitting.")

    train_end = max(1, int(len(unique_dates) * train_ratio))
    validation_end = max(train_end + 1, int(len(unique_dates) * (train_ratio + validation_ratio)))
    validation_end = min(validation_end, len(unique_dates) - 1)

    train_dates = set(unique_dates[:train_end])
    validation_dates = set(unique_dates[train_end:validation_end])
    test_dates = set(unique_dates[validation_end:])

    return TimeSplit(
        train=sorted_data[sorted_data["date"].isin(train_dates)].reset_index(drop=True),
        validation=sorted_data[sorted_data["date"].isin(validation_dates)].reset_index(drop=True),
        test=sorted_data[sorted_data["date"].isin(test_dates)].reset_index(drop=True),
    )


def create_model(name: str, random_state: int = 42):
    """Create a supported regression model by name."""
    normalized = name.lower()
    if normalized == "ridge":
        return Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                ("model", Ridge(alpha=1.0)),
            ]
        )
    if normalized == "random_forest":
        return RandomForestRegressor(
            n_estimators=200,
            max_depth=6,
            min_samples_leaf=5,
            random_state=random_state,
            n_jobs=1,
        )
    if normalized == "lightgbm":
        if LGBMRegressor is None:
            raise ImportError("lightgbm is not installed. Install project dependencies first.")
        return LGBMRegressor(
            n_estimators=200,
            learning_rate=0.03,
            max_depth=4,
            num_leaves=15,
            min_child_samples=10,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=random_state,
            verbosity=-1,
        )

    raise ValueError(f"Unsupported model: {name}")


def train_and_predict(
    model_name: str,
    split: TimeSplit,
    feature_columns: list[str],
    label_column: str,
    random_state: int = 42,
) -> pd.DataFrame:
    """Train one model on train and validation data, then predict test data."""
    train_data = pd.concat([split.train, split.validation], ignore_index=True)
    test_data = split.test.copy()

    model = create_model(model_name, random_state=random_state)
    model.fit(train_data[feature_columns], train_data[label_column])

    predictions = test_data[["date", "ticker", label_column]].copy()
    predictions = predictions.rename(columns={label_column: "actual_return"})
    predictions["model"] = model_name
    predictions["predicted_return"] = model.predict(test_data[feature_columns])
    predictions = predictions[["date", "ticker", "model", "actual_return", "predicted_return"]]
    return predictions.reset_index(drop=True)


def train_models(
    model_names: list[str],
    split: TimeSplit,
    feature_columns: list[str],
    label_column: str,
    random_state: int = 42,
) -> pd.DataFrame:
    """Train configured models and concatenate their test predictions."""
    prediction_frames = [
        train_and_predict(
            model_name=name,
            split=split,
            feature_columns=feature_columns,
            label_column=label_column,
            random_state=random_state,
        )
        for name in model_names
    ]
    return pd.concat(prediction_frames, ignore_index=True)
