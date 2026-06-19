from __future__ import annotations

import pandas as pd

from src.data_loader import build_stooq_url, normalize_single_ticker_frame, normalize_stooq_frame, normalize_yfinance_download


def _single_download() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [102.0, 103.0],
            "Low": [99.0, 100.0],
            "Close": [101.0, 102.0],
            "Adj Close": [100.5, 101.5],
            "Volume": [1000, 1100],
        },
        index=pd.to_datetime(["2024-01-01", "2024-01-02"]).rename("Date"),
    )


def test_normalize_single_ticker_frame_returns_project_schema() -> None:
    normalized = normalize_single_ticker_frame(_single_download(), "AAA")

    assert normalized.columns.tolist() == [
        "date",
        "ticker",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
    ]
    assert normalized["ticker"].tolist() == ["AAA", "AAA"]
    assert normalized["adj_close"].tolist() == [100.5, 101.5]


def test_normalize_yfinance_download_handles_ticker_first_multiindex() -> None:
    aaa = _single_download()
    bbb = _single_download() * 2
    downloaded = pd.concat({"AAA": aaa, "BBB": bbb}, axis=1)

    normalized = normalize_yfinance_download(downloaded, ["AAA", "BBB"])

    assert len(normalized) == 4
    assert set(normalized["ticker"].unique()) == {"AAA", "BBB"}
    assert normalized.loc[normalized["ticker"].eq("BBB"), "open"].iloc[0] == 200.0


def test_normalize_yfinance_download_handles_field_first_multiindex() -> None:
    aaa = _single_download()
    bbb = _single_download() * 2
    downloaded = pd.concat({"AAA": aaa, "BBB": bbb}, axis=1).swaplevel(axis=1).sort_index(axis=1)

    normalized = normalize_yfinance_download(downloaded, ["AAA", "BBB"])

    assert len(normalized) == 4
    assert set(normalized["ticker"].unique()) == {"AAA", "BBB"}
    assert normalized.loc[normalized["ticker"].eq("AAA"), "volume"].iloc[-1] == 1100


def test_normalize_stooq_frame_maps_close_to_adjusted_close() -> None:
    downloaded = pd.DataFrame(
        {
            "Date": ["2024-01-01", "2024-01-02"],
            "Open": [10.0, 11.0],
            "High": [12.0, 13.0],
            "Low": [9.0, 10.0],
            "Close": [11.0, 12.0],
            "Volume": [100, 110],
        }
    )

    normalized = normalize_stooq_frame(downloaded, "AAA")

    assert normalized["ticker"].tolist() == ["AAA", "AAA"]
    assert normalized["adj_close"].tolist() == [11.0, 12.0]


def test_build_stooq_url_uses_daily_us_symbol() -> None:
    url = build_stooq_url("AAPL", "2024-01-01", "2024-01-31", api_key="secret")

    assert "s=aapl.us" in url
    assert "d1=20240101" in url
    assert "d2=20240131" in url
    assert "i=d" in url
    assert "apikey=secret" in url
