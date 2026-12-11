import pandas as pd
import pytest

from src.backtest_shaira import (
    walk_forward_ratings,
    fast_walk_forward_ratings,
    causal_signal_window_ratings,
    simulate_breakout_trades,
    calculate_scorecard,
)


def sample_prices(number_of_days=10):
    dates = pd.bdate_range("2026-01-05", periods=number_of_days)
    return pd.DataFrame({
        "Date": dates,
        "Ticker": ["AAA"] * number_of_days,
        "Adj_Open": [100.0 + i for i in range(number_of_days)],
        "Adj_Close": [101.0 + i for i in range(number_of_days)],
        "Volume": [1000] * number_of_days,
    })


def test_walk_forward_never_passes_future_rows_to_signal_calculator():
    prices = sample_prices(8)
    dates_seen = []

    def fake_signal_calculator(history):
        latest_date = history["Date"].max()
        dates_seen.append(latest_date)

        assert (history["Date"] <= latest_date).all()

        return pd.DataFrame([{
            "rating": "No signal",
            "scored_call": False,
        }])

    result = walk_forward_ratings(
        prices,
        fake_signal_calculator,
        start_date="2026-01-07",
        end_date="2026-01-12",
    )

    assert len(result) == 4
    assert len(dates_seen) == 4
    assert dates_seen == sorted(dates_seen)
    assert result["Date"].tolist() == dates_seen


def test_walk_forward_uses_only_history_available_on_each_date():
    prices = sample_prices(8)
    observed_lengths = []

    def fake_signal_calculator(history):
        observed_lengths.append(len(history))
        return pd.DataFrame([{
            "rating": "No signal",
            "scored_call": False,
        }])

    walk_forward_ratings(prices, fake_signal_calculator)

    assert observed_lengths == list(range(1, 9))


def test_fast_walk_forward_future_invariance_and_causal_callback_input():
    prices = sample_prices(8)
    start = prices.iloc[3]["Date"]
    end = prices.iloc[5]["Date"]
    seen_max_dates = []

    def causal_callback(history):
        latest = history["Date"].max()
        seen_max_dates.append(latest)
        assert (history["Date"] <= latest).all()
        return pd.DataFrame([{"rating": str(history.iloc[-1]["Adj_Close"]),
                              "scored_call": False}])

    original = fast_walk_forward_ratings(
        prices, causal_callback, start_date=start, end_date=end
    )
    extended = pd.concat([prices, pd.DataFrame({
        "Date": [pd.Timestamp("2026-02-01")], "Ticker": ["AAA"],
        "Adj_Open": [999.0], "Adj_Close": [1000.0], "Volume": [9999],
    })], ignore_index=True)
    after_append = fast_walk_forward_ratings(
        extended, causal_callback, start_date=start, end_date=end
    )

    pd.testing.assert_frame_equal(original, after_append)
    expected_dates = prices.loc[3:5, "Date"].tolist()
    assert seen_max_dates == expected_dates + expected_dates


def test_causal_window_matches_independent_prefix_reference_for_multiple_tickers():
    from src.signals import rate_signals, rate_signals_window

    dates = pd.bdate_range("2025-01-02", periods=90)
    parts = []
    for ticker, scale in (("AAA", 1.0), ("BBB", 1.7), ("CCC", 0.8)):
        close = [100 * scale + i * scale * 0.31 + (i % 7) * scale for i in range(90)]
        parts.append(pd.DataFrame({
            "Date": dates,
            "Ticker": ticker,
            "Adj_Open": [value * 0.995 for value in close],
            "Adj_Close": close,
            "Volume": [1000 + (i % 11) * 125 for i in range(90)],
        }))
    prices = pd.concat(parts, ignore_index=True)
    start, end = dates[75], dates[84]

    # Reference: independently rate a fresh causal prefix for every ticker/date.
    expected = walk_forward_ratings(prices, rate_signals, start, end)
    actual = causal_signal_window_ratings(
        prices, rate_signals, start, end,
        window_rate_signals_fn=rate_signals_window,
    )
    with_future = pd.concat([prices, pd.DataFrame({
        "Date": [dates[-1] + pd.offsets.BDay(1)] * 3,
        "Ticker": ["AAA", "BBB", "CCC"],
        "Adj_Open": [9000.0, 8000.0, 7000.0],
        "Adj_Close": [10000.0, 9000.0, 8000.0],
        "Volume": [999999] * 3,
    })], ignore_index=True)
    after_future = causal_signal_window_ratings(
        with_future, rate_signals, start, end,
        window_rate_signals_fn=rate_signals_window,
    )
    pd.testing.assert_frame_equal(actual, after_future)
    pd.testing.assert_frame_equal(
        actual.reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=1e-12,
        atol=1e-12,
    )

    # Also compare downstream output from the same prices and exact ratings.
    expected_trades = simulate_breakout_trades(prices, expected)
    actual_trades = simulate_breakout_trades(prices, actual)
    pd.testing.assert_frame_equal(actual_trades, expected_trades, check_dtype=False)


