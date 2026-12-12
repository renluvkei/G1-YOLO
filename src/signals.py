"""Daily ratings for the frozen YOLO breakout strategy."""

from __future__ import annotations

import numpy as np
import pandas as pd


OUTPUT_COLUMNS = [
    "resistance_20",
    "sma_50",
    "sma_50_lag_10",
    "avg_volume_20",
    "volume_ratio",
    "pct_below_resistance",
    "eligible",
    "rule1_resistance_break",
    "rule2_trend_up",
    "rule3_volume_confirms",
    "in_cooldown",
    "scored_call",
    "rating",
    "reasons",
]


def _column(frame: pd.DataFrame, names: tuple[str, ...]) -> pd.Series:
    for name in names:
        if name in frame.columns:
            return pd.to_numeric(frame[name], errors="coerce")
    return pd.Series(np.nan, index=frame.index, dtype="float64")


def _date_index(frame: pd.DataFrame) -> pd.DatetimeIndex:
    if "Date" in frame.columns:
        dates = pd.to_datetime(frame["Date"], errors="coerce", utc=True)
    elif "date" in frame.columns:
        dates = pd.to_datetime(frame["date"], errors="coerce", utc=True)
    else:
        dates = pd.to_datetime(frame.index, errors="coerce", utc=True)
    # UTC normalization handles both timezone-aware yfinance indices and naive dates.
    return pd.DatetimeIndex(dates).tz_convert(None)


def _validate_unique_sessions(frame: pd.DataFrame) -> None:
    """Reject duplicate ticker/session rows before rolling indicators are computed."""
    dates = _date_index(frame)
    valid_dates = ~dates.isna()
    ticker_column = next(
        (name for name in ("Ticker", "ticker") if name in frame.columns), None
    )

    keys = pd.DataFrame({"date": dates[valid_dates].to_numpy()})
    key_columns = ["date"]
    if ticker_column is not None:
        keys["ticker"] = (
            frame[ticker_column]
            .astype("string")
            .str.strip()
            .str.upper()
            .to_numpy()[valid_dates]
        )
        key_columns = ["ticker", "date"]

    duplicate_mask = keys.duplicated(subset=key_columns, keep=False)
    if not duplicate_mask.any():
        return

    duplicates = keys.loc[duplicate_mask].drop_duplicates(subset=key_columns).head(5)
    if ticker_column is None:
        examples = [
            pd.Timestamp(row.date).strftime("%Y-%m-%d")
            for row in duplicates.itertuples(index=False)
        ]
    else:
        examples = [
            f"{row.ticker} on {pd.Timestamp(row.date).strftime('%Y-%m-%d')}"
            for row in duplicates.itertuples(index=False)
        ]

    raise ValueError(
        "Duplicate trading-session rows found: "
        + ", ".join(examples)
        + ". Each ticker must have at most one row per trading date."
    )


def rate_ticker(data: pd.DataFrame) -> pd.DataFrame:
    return _rate_ticker(data)


def rate_ticker_window(
    data: pd.DataFrame, start_date=None, end_date=None
) -> pd.DataFrame:
    """Rate all history causally, returning detailed rows only in a date window."""
    return _rate_ticker(data, start_date=start_date, end_date=end_date)


