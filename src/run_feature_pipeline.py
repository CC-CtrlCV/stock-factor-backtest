from __future__ import annotations

import argparse

import pandas as pd

from .config import load_config
from .data_loader import save_market_data
from .factor_engine import build_factor_config, build_factors, drop_missing_factor_rows, get_factor_columns
from .label_builder import add_forward_return_labels, future_return_column
from .paths import resolve_project_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run factor engineering and label generation.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML configuration file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    factor_config = build_factor_config(config.raw)
    horizon = int(config.raw.get("label", {}).get("horizon", 5))
    label_column = future_return_column(horizon)

    processed_path = resolve_project_path(config.data.processed_path)
    processed_data = pd.read_csv(processed_path, parse_dates=["date"])

    factor_data = build_factors(processed_data, factor_config)
    labeled_data = add_forward_return_labels(factor_data, horizon)
    factor_columns = get_factor_columns(labeled_data)
    dataset = drop_missing_factor_rows(labeled_data, factor_columns, [label_column])

    output_path = save_market_data(dataset, config.data.feature_path)
    ticker_count = dataset["ticker"].nunique()
    start_date = dataset["date"].min().date()
    end_date = dataset["date"].max().date()

    print(f"Feature rows: {len(dataset):,}")
    print(f"Tickers: {ticker_count}")
    print(f"Date range: {start_date} to {end_date}")
    print(f"Factors: {len(factor_columns)}")
    print(f"Label: {label_column}")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()

