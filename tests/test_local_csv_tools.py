from __future__ import annotations

import yaml

from src.local_csv_tools import generate_local_config


def test_generate_local_config_writes_expected_mapping(tmp_path) -> None:
    output = tmp_path / "config_local.yaml"

    generate_local_config(
        output=output,
        tickers=["AAPL", "MSFT"],
        benchmark="SPY",
        start_date="2020-01-01",
        end_date="2024-01-01",
    )

    config = yaml.safe_load(output.read_text(encoding="utf-8"))

    assert config["data"]["source"] == "local_csv"
    assert config["data"]["benchmark"] == "SPY"
    assert config["data"]["tickers"] == ["AAPL", "MSFT", "SPY"]
    assert config["data"]["local_files"]["AAPL"] == "data/aapl_us_d.csv"
    assert config["backtest"]["top_n"] == 3

