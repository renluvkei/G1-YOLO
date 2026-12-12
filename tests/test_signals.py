import numpy as np
import pandas as pd
import pytest

from src.signals import rate_signals, rate_ticker


def make_history(length=80):
    dates = pd.bdate_range("2025-01-01", periods=length)
    return pd.DataFrame(
        {
            "Adj Close": np.full(length, 40.0),
            "Volume": np.full(length, 10_000_000.0),
        },
        index=dates,
    )


def breakout_history(length=80):
    frame = make_history(length)
    closes = frame["Adj Close"].to_numpy(copy=True)
    # Keep the t-10 50-day SMA at 46.30, and make today's 50-day SMA 47.10.
    closes[-60:-50] = 45.93
    closes[-50:-10] = 46.30
    closes[-21] = 50.0
    closes[-10:-2] = (499.30 - 49.60 - 50.40) / 8
    closes[-2] = 49.60
    closes[-1] = 50.40
    frame["Adj Close"] = closes
    frame.iloc[-2, frame.columns.get_loc("Volume")] = 10_000_000
    frame.iloc[-1, frame.columns.get_loc("Volume")] = 16_200_000
    return frame


def test_fewer_than_60_valid_sessions_are_ineligible():
    result = rate_ticker(make_history(59))
    row = result.iloc[-1]
    assert not row["eligible"]
    assert row["rating"] == "No signal"
    assert "60" in row["reasons"]


def test_exactly_60_valid_sessions_are_eligible():
    row = rate_ticker(make_history(60)).iloc[-1]
    assert row["eligible"]
    assert row["rating"] == "No signal"


def test_strategy_numeric_example_produces_scored_breakout():
    result = rate_ticker(breakout_history())
    row = result.iloc[-1]
    assert row["resistance_20"] == 50.0
    assert np.isclose(row["sma_50"], 47.10)
    assert np.isclose(row["sma_50_lag_10"], 46.30)
    assert row["avg_volume_20"] == 10_000_000
    assert np.isclose(row["volume_ratio"], 1.62)
    assert row["rule1_resistance_break"]
    assert row["rule2_trend_up"]
    assert row["rule3_volume_confirms"]
    assert row["rating"] == "Breakout"
    assert row["scored_call"]


def test_close_above_resistance_is_not_repeated_first_crossing():
    frame = breakout_history()
    frame.iloc[-2, frame.columns.get_loc("Adj Close")] = 50.20
    frame.iloc[-1, frame.columns.get_loc("Adj Close")] = 50.40
    row = rate_ticker(frame).iloc[-1]
    assert not row["rule1_resistance_break"]
    assert row["rating"] == "No signal"


def test_watch_when_first_crossing_lacks_volume_confirmation():
    frame = breakout_history()
    frame.iloc[-1, frame.columns.get_loc("Volume")] = 10_000_000
    row = rate_ticker(frame).iloc[-1]
    assert row["rule1_resistance_break"]
    assert row["rule2_trend_up"]
    assert not row["rule3_volume_confirms"]
    assert row["rating"] == "Watch"
    assert not row["scored_call"]


def test_watch_when_trend_holds_two_percent_below_resistance():
    frame = make_history()
    closes = frame["Adj Close"].to_numpy(copy=True)
    closes[-50:-20] = 47.0
    closes[-20:-1] = 50.0
    closes[-1] = 49.0
    frame["Adj Close"] = closes
    row = rate_ticker(frame).iloc[-1]
    assert not row["rule1_resistance_break"]
    assert row["rule2_trend_up"]
    assert row["pct_below_resistance"] == 0.02
    assert row["rating"] == "Watch"
    assert "Rule 1 fails" in row["reasons"]
    assert "Rule 2 passes" in row["reasons"]
    assert "Rule 3 fails" in row["reasons"]


