from __future__ import annotations

from src.sample_data import generate_sample_market_data


def test_generate_sample_market_data_is_deterministic() -> None:
    first = generate_sample_market_data(["AAA", "BBB"], "2024-01-01", periods=5, seed=7)
    second = generate_sample_market_data(["AAA", "BBB"], "2024-01-01", periods=5, seed=7)

    assert first.equals(second)
    assert len(first) == 10
    assert set(first["ticker"].unique()) == {"AAA", "BBB"}
    assert (first[["open", "high", "low", "close", "adj_close"]] > 0).all().all()

