from __future__ import annotations

from src.factor_engine import FactorConfig, build_factors, drop_missing_factor_rows, get_factor_columns
from src.preprocessing import clean_market_data
from src.sample_data import generate_sample_market_data


def test_build_factors_creates_expected_columns_without_leakage_prone_gaps() -> None:
    raw = generate_sample_market_data(["AAA"], "2024-01-01", periods=30, seed=11)
    processed = clean_market_data(raw, min_history=20)

    factors = build_factors(
        processed,
        FactorConfig(
            momentum_windows=[5],
            volatility_windows=[5],
            moving_average_windows=[5],
            volume_windows=[5],
        ),
    )

    factor_columns = get_factor_columns(factors)
    usable = drop_missing_factor_rows(factors, factor_columns)

    assert factor_columns == ["momentum_5d", "volatility_5d", "ma_gap_5d", "volume_change_5d"]
    assert len(usable) > 0
    assert usable[factor_columns].isna().sum().sum() == 0

