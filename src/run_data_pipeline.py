from __future__ import annotations

import argparse
from dataclasses import replace

from .config import load_config
from .data_loader import get_market_data, save_market_data
from .preprocessing import clean_market_data
from .sample_data import generate_sample_market_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run market data download and preprocessing.")
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to the YAML configuration file.",
    )
    parser.add_argument(
        "--min-history",
        type=int,
        default=60,
        help="Minimum number of observations required for each ticker.",
    )
    parser.add_argument(
        "--sample-data",
        action="store_true",
        help="Use deterministic sample data instead of downloading from yfinance.",
    )
    parser.add_argument(
        "--sample-periods",
        type=int,
        default=180,
        help="Number of business-day rows per ticker when --sample-data is used.",
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Ignore cached raw data and download fresh market data from yfinance.",
    )
    parser.add_argument(
        "--data-source",
        choices=["yfinance", "stooq", "local_csv"],
        default=None,
        help="Override the configured market data source.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)

    data_config = config.data
    if args.data_source:
        data_config = replace(data_config, source=args.data_source)

    if args.sample_data:
        raw_data = generate_sample_market_data(
            tickers=data_config.tickers,
            start_date=data_config.start_date,
            periods=args.sample_periods,
        )
        raw_output_path = save_market_data(raw_data, data_config.raw_path)
        print(f"Generated sample raw data: {raw_output_path}")
    else:
        if args.force_download:
            data_config = replace(data_config, use_cache=False)
        raw_data = get_market_data(data_config)

    processed_data = clean_market_data(raw_data, min_history=args.min_history)
    output_path = save_market_data(processed_data, data_config.processed_path)

    ticker_count = processed_data["ticker"].nunique()
    start_date = processed_data["date"].min().date()
    end_date = processed_data["date"].max().date()

    print(f"Processed rows: {len(processed_data):,}")
    print(f"Tickers: {ticker_count}")
    print(f"Date range: {start_date} to {end_date}")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
