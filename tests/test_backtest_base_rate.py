import pandas as pd

from src.backtest_base_rate import (
    simulate_base_rate,
    calculate_base_rate,
)


def test_base_rate_calculates_five_session_outcomes():
    dates = pd.date_range("2024-01-02", periods=5, freq="B")

    prices = pd.DataFrame({
        "Date": list(dates) * 2,
        "Ticker": ["AAA"] * 5 + ["BBB"] * 5,
        "Adj_Open": [100] * 10,
        "Adj_Close": [101, 102, 103, 104, 110,
                      99, 98, 97, 96, 90],
    })

    eligible_days = pd.DataFrame({
        "Date": [pd.Timestamp("2024-01-01")] * 2,
        "Ticker": ["AAA", "BBB"],
        "eligible": [True, True],
    })

    outcomes = simulate_base_rate(prices, eligible_days)

    assert len(outcomes) == 2
    assert outcomes.loc[0, "entry_price"] == 100
    assert outcomes.loc[0, "exit_price"] == 110
    assert abs(outcomes.loc[0, "net_return_010"] - 0.099) < 1e-9
    assert outcomes.loc[1, "exit_price"] == 90


def test_base_rate_marks_incomplete_outcomes_as_pending():
    prices = pd.DataFrame({
        "Date": pd.date_range("2024-01-02", periods=3, freq="B"),
        "Ticker": ["AAA"] * 3,
        "Adj_Open": [100, 101, 102],
        "Adj_Close": [101, 102, 103],
    })

    eligible_days = pd.DataFrame({
        "Date": [pd.Timestamp("2024-01-01")],
        "Ticker": ["AAA"],
        "eligible": [True],
    })

    outcomes = simulate_base_rate(prices, eligible_days)

    assert len(outcomes) == 1
    assert outcomes.loc[0, "pending"] == True


def test_calculate_base_rate_excludes_pending_outcomes():
    outcomes = pd.DataFrame({
        "pending": [False, False, True],
        "net_return_010": [0.099, -0.101, float("nan")],
        "net_return_020": [0.098, -0.102, float("nan")],
    })

    summary = calculate_base_rate(outcomes)

    assert summary["eligible_stock_days"] == 3
    assert summary["completed_stock_days"] == 2
    assert summary["pending_stock_days"] == 1
    assert summary["base_rate_010"] == 0.5
    assert summary["base_rate_020"] == 0.5
