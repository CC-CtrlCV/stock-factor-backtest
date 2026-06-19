from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .paths import resolve_project_path


@dataclass(frozen=True)
class DataConfig:
    source: str
    tickers: list[str]
    benchmark: str
    start_date: str
    end_date: str
    raw_path: str
    processed_path: str
    feature_path: str = "data/features/factor_dataset.csv"
    local_files: dict[str, str] | None = None
    use_cache: bool = True


@dataclass(frozen=True)
class ProjectConfig:
    data: DataConfig
    raw: dict[str, Any]


def load_config(path: str | Path = "config.yaml") -> ProjectConfig:
    """Load project YAML configuration."""
    config_path = resolve_project_path(path)
    with config_path.open("r", encoding="utf-8") as file:
        raw_config = yaml.safe_load(file)

    if not isinstance(raw_config, dict):
        raise ValueError("Configuration file must contain a YAML mapping.")

    data = raw_config.get("data")
    if not isinstance(data, dict):
        raise ValueError("Configuration must contain a 'data' section.")

    required_fields = [
        "tickers",
        "benchmark",
        "start_date",
        "end_date",
        "raw_path",
        "processed_path",
    ]
    missing = [field for field in required_fields if field not in data]
    if missing:
        raise ValueError(f"Missing data configuration fields: {missing}")

    tickers = list(dict.fromkeys(str(ticker).upper() for ticker in data["tickers"]))
    benchmark = str(data["benchmark"]).upper()
    if benchmark not in tickers:
        tickers.append(benchmark)

    data_config = DataConfig(
        source=str(data.get("source", "yfinance")).lower(),
        tickers=tickers,
        benchmark=benchmark,
        start_date=str(data["start_date"]),
        end_date=str(data["end_date"]),
        raw_path=str(data["raw_path"]),
        processed_path=str(data["processed_path"]),
        feature_path=str(data.get("feature_path", "data/features/factor_dataset.csv")),
        local_files=_normalize_local_files(data.get("local_files")),
        use_cache=bool(data.get("use_cache", True)),
    )

    return ProjectConfig(data=data_config, raw=raw_config)


def _normalize_local_files(value: Any) -> dict[str, str] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("data.local_files must be a mapping from ticker to CSV path.")
    return {str(ticker).upper(): str(path) for ticker, path in value.items()}