def test_cooldown_suppresses_repeats_through_t_plus_5_and_resets_at_t_plus_6():
    frame = make_history(80)
    closes = frame["Adj Close"].to_numpy(copy=True)
    volumes = frame["Volume"].to_numpy(copy=True)
    closes[:] = np.linspace(30.0, 40.0, 80)
    # An old peak expires from the resistance window, permitting the first break.
    closes[39] = 50.0
    closes[59] = 49.6
    closes[60] = 50.4
    # Step-up breaks at t+2 and t+4 are otherwise valid, and t+6 is eligible again.
    closes[61] = 49.0
    closes[62] = 51.0
    closes[63] = 49.5
    closes[64] = 52.0
    closes[65] = 50.0
    closes[66] = 53.0
    volumes[60] = 16_200_000
    volumes[62] = 16_200_000
    volumes[64] = 16_200_000
    volumes[66] = 100_000_000
    frame["Adj Close"] = closes
    frame["Volume"] = volumes
    result = rate_ticker(frame)
    assert result.iloc[60]["rating"] == "Breakout"
    assert result.iloc[60]["in_cooldown"]
    for pos in (61, 62, 63, 64, 65):
        assert result.iloc[pos]["in_cooldown"]
    for pos in (62, 64):
        assert result.iloc[pos]["rating"] == "Breakout (repeat, open trade)"
        assert not result.iloc[pos]["scored_call"]
        assert result.iloc[pos]["in_cooldown"]
    assert result.iloc[66]["rating"] == "Breakout"
    assert result.iloc[66]["scored_call"]


def test_empty_missing_and_zero_volume_inputs_are_safe():
    empty = rate_ticker(pd.DataFrame())
    assert empty.empty
    missing = make_history()
    missing.iloc[-1, missing.columns.get_loc("Adj Close")] = np.nan
    missing.iloc[-1, missing.columns.get_loc("Volume")] = 0
    row = rate_ticker(missing).iloc[-1]
    assert not row["eligible"]
    assert row["rating"] == "No signal"
    multi = pd.concat(
        [make_history().assign(Ticker="AAA"), make_history().assign(Ticker="BBB")]
    )
    output = rate_signals(multi)
    assert set(output["Ticker"]) == {"AAA", "BBB"}
    assert {"reasons", "scored_call", "volume_ratio"}.issubset(output.columns)


def test_duplicate_rows_for_same_ticker_and_date_raise_a_clear_error():
    frame = make_history(60).assign(Ticker="AAA")
    duplicate_date = frame.index[-1].strftime("%Y-%m-%d")
    frame = pd.concat([frame, frame.iloc[[-1]]])

    with pytest.raises(ValueError, match=rf"AAA on {duplicate_date}"):
        rate_signals(frame)


def test_same_date_for_different_tickers_is_not_a_duplicate():
    frame = pd.concat(
        [
            make_history(60).assign(Ticker="AAA"),
            make_history(60).assign(Ticker="BBB"),
        ]
    )

    rated = rate_signals(frame)

    assert len(rated) == 120
    assert rated["Ticker"].value_counts().to_dict() == {"AAA": 60, "BBB": 60}


def test_lowercase_adjusted_close_and_unsorted_dates_are_supported():
    frame = make_history()
    frame = frame.rename(columns={"Adj Close": "adj_close", "Volume": "volume"})
    frame = frame.iloc[::-1]
    result = rate_ticker(frame)
    assert result.index.is_monotonic_increasing
    assert result.iloc[-1]["eligible"]
    assert result.iloc[-1]["rating"] == "No signal"


def test_raw_close_without_adjusted_close_is_ineligible():
    frame = make_history().rename(columns={"Adj Close": "Close"})
    row = rate_ticker(frame).iloc[-1]
    assert not row["eligible"]
    assert row["rating"] == "No signal"
    assert not row["rule1_resistance_break"]
    assert not row["rule2_trend_up"]


def test_zero_volume_average_never_confirms_volume():
    frame = breakout_history()
    frame.loc[frame.index[-21:-1], "Volume"] = 0
    row = rate_ticker(frame).iloc[-1]
    assert row["eligible"]
    assert row["avg_volume_20"] == 0
    assert not row["rule3_volume_confirms"]
    assert not row["scored_call"]


def test_missing_volume_is_ineligible_without_crashing():
    frame = make_history()
    frame.iloc[-1, frame.columns.get_loc("Volume")] = np.nan
    row = rate_ticker(frame).iloc[-1]
    assert not row["eligible"]
    assert row["rating"] == "No signal"


def test_reasons_identify_failed_rules_and_relevant_values():
    frame = breakout_history()
    frame.iloc[-1, frame.columns.get_loc("Volume")] = 10_000_000
    row = rate_ticker(frame).iloc[-1]
    assert not row["in_cooldown"]
    assert "Rule 3 fails" in row["reasons"]
    assert "volume" in row["reasons"]
