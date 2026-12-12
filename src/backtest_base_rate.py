
"""Base-rate calculation for the frozen YOLO breakout strategy."""

import pandas as pd


def simulate_base_rate(prices, eligible_days):
    """Calculate forward outcomes for every eligible stock-day.

    Entry: next valid session's adjusted open.
    Exit: fifth valid session's adjusted close, counting entry as day 1.
    """
    required = {"Date", "Ticker", "Adj_Open", "Adj_Close"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"Missing required price columns: {sorted(missing)}")

    required_days = {"Date", "Ticker", "eligible"}
    missing_days = required_days - set(eligible_days.columns)
    if missing_days:
        raise ValueError(
            f"Missing required eligible-day columns: {sorted(missing_days)}"
        )

    frame = prices.copy()
    frame["Date"] = pd.to_datetime(
        frame["Date"], errors="coerce"
    ).dt.normalize()

    for col in ("Adj_Open", "Adj_Close"):
        frame[col] = pd.to_numeric(frame[col], errors="coerce")

    frame = frame.dropna(subset=["Date", "Ticker"])
    frame = frame.sort_values(["Ticker", "Date"]).reset_index(drop=True)

    eligible = eligible_days.copy()
    eligible["Date"] = pd.to_datetime(
        eligible["Date"], errors="coerce"
    ).dt.normalize()

    eligible = eligible.loc[
        eligible["eligible"].fillna(False).astype(bool)
    ]

    # Index each ticker once. Re-filtering the full price table for every
    # eligible stock-day made this calculation quadratic in the dataset size.
    histories = {
        ticker: group.reset_index(drop=True)
        for ticker, group in frame.groupby("Ticker", sort=False)
    }

    outcomes = []

    for _, day in eligible.iterrows():
        ticker = day["Ticker"]
        signal_date = day["Date"]

        history = histories.get(ticker)
        outcome = {
            "Ticker": ticker,
            "signal_date": signal_date,
            "entry_date": pd.NaT,
            "exit_date": pd.NaT,
            "exit_price": float("nan"),
            "pending": True,
            "net_return_010": float("nan"),
            "net_return_020": float("nan"),
        }

        future_pos = (
            history["Date"].searchsorted(signal_date, side="right")
            if history is not None
            else 0
        )
        if history is not None and len(history) - future_pos >= 5:
            entry = history.iloc[future_pos]["Adj_Open"]
            exit_price = history.iloc[future_pos + 4]["Adj_Close"]

            if (
                pd.notna(entry)
                and entry > 0
                and pd.notna(exit_price)
                and exit_price > 0
            ):
                gross_return = exit_price / entry - 1

                outcome.update({
                    "entry_date": history.iloc[future_pos]["Date"],
                    "exit_date": history.iloc[future_pos + 4]["Date"],
                    "entry_price": entry,
                    "exit_price": exit_price,
                    "pending": False,
                    "net_return_010": gross_return - 0.001,
                    "net_return_020": gross_return - 0.002,
                })
        outcomes.append(outcome)

    return pd.DataFrame(outcomes)


def calculate_base_rate(outcomes):
    """Summarize completed eligible stock-day outcomes."""
    if outcomes.empty:
        return {
            "eligible_stock_days": 0,
            "completed_stock_days": 0,
            "pending_stock_days": 0,
            "base_rate_010": float("nan"),
            "base_rate_020": float("nan"),
            "average_return_010": float("nan"),
            "average_return_020": float("nan"),
        }

    completed = outcomes.loc[~outcomes["pending"]]
    pending_count = int(outcomes["pending"].sum())

    if completed.empty:
        base_010 = base_020 = float("nan")
        average_010 = average_020 = float("nan")
    else:
        base_010 = (completed["net_return_010"] > 0).mean()
        base_020 = (completed["net_return_020"] > 0).mean()
        average_010 = completed["net_return_010"].mean()
        average_020 = completed["net_return_020"].mean()

    return {
        "eligible_stock_days": len(outcomes),
        "completed_stock_days": len(completed),
        "pending_stock_days": pending_count,
        "base_rate_010": base_010,
        "base_rate_020": base_020,
        "average_return_010": average_010,
        "average_return_020": average_020,
    }
