from __future__ import annotations

import argparse

import pandas as pd

from .config import load_config
from .data_loader import save_market_data
from .factor_engine import get_factor_columns
from .label_builder import future_return_column
from .metrics import evaluate_predictions
from .model_trainer import build_model_config, split_by_time, train_models
from .paths import ensure_parent_dir, resolve_project_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train baseline models and evaluate test predictions.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML configuration file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    model_config = build_model_config(config.raw)

    horizon = int(config.raw.get("label", {}).get("horizon", 5))
    label_column = future_return_column(horizon)

    feature_path = resolve_project_path(config.data.feature_path)
    dataset = pd.read_csv(feature_path, parse_dates=["date"])

    feature_columns = get_factor_columns(dataset)
    if not feature_columns:
        raise ValueError("No factor columns found. Run the feature pipeline first.")
    if label_column not in dataset.columns:
        raise ValueError(f"Label column not found: {label_column}")

    split = split_by_time(
        dataset,
        train_ratio=model_config.train_ratio,
        validation_ratio=model_config.validation_ratio,
    )
    predictions = train_models(
        model_names=model_config.models,
        split=split,
        feature_columns=feature_columns,
        label_column=label_column,
        random_state=model_config.random_state,
    )

    prediction_path = save_market_data(predictions, model_config.prediction_path)
    metrics = []
    for model_name, model_predictions in predictions.groupby("model", sort=True):
        row = evaluate_predictions(model_predictions)
        row["model"] = model_name
        metrics.append(row)

    metrics_data = pd.DataFrame(metrics)
    metric_columns = [
        "model",
        "mse",
        "mae",
        "directional_accuracy",
        "rank_ic_mean",
        "rank_ic_std",
        "rank_ic_ir",
        "rank_ic_count",
        "prediction_count",
    ]
    metrics_data = metrics_data[metric_columns].sort_values("rank_ic_mean", ascending=False)

    metrics_path = ensure_parent_dir(model_config.metrics_path)
    metrics_data.to_csv(metrics_path, index=False)

    print(f"Train rows: {len(split.train):,}")
    print(f"Validation rows: {len(split.validation):,}")
    print(f"Test rows: {len(split.test):,}")
    print(f"Factors: {len(feature_columns)}")
    print(f"Models: {', '.join(model_config.models)}")
    print(f"Predictions saved to: {prediction_path}")
    print(f"Metrics saved to: {metrics_path}")
    print(metrics_data.to_string(index=False))


if __name__ == "__main__":
    main()