def _rate_ticker(data: pd.DataFrame, start_date=None, end_date=None) -> pd.DataFrame:
    """Return each session with strategy metrics, rating, and human-readable reasons.

    Accepts one ticker's daily data, using an adjusted-close column. Raw
    ``Close``/``close`` values are not a substitute for adjusted prices.
    The date is taken from a Date/date column or the DataFrame index.
    """
    frame = data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame()
    for name in OUTPUT_COLUMNS:
        if name not in frame.columns:
            frame[name] = pd.Series(index=frame.index, dtype="object")
    if frame.empty:
        return frame

    _validate_unique_sessions(frame)
    frame.index = _date_index(frame)
    frame = frame.loc[~frame.index.isna()].sort_index(kind="stable").copy()
    if frame.empty:
        return frame

    output_mask = pd.Series(True, index=frame.index)
    if start_date is not None:
        output_mask &= frame.index >= pd.Timestamp(start_date).normalize()
    if end_date is not None:
        output_mask &= frame.index <= pd.Timestamp(end_date).normalize()

    close = _column(frame, ("Adj Close", "adj_close", "Adj_Close"))
    volume = _column(frame, ("Volume", "volume"))
    valid_close = close.where(np.isfinite(close) & (close > 0))
    valid_volume = volume.where(np.isfinite(volume) & (volume >= 0))

    resistance = valid_close.shift(1).rolling(20, min_periods=20).max()
    sma = valid_close.rolling(50, min_periods=50).mean()
    sma_lag = sma.shift(10)
    avg_volume = valid_volume.shift(1).rolling(20, min_periods=20).mean()
    volume_ratio = valid_volume.div(avg_volume.where(avg_volume > 0))
    pct_below = (resistance - valid_close).div(resistance.where(resistance > 0))

    prior_resistance = resistance.shift(1)
    prior_close = valid_close.shift(1)
    eligible = (
        resistance.notna()
        & sma.notna()
        & sma_lag.notna()
        & avg_volume.notna()
        & prior_resistance.notna()
        & prior_close.notna()
        & valid_close.notna()
        & valid_volume.notna()
    )
    rule1 = eligible & (valid_close > resistance) & (prior_close <= prior_resistance)
    rule2 = eligible & (valid_close > sma) & (sma > sma_lag)
    rule3 = eligible & avg_volume.gt(0) & (valid_volume >= 1.5 * avg_volume)

    cooldown_values = [False] * len(frame)
    scored_values = [False] * len(frame)
    active_until = -1
    candidates = np.flatnonzero((eligible & rule1 & rule2 & rule3).to_numpy())
    for pos in candidates:
        if pos > active_until:
            scored_values[pos] = True
            active_until = pos + 5
            cooldown_values[pos : min(len(frame), active_until + 1)] = [True] * min(
                6, len(frame) - pos
            )

    ratings: list[str] = [""] * len(frame)
    reasons: list[str] = [""] * len(frame)
    for pos in np.flatnonzero(output_mask.to_numpy()):
        is_eligible = bool(eligible.iloc[pos])
        is_r1 = bool(rule1.iloc[pos])
        is_r2 = bool(rule2.iloc[pos])
        is_r3 = bool(rule3.iloc[pos])
        # The accepted breakout session starts cooldown after it is scored.
        in_cooldown = cooldown_values[pos] and not scored_values[pos]

        if not is_eligible:
            rating = "No signal"
            reason = "Insufficient history or invalid data: 60 valid sessions are required for the 50-day SMA, its 10-session lag, prior resistance, and volume average."
        elif is_r1 and is_r2 and is_r3:
            if in_cooldown:
                rating = "Breakout (repeat, open trade)"
                reason = "Rules 1, 2, and 3 pass, but a scored breakout trade is open through t+5; this repeat is not scored."
            else:
                rating = "Breakout"
                scored_values[pos] = True
                active_until = pos + 5
                cooldown_values[pos] = True
                reason = "Rules 1, 2, and 3 pass; scored breakout call."
        elif is_r1 and (not is_r2 or not is_r3):
            rating = "Watch"
            reason = "First resistance crossing; " + "; ".join(
                f"Rule {number} {'passes' if passed else 'fails'}"
                for number, passed in ((1, is_r1), (2, is_r2), (3, is_r3))
            ) + "."
        elif (
            not is_r1
            and is_r2
            and pd.notna(pct_below.iloc[pos])
            and 0 <= pct_below.iloc[pos] <= 0.02
        ):
            rating = "Watch"
            rule3_result = "passes" if is_r3 else "fails"
            reason = (
                "Rule 1 fails (no first crossing); Rule 2 passes; "
                f"Rule 3 {rule3_result}. Close is at or below resistance "
                f"within 2% ({pct_below.iloc[pos]:.2%} below)."
            )
        else:
            rating = "No signal"
            reason = "No rating condition is met. " + "; ".join(
                f"Rule {number} {'passes' if passed else 'fails'}"
                for number, passed in ((1, is_r1), (2, is_r2), (3, is_r3))
            ) + "."

        if is_eligible:
            resistance_text = f"{resistance.iloc[pos]:.2f}"
            sma_text = f"{sma.iloc[pos]:.2f} (t-10: {sma_lag.iloc[pos]:.2f})"
            volume_text = (
                f"{valid_volume.iloc[pos]:g} vs prior-20 average "
                f"{avg_volume.iloc[pos]:g} ({volume_ratio.iloc[pos]:.2f}x)"
                if pd.notna(volume_ratio.iloc[pos])
                else f"{valid_volume.iloc[pos]:g} vs invalid prior-20 average"
            )
            reason += (
                f" Values: close={valid_close.iloc[pos]:.2f}, "
                f"resistance={resistance_text}, SMA50={sma_text}, volume={volume_text}."
            )
        ratings[pos] = rating
        reasons[pos] = reason

    frame["resistance_20"] = resistance
    frame["sma_50"] = sma
    frame["sma_50_lag_10"] = sma_lag
    frame["avg_volume_20"] = avg_volume
    frame["volume_ratio"] = volume_ratio
    frame["pct_below_resistance"] = pct_below
    frame["eligible"] = eligible.astype(bool)
    frame["rule1_resistance_break"] = rule1.astype(bool)
    frame["rule2_trend_up"] = rule2.astype(bool)
    frame["rule3_volume_confirms"] = rule3.astype(bool)
    frame["in_cooldown"] = cooldown_values
    frame["scored_call"] = scored_values
    frame["rating"] = ratings
    frame["reasons"] = reasons
    frame.index.name = data.index.name if isinstance(data, pd.DataFrame) else None
    return frame.loc[output_mask]


def rate_signals(data: pd.DataFrame) -> pd.DataFrame:
    """Rate a single-ticker frame or a multi-ticker frame with a Ticker column."""
    if not isinstance(data, pd.DataFrame) or data.empty:
        return rate_ticker(data if isinstance(data, pd.DataFrame) else pd.DataFrame())
    ticker_column = next((name for name in ("Ticker", "ticker") if name in data.columns), None)
    if ticker_column is None:
        return rate_ticker(data)

    rated = []
    for _, group in data.groupby(ticker_column, sort=False, dropna=False):
        rated.append(rate_ticker(group))
    return pd.concat(rated).sort_values([ticker_column], kind="stable") if rated else rate_ticker(data)


def rate_signals_window(data: pd.DataFrame, start_date=None, end_date=None) -> pd.DataFrame:
    """Windowed variant that retains causal state but formats only requested rows."""
    if not isinstance(data, pd.DataFrame) or data.empty:
        return rate_ticker_window(data if isinstance(data, pd.DataFrame) else pd.DataFrame(), start_date, end_date)
    ticker_column = next((name for name in ("Ticker", "ticker") if name in data.columns), None)
    if ticker_column is None:
        return rate_ticker_window(data, start_date, end_date)
    rated = [
        rate_ticker_window(group, start_date, end_date)
        for _, group in data.groupby(ticker_column, sort=False, dropna=False)
    ]
    return pd.concat(rated).sort_values([ticker_column], kind="stable") if rated else rate_ticker_window(data, start_date, end_date)


__all__ = ["rate_ticker", "rate_signals", "rate_signals_window"]