def test_trade_enters_next_session_and_exits_fifth_session():
    prices = sample_prices(8)
    signal_date = prices.iloc[0]["Date"]

    ratings = pd.DataFrame([{
        "Date": signal_date,
        "Ticker": "AAA",
        "scored_call": True,
    }])

    trades = simulate_breakout_trades(prices, ratings)
    trade = trades.iloc[0]

    assert trade["entry_date"] == prices.iloc[1]["Date"]
    assert trade["entry_price"] == prices.iloc[1]["Adj_Open"]
    assert trade["exit_date"] == prices.iloc[5]["Date"]
    assert trade["exit_price"] == prices.iloc[5]["Adj_Close"]
    assert trade["pending"] == False


def test_trade_return_deducts_both_transaction_cost_assumptions():
    prices = sample_prices(8)
    ratings = pd.DataFrame([{
        "Date": prices.iloc[0]["Date"],
        "Ticker": "AAA",
        "scored_call": True,
    }])

    trade = simulate_breakout_trades(prices, ratings).iloc[0]
    gross_return = (
        prices.iloc[5]["Adj_Close"] / prices.iloc[1]["Adj_Open"]
    ) - 1

    assert trade["net_return_010"] == pytest.approx(gross_return - 0.001)
    assert trade["net_return_020"] == pytest.approx(gross_return - 0.002)


def test_trade_without_five_future_sessions_is_pending():
    prices = sample_prices(4)
    ratings = pd.DataFrame([{
        "Date": prices.iloc[0]["Date"],
        "Ticker": "AAA",
        "scored_call": True,
    }])

    trades = simulate_breakout_trades(prices, ratings)

    assert len(trades) == 1
    assert trades.iloc[0]["pending"] == True
    assert pd.isna(trades.iloc[0]["net_return_010"])


def test_scorecard_excludes_pending_calls():
    trades = pd.DataFrame([
        {
            "pending": False,
            "net_return_010": 0.05,
            "net_return_020": 0.049,
        },
        {
            "pending": False,
            "net_return_010": -0.02,
            "net_return_020": -0.021,
        },
        {
            "pending": True,
            "net_return_010": float("nan"),
            "net_return_020": float("nan"),
        },
    ])

    scorecard = calculate_scorecard(trades)

    assert scorecard["scored_calls"] == 3
    assert scorecard["pending_calls"] == 1
    assert scorecard["completed_calls"] == 2
    assert scorecard["win_rate_010"] == pytest.approx(0.5)
    assert scorecard["average_return_010"] == pytest.approx(0.015)
    assert scorecard["win_rate_020"] == pytest.approx(0.5)

def test_frozen_signal_ratings_do_not_change_when_future_data_is_added():
    from src.signals import rate_signals

    dates = pd.bdate_range("2020-01-01", periods=100)
    prices = pd.DataFrame({
        "Date": dates,
        "Ticker": ["AAA"] * 100,
        "Adj_Open": [100.0 + i * 0.5 for i in range(100)],
        "Adj_Close": [100.0 + i * 0.5 for i in range(100)],
        "Volume": [1000 + i * 10 for i in range(100)],
    })

    full = rate_signals(prices)
    cutoff = dates[80]
    past = rate_signals(prices[prices["Date"] <= cutoff].copy())

    columns = [
        "rating", "scored_call", "eligible",
        "rule1_resistance_break", "rule2_trend_up",
        "rule3_volume_confirms", "resistance_20",
        "sma_50", "sma_50_lag_10",
        "avg_volume_20", "volume_ratio",
    ]

    full_row = full[pd.to_datetime(full["Date"]) == cutoff][columns]
    past_row = past[pd.to_datetime(past["Date"]) == cutoff][columns]

    pd.testing.assert_frame_equal(
        full_row.reset_index(drop=True),
        past_row.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=1e-12,
        atol=1e-12,
    )
