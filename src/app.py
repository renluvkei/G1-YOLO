"""Streamlit interface for viewing the latest YOLO stock rating."""

from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import streamlit as st

from signals import rate_ticker, rate_ticker_window


ROOT = Path(__file__).resolve().parents[1]
UNIVERSE_PATH = ROOT / "data" / "universe.csv"
PRICES_PATH = ROOT / "data" / "prices.csv"


@st.cache_data(show_spinner=False)
def load_universe() -> pd.DataFrame:
    """Load the frozen list of tracked stocks."""
    if not UNIVERSE_PATH.exists():
        raise FileNotFoundError(f"Cannot find the stock list at {UNIVERSE_PATH}.")

    universe = pd.read_csv(UNIVERSE_PATH)
    required = {"ticker", "company_name"}
    missing = required - set(universe.columns)
    if missing:
        raise ValueError(f"The stock list is missing columns: {sorted(missing)}")

    universe = universe.dropna(subset=["ticker"]).copy()
    universe["ticker"] = universe["ticker"].astype(str).str.strip().str.upper()
    universe["company_name"] = universe["company_name"].fillna("").astype(str)
    universe = universe[universe["ticker"] != ""].drop_duplicates("ticker")
    return universe.sort_values("ticker").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def load_prices(file_path: Path, file_version: tuple[int, int]) -> pd.DataFrame:
    """Load saved daily prices created by the project data pipeline."""
    # file_version is part of Streamlit's cache key; it changes when the CSV is rewritten.
    if not file_path.exists():
        raise FileNotFoundError

    prices = pd.read_csv(file_path)
    required = {"Ticker", "Date", "Adj_Close", "Volume"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"The saved price file is missing columns: {sorted(missing)}")

    prices["Ticker"] = prices["Ticker"].astype(str).str.strip().str.upper()
    return prices


def show_rating(rating: str) -> None:
    """Show the returned rating without changing its meaning."""
    if rating == "Breakout":
        st.success(f"Rating: {rating}")
    elif rating == "Watch" or rating.startswith("Breakout (repeat"):
        st.warning(f"Rating: {rating}")
    else:
        st.info(f"Rating: {rating}")


def _display_number(value, precision: int = 2) -> str:
    number = pd.to_numeric(value, errors="coerce")
    return f"{number:,.{precision}f}" if pd.notna(number) else "N/A"


def _rule_card(number: int, title: str, passed: bool | None, detail: str) -> str:
    state = "Unavailable" if passed is None else "Passed" if passed else "Failed"
    state_class = "unavailable" if passed is None else "passed" if passed else "failed"
    return (
        f'<article class="rule-card">'
        f'<div class="rule-kicker">RULE {number}</div>'
        f'<h3>{html.escape(title)}</h3>'
        f'<div class="rule-state {state_class}">{state}</div>'
        f'<p>{html.escape(detail)}</p>'
        "</article>"
    )


@st.cache_data(show_spinner=False)
def market_rating_counts(
    prices: pd.DataFrame, ticker_symbols: tuple[str, ...]
) -> tuple[dict[str, int], int, int]:
    """Count the latest saved-data rating for each tracked ticker."""
    counts = {"Breakout": 0, "Watch": 0, "No Signal": 0}
    evaluated = 0
    skipped = 0
    grouped_histories = prices.groupby("Ticker", sort=False)

    for symbol in ticker_symbols:
        if symbol not in grouped_histories.indices:
            skipped += 1
            continue
        history = grouped_histories.get_group(symbol)
        latest_date = pd.to_datetime(history["Date"], errors="coerce").max()
        if pd.isna(latest_date):
            skipped += 1
            continue
        try:
            ratings = rate_ticker_window(
                history, start_date=latest_date, end_date=latest_date
            )
        except ValueError:
            skipped += 1
            continue
        if ratings.empty:
            skipped += 1
            continue

        rating = str(ratings.iloc[-1]["rating"])
        if rating.startswith("Breakout"):
            counts["Breakout"] += 1
        elif rating == "Watch":
            counts["Watch"] += 1
        else:
            counts["No Signal"] += 1
        evaluated += 1

    return counts, evaluated, skipped


