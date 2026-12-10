"""Walk-forward historical backtesting for Shaira's YOLO assignment."""

import pandas as pd


def _prepare_prices(prices):
    required = {"Date", "Ticker", "Adj_Open", "Adj_Close", "Volume"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    frame = prices.copy()
    frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce").dt.normalize()

    for col in ("Adj_Open", "Adj_Close", "Volume"):
        frame[col] = pd.to_numeric(frame[col], errors="coerce")

    frame = frame.dropna(subset=["Date", "Ticker"])
    return frame.sort_values(["Ticker", "Date"], kind="stable").reset_index(drop=True)


def walk_forward_ratings(prices, rate_signals_fn, start_date=None, end_date=None):
    """Rate each ticker/date using only that ticker's data through that date."""
    frame = _prepare_prices(prices)

    start = pd.Timestamp(start_date).normalize() if start_date is not None else None
    end = pd.Timestamp(end_date).normalize() if end_date is not None else None

    results = []

    for ticker, ticker_data in frame.groupby("Ticker", sort=True):
        ticker_data = ticker_data.sort_values("Date", kind="stable")

        signal_dates = ticker_data["Date"].drop_duplicates()
        if start is not None:
            signal_dates = signal_dates[signal_dates >= start]
        if end is not None:
            signal_dates = signal_dates[signal_dates <= end]

        for signal_date in signal_dates:
            # Critical: no rows dated after this prediction date are passed in.
            history = ticker_data.loc[ticker_data["Date"] <= signal_date].copy()
            rated = rate_signals_fn(history)

            if rated is None or rated.empty:
                continue

            result = rated.iloc[-1].to_dict()
            result["Date"] = signal_date
            result["Ticker"] = ticker
            results.append(result)

    if not results:
        return pd.DataFrame(columns=["Date", "Ticker", "rating", "scored_call"])

    return pd.DataFrame(results).sort_values(
        ["Date", "Ticker"], kind="stable"
    ).reset_index(drop=True)


def fast_walk_forward_ratings(prices, rate_signals_fn, start_date=None, end_date=None):
    """Optimize walk-forward ratings by calculating each ticker's history once.

    The signal function still receives historical data only, and only
    ratings inside the requested date window are returned.
    """
    frame = _prepare_prices(prices)

    start = pd.Timestamp(start_date).normalize() if start_date is not None else None
    end = pd.Timestamp(end_date).normalize() if end_date is not None else None

    results = []

    for ticker, ticker_data in frame.groupby("Ticker", sort=True):
        ticker_data = ticker_data.sort_values("Date", kind="stable")

        # Calculate ratings once using this ticker's chronological history.
        rated = rate_signals_fn(ticker_data.copy())

        if rated is None or rated.empty:
            continue

        rated = rated.copy()
        rated["Date"] = pd.to_datetime(rated["Date"]).dt.normalize()

        # Keep only dates in the official testing window.
        if start is not None:
            rated = rated.loc[rated["Date"] >= start]
        if end is not None:
            rated = rated.loc[rated["Date"] <= end]

        if rated.empty:
            continue

        rated["Ticker"] = ticker
        results.append(rated)

    if not results:
        return pd.DataFrame(columns=["Date", "Ticker", "rating", "scored_call"])

    return pd.concat(results, ignore_index=True).sort_values(
        ["Date", "Ticker"], kind="stable"
    ).reset_index(drop=True)

def simulate_breakout_trades(prices, ratings):
    """Enter next session's adjusted open; exit fifth session's adjusted close."""
    frame = _prepare_prices(prices)
    calls = ratings.copy()

    if calls.empty:
        return pd.DataFrame()

    calls["Date"] = pd.to_datetime(calls["Date"]).dt.normalize()
    calls = calls.loc[calls["scored_call"].fillna(False).astype(bool)]

    trades = []

    for _, call in calls.iterrows():
        ticker = call["Ticker"]
        signal_date = call["Date"]

        history = frame.loc[frame["Ticker"] == ticker].sort_values("Date")
        future = history.loc[history["Date"] > signal_date].reset_index(drop=True)

        trade = {
            "Ticker": ticker,
            "signal_date": signal_date,
            "entry_date": pd.NaT,
            "exit_date": pd.NaT,
            "entry_price": float("nan"),
            "exit_price": float("nan"),
            "pending": True,
            "net_return_010": float("nan"),
            "net_return_020": float("nan"),
        }

        if len(future) >= 1:
            trade["entry_date"] = future.iloc[0]["Date"]
            trade["entry_price"] = future.iloc[0]["Adj_Open"]

        if len(future) >= 5:
            entry = future.iloc[0]["Adj_Open"]
            exit_price = future.iloc[4]["Adj_Close"]

            if pd.notna(entry) and entry > 0 and pd.notna(exit_price):
                gross_return = exit_price / entry - 1
                trade["exit_date"] = future.iloc[4]["Date"]
                trade["exit_price"] = exit_price
                trade["pending"] = False
                trade["net_return_010"] = gross_return - 0.001
                trade["net_return_020"] = gross_return - 0.002

        trades.append(trade)

    return pd.DataFrame(trades)


def calculate_scorecard(trades):
    """Summarize completed calls at both frozen transaction-cost assumptions."""
    if trades.empty:
        return {
            "scored_calls": 0,
            "pending_calls": 0,
            "completed_calls": 0,
            "win_rate_010": float("nan"),
            "average_return_010": float("nan"),
            "win_rate_020": float("nan"),
            "average_return_020": float("nan"),
        }

    completed = trades.loc[~trades["pending"]]
    pending_count = int(trades["pending"].sum())

    if completed.empty:
        win_rate_010 = average_010 = float("nan")
        win_rate_020 = average_020 = float("nan")
    else:
        win_rate_010 = (completed["net_return_010"] > 0).mean()
        average_010 = completed["net_return_010"].mean()
        win_rate_020 = (completed["net_return_020"] > 0).mean()
        average_020 = completed["net_return_020"].mean()

    return {
        "scored_calls": len(trades),
        "pending_calls": pending_count,
        "completed_calls": len(completed),
        "win_rate_010": win_rate_010,
        "average_return_010": average_010,
        "win_rate_020": win_rate_020,
        "average_return_020": average_020,
    }


def buy_and_hold_baseline(prices, first_signal_date, last_signal_date):
    """Equal-weight buy-and-hold over fixed dates, less 0.10% round-trip cost."""
    frame = _prepare_prices(prices)
    first = pd.Timestamp(first_signal_date).normalize()
    last = pd.Timestamp(last_signal_date).normalize()

    dates = sorted(frame.loc[frame["Date"] < first, "Date"].unique())
    if not dates:
        raise ValueError("No trading session exists before the signal window.")

    baseline_start = pd.Timestamp(dates[-1])
    returns = []

    for ticker, group in frame.groupby("Ticker"):
        start_rows = group.loc[group["Date"] == baseline_start, "Adj_Close"]
        end_rows = group.loc[group["Date"] == last, "Adj_Close"]

        if start_rows.empty or end_rows.empty:
            raise ValueError(f"Missing fixed baseline date for ticker {ticker}.")

        start_price = start_rows.iloc[0]
        end_price = end_rows.iloc[0]

        if pd.isna(start_price) or start_price <= 0 or pd.isna(end_price):
            raise ValueError(f"Invalid baseline price for ticker {ticker}.")

        returns.append(end_price / start_price - 1)

    if not returns:
        raise ValueError("No tickers available for the baseline.")

    return {
        "start_date": baseline_start,
        "end_date": last,
        "stock_count": len(returns),
        "portfolio_return": sum(returns) / len(returns) - 0.001,
    }
