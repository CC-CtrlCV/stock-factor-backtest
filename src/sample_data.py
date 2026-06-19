from __future__ import annotations

import numpy as np
import pandas as pd


def generate_sample_market_data(
    tickers: list[str],
    start_date: str,
    periods: int = 180,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate deterministic OHLCV-style sample data for offline smoke tests."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start=start_date, periods=periods)
    frames: list[pd.DataFrame] = []

    for index, ticker in enumerate(tickers):
        drift = 0.0002 + index * 0.00003
        volatility = 0.012 + index * 0.0005
        returns = rng.normal(loc=drift, scale=volatility, size=len(dates))
        close = 100 * np.cumprod(1 + returns)

        open_price = close * (1 + rng.normal(0, 0.002, len(dates)))
        high = np.maximum(open_price, close) * (1 + rng.uniform(0.001, 0.01, len(dates)))
        low = np.minimum(open_price, close) * (1 - rng.uniform(0.001, 0.01, len(dates)))
        volume = rng.integers(1_000_000, 10_000_000, len(dates))

        frame = pd.DataFrame(
            {
                "date": dates,
                "ticker": ticker.upper(),
                "open": open_price,
                "high": high,
                "low": low,
                "close": close,
                "adj_close": close,
                "volume": volume,
            }
        )
        frames.append(frame)

    return pd.concat(frames, ignore_index=True)

