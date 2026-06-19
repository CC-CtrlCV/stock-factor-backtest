from __future__ import annotations

import os
from io import StringIO
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd
import requests
import yfinance as yf

from .config import DataConfig
from .paths import PROJECT_ROOT, ensure_parent_dir, resolve_project_path


STANDARD_COLUMNS = {
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Adj Close": "adj_close",
    "Volume": "volume",
}
OUTPUT_COLUMNS = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume"]


def load_cached_market_data(path: str | Path) -> pd.DataFrame:
    """Load cached market data from CSV."""
    cache_path = resolve_project_path(path)
    if not cache_path.exists():
        raise FileNotFoundError(f"Cached market data not found: {cache_path}")
    return pd.read_csv(cache_path, parse_dates=["date"])


def save_market_data(data: pd.DataFrame, path: str | Path) -> Path:
    """Save market data to CSV."""
    output_path = ensure_parent_dir(path)
    data.to_csv(output_path, index=False)
    return output_path


def download_market_data(config: DataConfig) -> pd.DataFrame:
    """Download daily OHLCV data with the configured market data source."""
    if config.source == "yfinance":
        return download_yfinance_market_data(config)
    if config.source == "stooq":
        return download_stooq_market_data(config)
    if config.source == "local_csv":
        return load_local_csv_market_data(config)
    raise ValueError(f"Unsupported data source: {config.source}")


def load_local_csv_market_data(config: DataConfig) -> pd.DataFrame:
    """Load local CSV files configured by ticker and normalize them."""
    local_files = getattr(config, "local_files", None)
    if not local_files:
        raise ValueError("local_csv source requires data.local_files in config.yaml.")

    frames = []
    missing_tickers = [ticker for ticker in config.tickers if ticker not in local_files]
    if missing_tickers:
        raise ValueError(
            "local_csv source requires one file per configured ticker. "
            f"Missing files for: {missing_tickers}"
        )

    for ticker in config.tickers:
        file_path = resolve_project_path(local_files[ticker])
        if not file_path.exists():
            raise FileNotFoundError(f"Local CSV not found for {ticker}: {file_path}")
        frame = pd.read_csv(file_path)
        frames.append(normalize_stooq_frame(frame, ticker))

    data = pd.concat(frames, ignore_index=True)
    data["date"] = pd.to_datetime(data["date"])
    start = pd.Timestamp(config.start_date)
    end = pd.Timestamp(config.end_date)
    data = data[data["date"].between(start, end)].copy()
    data["ticker"] = data["ticker"].astype(str).str.upper()
    return data.reset_index(drop=True)


def download_yfinance_market_data(config: DataConfig) -> pd.DataFrame:
    """Download daily OHLCV data with yfinance in long-table format."""
    _configure_yfinance_cache()

    try:
        return download_market_data_batch(config)
    except Exception as batch_error:
        frames = []
        failed: dict[str, str] = {}

        for ticker in config.tickers:
            try:
                frames.append(download_single_ticker(ticker, config))
            except Exception as single_error:
                failed[ticker] = str(single_error)

        if failed:
            failed_summary = "; ".join(f"{ticker}: {error}" for ticker, error in failed.items())
            raise ValueError(
                "Unable to download complete market data universe. "
                f"Batch error: {batch_error}. Failed tickers: {failed_summary}"
            ) from batch_error

        data = pd.concat(frames, ignore_index=True)
        data["ticker"] = data["ticker"].astype(str).str.upper()
        return data


def download_stooq_market_data(config: DataConfig) -> pd.DataFrame:
    """Download daily OHLCV data from Stooq in long-table format."""
    frames = []
    failed: dict[str, str] = {}
    api_key = os.environ.get("STOOQ_API_KEY")

    for ticker in config.tickers:
        try:
            frames.append(download_stooq_ticker(ticker, config.start_date, config.end_date, api_key=api_key))
        except Exception as error:
            failed[ticker] = str(error)

    if failed:
        failed_summary = "; ".join(f"{ticker}: {error}" for ticker, error in failed.items())
        raise ValueError(f"Unable to download complete Stooq data universe. Failed tickers: {failed_summary}")

    data = pd.concat(frames, ignore_index=True)
    data["ticker"] = data["ticker"].astype(str).str.upper()
    return data


def download_market_data_batch(config: DataConfig) -> pd.DataFrame:
    """Download all tickers in one yfinance request and normalize the output."""
    downloaded = yf.download(
        config.tickers,
        start=config.start_date,
        end=config.end_date,
        auto_adjust=False,
        progress=False,
        group_by="ticker",
        threads=True,
    )

    if downloaded.empty:
        raise ValueError("No market data downloaded in batch request.")

    return normalize_yfinance_download(downloaded, config.tickers)


def download_single_ticker(ticker: str, config: DataConfig) -> pd.DataFrame:
    """Download one ticker and normalize it to the project schema."""
    downloaded = yf.download(
        ticker,
        start=config.start_date,
        end=config.end_date,
        auto_adjust=False,
        progress=False,
        group_by="column",
        threads=False,
    )

    if downloaded.empty:
        raise ValueError(f"No market data downloaded for ticker: {ticker}")

    return normalize_single_ticker_frame(downloaded, ticker)