def main() -> None:
    st.set_page_config(page_title="YOLO Stock Ratings", layout="wide")

    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(ellipse at 10% 0%, #17253a 0%, #0b1220 42%);
            color: #e7edf5;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1440px;
            padding: 2.25rem 2.5rem 3rem;
        }
        h1 {
            color: #f4f7fb;
            letter-spacing: -0.04em;
            font-weight: 720;
        }
        h2, h3 {
            color: #eaf0f8;
            letter-spacing: -0.025em;
        }
        p, [data-testid="stCaptionContainer"] {
            color: #9aa9bd;
        }
        [data-testid="stSelectbox"] [role="combobox"] {
            border-radius: 0.7rem;
            background: #131e2e;
        }
        [data-testid="stAlert"] {
            border: 1px solid #26364b;
            border-radius: 0.8rem;
            background: #121d2d;
        }
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.9rem;
            margin: 1.25rem 0 1.5rem;
        }
        .kpi-card {
            min-height: 118px;
            padding: 1.05rem 1.2rem;
            border: 1px solid #26364b;
            border-radius: 0.9rem;
            background: linear-gradient(145deg, #152236, #101a29);
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.14);
        }
        .kpi-label, .rule-kicker {
            color: #91a2b8;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
        }
        .kpi-value {
            margin-top: 0.55rem;
            color: #f4f7fb;
            font-size: clamp(1.25rem, 2vw, 1.8rem);
            font-weight: 700;
            letter-spacing: -0.035em;
            overflow-wrap: anywhere;
        }
        .kpi-detail {
            margin-top: 0.3rem;
            color: #91a2b8;
            font-size: 0.84rem;
        }
        .rating-breakout { color: #5bd6a2; }
        .rating-watch { color: #f2c66d; }
        .rating-neutral { color: #aebbd0; }
        .rule-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 0.8rem 0 1rem;
        }
        .rule-card {
            padding: 1rem 1.05rem;
            border: 1px solid #26364b;
            border-radius: 0.85rem;
            background: #111c2b;
        }
        .rule-card h3 {
            margin: 0.5rem 0 0.6rem;
            font-size: 1.02rem;
        }
        .rule-card p {
            margin: 0.55rem 0 0;
            color: #a6b3c5;
            font-size: 0.86rem;
            line-height: 1.5;
        }
        .rule-state {
            display: inline-block;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
        }
        .rule-state.passed {
            color: #70e0b2;
            background: rgba(37, 166, 117, 0.16);
        }
        .rule-state.failed {
            color: #ff9c9c;
            background: rgba(203, 77, 77, 0.16);
        }
        .rule-state.unavailable {
            color: #c0cad8;
            background: rgba(131, 149, 174, 0.16);
        }
        @media (max-width: 850px) {
            [data-testid="stMainBlockContainer"] { padding: 1.4rem 1rem 2rem; }
            .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .rule-grid { grid-template-columns: 1fr; }
        }
        @media (max-width: 520px) {
            .kpi-grid { grid-template-columns: 1fr; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.caption("FIN1209  /  MARKET SIGNALS")
    st.title("YOLO Breakout Quality Rater")
    st.caption("Saved-data analytics for the tracked Financials universe · Educational use only, not financial advice.")

    try:
        universe = load_universe()
    except (OSError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not load the tracked stock list: {exc}")
        return

    if universe.empty:
        st.warning("The tracked stock list is empty.")
        return

    companies = universe.set_index("ticker")["company_name"].to_dict()
    with st.container(border=True):
        st.markdown("#### Select a stock")
        ticker = st.selectbox(
            "Tracked stock",
            options=universe["ticker"].tolist(),
            format_func=lambda symbol: (
                f"{symbol}  ·  {companies[symbol]}" if companies[symbol] else symbol
            ),
            label_visibility="collapsed",
        )

    try:
        price_file = PRICES_PATH.stat()
        file_version = (price_file.st_mtime_ns, price_file.st_size)
        prices = load_prices(PRICES_PATH, file_version)
    except FileNotFoundError:
        st.warning(
            "No saved price history was found. From the project folder, run "
            "`python src/download_prices.py`, then reopen or refresh this page."
        )
        return
    except (OSError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not load saved price history: {exc}")
        return

    ticker_prices = prices.loc[prices["Ticker"] == ticker].copy()
    if ticker_prices.empty:
        st.warning(
            f"No saved price history is available for {ticker}. "
            "Check `data/data_quality_report.csv` after running the downloader."
        )
        return

    try:
        latest = rate_ticker(ticker_prices)
    except ValueError as exc:
        st.error(f"Could not calculate the rating for {ticker}: {exc}")
        return
    if latest.empty:
        st.warning(f"No usable dated price rows are available for {ticker}.")
        return

    result = latest.iloc[-1]
    rating = str(result["rating"])
    reason = str(result["reasons"])
    short_reason = reason.partition(" Values:")[0].strip()
    rating_date = pd.Timestamp(latest.index[-1])

    adjusted_close = pd.to_numeric(result.get("Adj_Close"), errors="coerce")
    close_text = f"${adjusted_close:,.2f}" if pd.notna(adjusted_close) else "N/A"
    company = companies.get(ticker, "")
    rating_class = (
        "rating-breakout"
        if rating.startswith("Breakout")
        else "rating-watch"
        if rating == "Watch"
        else "rating-neutral"
    )
    kpis = [
        ("Selected stock", ticker, company, ""),
        ("Adjusted close", close_text, "Latest saved session", ""),
        ("YOLO rating", rating, "Current strategy result", rating_class),
        ("Rating date", f"{rating_date:%d %b %Y}", "Latest saved market session", ""),
    ]
    kpi_html = "".join(
        '<div class="kpi-card">'
        f'<div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="kpi-value {tone}">{html.escape(value)}</div>'
        f'<div class="kpi-detail">{html.escape(detail)}</div>'
        "</div>"
        for label, value, detail, tone in kpis
    )
    st.markdown(f'<div class="kpi-grid">{kpi_html}</div>', unsafe_allow_html=True)

    st.markdown("### Price history")
    history_range = st.radio(
        "Historical range",
        options=("1M", "3M", "6M", "1Y", "ALL"),
        horizontal=True,
        label_visibility="collapsed",
        key="price_history_range",
    )
    price_chart = latest[["Adj_Close", "sma_50", "resistance_20"]].copy()
    price_chart = price_chart.apply(pd.to_numeric, errors="coerce")
    price_chart = price_chart.rename(
        columns={
            "Adj_Close": "Adjusted close",
            "sma_50": "50-day SMA",
            "resistance_20": "20-session resistance",
        }
    )
    if history_range != "ALL":
        months = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12}[history_range]
        start_date = price_chart.index.max() - pd.DateOffset(months=months)
        price_chart = price_chart.loc[price_chart.index >= start_date]
    if price_chart["Adjusted close"].notna().any():
        st.line_chart(price_chart, height=360)
        st.caption("Indicators are calculated from full saved history; the range changes only what is displayed.")
    else:
        st.info("There are no valid adjusted-close values to plot for this stock.")

    st.markdown("### Trading volume")
    volume_chart = latest[["Volume", "avg_volume_20"]].copy()
    volume_chart = volume_chart.apply(pd.to_numeric, errors="coerce").rename(
        columns={"Volume": "Daily volume", "avg_volume_20": "Prior 20-session average"}
    )
    if volume_chart["Daily volume"].notna().any():
        st.line_chart(volume_chart, height=260)
        st.caption("The average line uses the strategy's prior 20-session volume average.")
    else:
        st.info("There are no valid volume values to plot for this stock.")

    st.markdown("### Rule assessment")
    if not bool(result.get("eligible", False)):
        unavailable_detail = short_reason or "The existing strategy output marks this rule as unavailable."
        rule_cards = [
            _rule_card(number, title, None, unavailable_detail)
            for number, title in (
                (1, "Resistance breakout"),
                (2, "Trend confirmation"),
                (3, "Volume confirmation"),
            )
        ]
    else:
        close_value = _display_number(result.get("Adj_Close"))
        resistance_value = _display_number(result.get("resistance_20"))
        sma_value = _display_number(result.get("sma_50"))
        sma_lag_value = _display_number(result.get("sma_50_lag_10"))
        volume_value = _display_number(result.get("Volume"), 0)
        avg_volume_value = _display_number(result.get("avg_volume_20"), 0)
        ratio_value = _display_number(result.get("volume_ratio"), 2)
        rule_cards = [
            _rule_card(
                1,
                "Resistance breakout",
                bool(result["rule1_resistance_break"]),
                f"Adjusted close ${close_value} vs. prior 20-session resistance ${resistance_value}; requires a first close above that resistance.",
            ),
            _rule_card(
                2,
                "Trend confirmation",
                bool(result["rule2_trend_up"]),
                f"Adjusted close must be above the 50-day SMA ${sma_value}, and the SMA must be rising vs. its value 10 sessions earlier (${sma_lag_value}).",
            ),
            _rule_card(
                3,
                "Volume confirmation",
                bool(result["rule3_volume_confirms"]),
                f"Daily volume {volume_value} vs. prior 20-session average {avg_volume_value} ({ratio_value}×); threshold is 1.5×.",
            ),
        ]
    st.markdown(
        f'<div class="rule-grid">{"".join(rule_cards)}</div>',
        unsafe_allow_html=True,
    )
    st.caption(short_reason)

    st.markdown("### Market overview")
    ticker_symbols = tuple(universe["ticker"].tolist())
    counts, evaluated, skipped = market_rating_counts(prices, ticker_symbols)
    st.caption(
        f"Latest calculated ratings for {evaluated} of {len(ticker_symbols)} tracked stocks. "
        "Repeat breakout states are grouped under Breakout."
    )
    if evaluated:
        overview_columns = st.columns(3)
        for column, label, color in zip(
            overview_columns,
            ("Breakout", "Watch", "No Signal"),
            ("#5bd6a2", "#f2c66d", "#aebbd0"),
        ):
            with column:
                st.markdown(
                    f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
                    f'<div class="kpi-value" style="color:{color}">{counts[label]}</div>'
                    f'<div class="kpi-detail">stocks</div></div>',
                    unsafe_allow_html=True,
                )
        overview_chart = pd.DataFrame(
            {"Stocks": [counts["Breakout"], counts["Watch"], counts["No Signal"]]},
            index=["Breakout", "Watch", "No Signal"],
        )
        st.bar_chart(overview_chart, height=220)
    else:
        st.info("A market overview is unavailable because no tracked stocks have usable saved data.")
    if skipped:
        st.caption(f"{skipped} tracked stock(s) were omitted because saved history was missing or invalid.")

    st.caption("Ratings and charts use saved data only. This educational project is not financial advice.")


if __name__ == "__main__":
    main()
