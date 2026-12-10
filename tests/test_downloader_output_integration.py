import numpy as np
import pandas as pd

from src.signals import rate_signals


def _downloader_rows(ticker, adjusted_closes):
    dates = pd.bdate_range("2025-01-01", periods=len(adjusted_closes))
    adjusted_closes = np.asarray(adjusted_closes, dtype=float)
    volume = np.full(len(adjusted_closes), 10_000_000.0)
    if ticker == "AAA":
        volume[-1] = 16_200_000.0

    return pd.DataFrame(
        {
            "Date": dates.strftime("%Y-%m-%d"),
            "Ticker": ticker,
            # Deliberately offset raw Close so the test catches ratings that use`n            # unadjusted prices.
            "Close": adjusted_closes + 1000.0,
            "Adj_Open": adjusted_closes - 1.4,
            "Adj_Close": adjusted_closes,
            "Volume": volume,
        }
    )


def test_downloader_shaped_rows_rate_tickers_independently_by_date_and_adj_close():
    breakout_closes = np.full(80, 40.0)
    breakout_closes[-60:-50] = 45.93
    breakout_closes[-50:-10] = 46.30
    breakout_closes[-21] = 50.0
    breakout_closes[-10:-2] = (499.30 - 49.60 - 50.40) / 8
    breakout_closes[-2:] = (49.60, 50.40)

    flat_closes = np.full(80, 40.0)
    rows = pd.concat(
        [
            _downloader_rows("AAA", breakout_closes),
            _downloader_rows("BBB", flat_closes),
        ],
        ignore_index=True,
    ).sort_values("Date", kind="stable", ignore_index=True)

    rated = rate_signals(rows)
    aaa = rated.loc[rated["Ticker"] == "AAA"]
    bbb = rated.loc[rated["Ticker"] == "BBB"]

    assert len(aaa) == len(bbb) == 80
    assert aaa.index.is_monotonic_increasing
    assert bbb.index.is_monotonic_increasing
    assert aaa.index[-1] == pd.Timestamp("2025-04-22")
    assert aaa.iloc[-1]["Adj_Close"] == 50.40
    assert aaa.iloc[-1]["Adj_Open"] == 49.00
    assert aaa.iloc[-1]["resistance_20"] == 50.0
    assert aaa.iloc[-1]["rating"] == "Breakout"
    assert bbb.iloc[-1]["rating"] == "No signal"