def download_stooq_ticker(
    ticker: str,
    start_date: str,
    end_date: str,
    api_key: str | None = None,
) -> pd.DataFrame:
    """Download one ticker from Stooq and normalize it to the project schema."""
    url = build_stooq_url(ticker, start_date, end_date, api_key=api_key)
    response = requests.get(url, timeout=30, headers={"User-Agent": "stock-factor-research/1.0"})
    response.raise_for_status()
    text = response.text

    if "Get your apikey" in text[:300]:
        raise ValueError("Stooq CSV download requires STOOQ_API_KEY. See docs/06_project_delivery.md.")

    downloaded = pd.read_csv(StringIO(text))
    if downloaded.empty:
        raise ValueError(f"No Stooq data downloaded for ticker: {ticker}")
    return normalize_stooq_frame(downloaded, ticker)


def build_stooq_url(
    ticker: str,
    start_date: str,
    end_date: str,
    api_key: str | None = None,
) -> str:
    """Build a Stooq daily CSV URL for a U.S. ticker."""
    symbol = f"{ticker.lower()}.us"
    params = {
        "s": symbol,
        "d1": start_date.replace("-", ""),
        "d2": end_date.replace("-", ""),
        "i": "d",
    }
    if api_key:
        params["apikey"] = api_key
    return f"https://stooq.com/q/d/l/?{urlencode(params)}"


def normalize_yfinance_download(downloaded: pd.DataFrame, tickers: list[str]) -> pd.DataFrame:
    """Normalize single- or multi-ticker yfinance output to long-table format."""
    if isinstance(downloaded.columns, pd.MultiIndex):
        frames = _normalize_multiindex_download(downloaded, tickers)
    else:
        if len(tickers) != 1:
            raise ValueError("Expected MultiIndex columns for multi-ticker yfinance output.")
        frames = [normalize_single_ticker_frame(downloaded, tickers[0])]

    data = pd.concat(frames, ignore_index=True)
    data["ticker"] = data["ticker"].astype(str).str.upper()
    return data


def normalize_single_ticker_frame(downloaded: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Normalize one yfinance ticker frame to the project schema."""
    frame = downloaded.reset_index()
    date_column = _find_date_column(frame)
    frame = frame.rename(columns={date_column: "date", **STANDARD_COLUMNS})

    required_price_columns = ["date", "open", "high", "low", "close", "adj_close", "volume"]
    missing = [column for column in required_price_columns if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing columns for {ticker}: {missing}")

    frame = frame[required_price_columns]
    frame.insert(1, "ticker", ticker)
    return frame[OUTPUT_COLUMNS]


def normalize_stooq_frame(downloaded: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Normalize one Stooq ticker frame to the project schema."""
    frame = downloaded.rename(columns={"Date": "date", **STANDARD_COLUMNS})
    if "adj_close" not in frame.columns and "close" in frame.columns:
        frame["adj_close"] = frame["close"]

    required_price_columns = ["date", "open", "high", "low", "close", "adj_close", "volume"]
    missing = [column for column in required_price_columns if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing Stooq columns for {ticker}: {missing}")

    frame = frame[required_price_columns]
    frame.insert(1, "ticker", ticker)
    return frame[OUTPUT_COLUMNS]


def get_market_data(config: DataConfig) -> pd.DataFrame:
    """Load cached market data or download it based on configuration."""
    raw_path = resolve_project_path(config.raw_path)
    if config.use_cache and raw_path.exists():
        return load_cached_market_data(raw_path)

    data = download_market_data(config)
    save_market_data(data, raw_path)
    return data


def _configure_yfinance_cache() -> None:
    cache_dir = PROJECT_ROOT / "data" / "raw" / "yfinance_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    yf.set_tz_cache_location(str(cache_dir))


def _normalize_multiindex_download(downloaded: pd.DataFrame, tickers: list[str]) -> list[pd.DataFrame]:
    ticker_labels = {ticker.upper(): ticker for ticker in tickers}
    first_level = [str(value).upper() for value in downloaded.columns.get_level_values(0)]
    second_level = [str(value).upper() for value in downloaded.columns.get_level_values(1)]
    ticker_set = set(ticker_labels)

    if ticker_set.intersection(first_level):
        ticker_level = 0
    elif ticker_set.intersection(second_level):
        ticker_level = 1
    else:
        raise ValueError("Could not identify ticker level in yfinance MultiIndex output.")

    frames: list[pd.DataFrame] = []
    level_values = downloaded.columns.get_level_values(ticker_level)
    normalized_to_actual = {str(value).upper(): value for value in level_values}

    for ticker_upper, ticker in ticker_labels.items():
        if ticker_upper not in normalized_to_actual:
            raise ValueError(f"Ticker not found in yfinance batch output: {ticker}")
        actual_label = normalized_to_actual[ticker_upper]
        ticker_frame = downloaded.xs(actual_label, axis=1, level=ticker_level, drop_level=True)
        frames.append(normalize_single_ticker_frame(ticker_frame, ticker))

    return frames


def _find_date_column(frame: pd.DataFrame) -> str:
    for column in frame.columns:
        if str(column).lower() in {"date", "datetime"}:
            return column
    raise ValueError("Unexpected yfinance output: no date column found.")
