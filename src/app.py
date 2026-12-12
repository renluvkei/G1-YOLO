"""Streamlit interface for viewing the latest YOLO stock rating."""

from __future__ import annotations

import html
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from signals import rate_ticker, rate_ticker_window


ROOT = Path(__file__).resolve().parents[1]
UNIVERSE_PATH = ROOT / "data" / "universe.csv"
PRICES_PATH = ROOT / "data" / "prices.csv"

PALETTE = {
    "background": "#F5F3FF",
    "card": "#FFFFFF",
    "secondary_background": "#EDEBFA",
    "primary_accent": "#A5B4FC",
    "secondary_accent": "#93C5FD",
    "headings": "#27324A",
    "text": "#334155",
    "secondary_text": "#718096",
    "borders": "#E2E0F0",
    "passed": "#A8CDB5",
    "watch": "#F2D58A",
    "failed": "#E8A6B0",
}

RATING_CATEGORIES = ("Breakout", "Watch", "No Signal")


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
def latest_stock_ratings(
    prices: pd.DataFrame, stock_details: tuple[tuple[str, str], ...]
) -> tuple[pd.DataFrame, int]:
    """Return latest calculated ratings and prices for the tracked stocks."""
    rows = []
    skipped = 0
    grouped_histories = prices.groupby("Ticker", sort=False)

    for symbol, company_name in stock_details:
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

        row = ratings.iloc[-1]
        rating = str(row["rating"])
        category = (
            "Breakout" if rating.startswith("Breakout")
            else "Watch" if rating == "Watch"
            else "No Signal"
        )
        rows.append(
            {
                "Ticker": symbol,
                "Company name": company_name,
                "Latest adjusted close": pd.to_numeric(
                    row.get("Adj_Close"), errors="coerce"
                ),
                "Current YOLO rating": rating,
                "Rating category": category,
                "Rating date": ratings.index[-1],
            }
        )

    return pd.DataFrame(rows), skipped


@st.cache_data(show_spinner=False)
def market_rating_counts(
    prices: pd.DataFrame, ticker_symbols: tuple[str, ...]
) -> tuple[dict[str, int], int, int]:
    """Keep the existing market-count output contract for callers."""
    ratings, skipped = latest_stock_ratings(
        prices, tuple((symbol, "") for symbol in ticker_symbols)
    )
    count_series = (
        ratings["Rating category"].value_counts().reindex(RATING_CATEGORIES, fill_value=0)
        if not ratings.empty
        else pd.Series(0, index=RATING_CATEGORIES, dtype="int64")
    )
    counts = {category: int(count_series[category]) for category in RATING_CATEGORIES}
    return counts, len(ratings), skipped


def _select_screener_stock() -> None:
    selection = st.session_state.get("stock_screener")
    if selection is None:
        return
    rows = selection.selection.rows
    tickers = st.session_state.get("screener_tickers", ())
    if rows and rows[0] < len(tickers):
        st.session_state["selected_ticker"] = tickers[rows[0]]


def _pastel_chart(chart):
    return (
        chart.configure(background=PALETTE["card"], font="Inter")
        .configure_view(stroke=PALETTE["borders"])
        .configure_axis(
            labelColor=PALETTE["secondary_text"],
            titleColor=PALETTE["text"],
            domainColor=PALETTE["borders"],
            tickColor=PALETTE["borders"],
            gridColor=PALETTE["borders"],
            labelFont="Inter",
            titleFont="Inter",
        )
        .configure_legend(
            labelColor=PALETTE["text"],
            titleColor=PALETTE["text"],
            labelFont="Inter",
            titleFont="Inter",
        )
    )


def main() -> None:
    st.set_page_config(page_title="YOLO Stock Ratings", layout="wide")

    st.markdown(
        """
        <style>
        html, body, [class*="st-"], input, button, textarea {
            font-family: Inter, "Segoe UI", sans-serif;
        }
        .stApp {
            background: #F5F3FF;
            color: #334155;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1440px;
            padding: 2.25rem 2.5rem 3rem;
        }
        [data-testid="stHeader"] { background: rgba(245, 243, 255, 0.92); }
        h1 {
            color: #27324A;
            letter-spacing: -0.04em;
            font-weight: 720;
        }
        h2, h3 {
            color: #27324A;
            letter-spacing: -0.025em;
        }
        p, label, [data-testid="stCaptionContainer"] {
            color: #64748B;
        }
        [data-testid="stSelectbox"] [role="combobox"] {
            border-radius: 0.75rem;
            border-color: #E2E0F0;
            background: #FFFFFF;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
            border-radius: 0.75rem;
            border-color: #E2E0F0;
            background: #FFFFFF;
        }
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stDataFrame"] {
            border: 1px solid #E2E0F0;
            border-radius: 0.9rem;
            background: #FFFFFF;
            box-shadow: 0 8px 24px rgba(39, 50, 74, 0.06);
        }
        [data-testid="stAlert"] {
            border: 1px solid #E2E0F0;
            border-radius: 0.8rem;
            background: #EDEBFA;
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
            border: 1px solid #E2E0F0;
            border-radius: 0.9rem;
            background: #FFFFFF;
            box-shadow: 0 8px 24px rgba(39, 50, 74, 0.07);
        }
        .kpi-grid .kpi-card:nth-child(4n+1) { border-top: 3px solid #A5B4FC; }
        .kpi-grid .kpi-card:nth-child(4n+2) { border-top: 3px solid #93C5FD; }
        .kpi-label, .rule-kicker {
            color: #64748B;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
        }
        .kpi-value {
            margin-top: 0.55rem;
            color: #27324A;
            font-size: clamp(1.25rem, 2vw, 1.8rem);
            font-weight: 700;
            letter-spacing: -0.035em;
            overflow-wrap: anywhere;
        }
        .kpi-detail {
            margin-top: 0.3rem;
            color: #64748B;
            font-size: 0.84rem;
        }
        .rating-breakout {
            display: inline-block;
            padding: 0.08rem 0.4rem;
            border-radius: 0.35rem;
            color: #466B53;
            background: #E5F0E8;
        }
        .rating-watch {
            display: inline-block;
            padding: 0.08rem 0.4rem;
            border-radius: 0.35rem;
            color: #695116;
            background: #F2D58A;
        }
        .rating-neutral { color: #4F6583; }
        .rule-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 0.8rem 0 1rem;
        }
        .rule-card {
            padding: 1rem 1.05rem;
            border: 1px solid #E2E0F0;
            border-radius: 0.85rem;
            background: #FFFFFF;
            box-shadow: 0 6px 18px rgba(39, 50, 74, 0.05);
        }
        .rule-card h3 {
            margin: 0.5rem 0 0.6rem;
            font-size: 1.02rem;
        }
        .rule-card p {
            margin: 0.55rem 0 0;
            color: #64748B;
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
            color: #27324A;
            background: #A8CDB5;
        }
        .rule-state.failed {
            color: #27324A;
            background: #E8A6B0;
        }
        .rule-state.unavailable {
            color: #53627A;
            background: #EDEBFA;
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
    st.caption(
        "Saved-data analytics for the tracked Financials universe · "
        "Educational use only, not financial advice."
    )

    try:
        universe = load_universe()
    except (OSError, pd.errors.ParserError, ValueError) as exc:
        st.error(f"Could not load the tracked stock list: {exc}")
        return

    if universe.empty:
        st.warning("The tracked stock list is empty.")
        return

    companies = universe.set_index("ticker")["company_name"].to_dict()
    ticker_options = universe["ticker"].tolist()
    if "selected_ticker" not in st.session_state:
        st.session_state["selected_ticker"] = ticker_options[0]
    with st.container(border=True):
        st.markdown("#### Select a stock")
        ticker = st.selectbox(
            "Tracked stock",
            options=ticker_options,
            format_func=lambda symbol: (
                f"{symbol}  ·  {companies[symbol]}" if companies[symbol] else symbol
            ),
            label_visibility="collapsed",
            key="selected_ticker",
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

    stock_details = tuple(
        (symbol, companies.get(symbol, "")) for symbol in ticker_options
    )
    stock_ratings, skipped_stocks = latest_stock_ratings(prices, stock_details)
    with st.container(border=True):
        st.markdown("### Stock screener")
        search_column, ratings_column = st.columns([1.4, 1])
        with search_column:
            search = st.text_input(
                "Search ticker or company",
                placeholder="e.g. PYPL or PayPal",
                key="screener_search",
            )
        with ratings_column:
            selected_categories = st.multiselect(
                "Filter by rating",
                options=RATING_CATEGORIES,
                default=list(RATING_CATEGORIES),
                key="screener_rating_filter",
            )

        screener_rows = stock_ratings.loc[
            stock_ratings["Rating category"].isin(selected_categories)
        ].copy()
        if search.strip():
            search_match = screener_rows["Ticker"].str.contains(
                search.strip(), case=False, na=False
            ) | screener_rows["Company name"].str.contains(
                search.strip(), case=False, na=False
            )
            screener_rows = screener_rows.loc[search_match]
        screener_rows = screener_rows.sort_values("Ticker", kind="stable")
        st.session_state["screener_tickers"] = tuple(screener_rows["Ticker"])

        if screener_rows.empty:
            st.info("No tracked stocks match these search and rating filters.")
        else:
            st.dataframe(
                screener_rows[
                    [
                        "Ticker",
                        "Company name",
                        "Latest adjusted close",
                        "Current YOLO rating",
                    ]
                ],
                hide_index=True,
                width="stretch",
                column_config={
                    "Ticker": st.column_config.TextColumn("Ticker"),
                    "Company name": st.column_config.TextColumn("Company name"),
                    "Latest adjusted close": st.column_config.NumberColumn(
                        "Latest adjusted close", format="$%.2f"
                    ),
                    "Current YOLO rating": st.column_config.TextColumn(
                        "Current YOLO rating"
                    ),
                },
                on_select=_select_screener_stock,
                selection_mode="single-row",
                key="stock_screener",
            )
            st.caption(
                "Select a row to open that stock's detailed analysis. "
                "Click a column heading to sort."
            )
        if skipped_stocks:
            st.caption(
                f"{skipped_stocks} tracked stock(s) were omitted because saved history was missing or invalid."
            )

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
        index=4,
        label_visibility="collapsed",
        key="price_history_range",
    )
    chart_rows = latest
    if history_range != "ALL":
        months = {"1M": 1, "3M": 3, "6M": 6, "1Y": 12}[history_range]
        start_date = latest.index.max() - pd.DateOffset(months=months)
        chart_rows = latest.loc[latest.index >= start_date]

    price_chart = chart_rows[["Adj_Close", "sma_50", "resistance_20"]].copy()
    price_chart = price_chart.apply(pd.to_numeric, errors="coerce").rename(
        columns={
            "Adj_Close": "Adjusted close",
            "sma_50": "50-day SMA",
            "resistance_20": "20-session resistance",
        }
    )
    price_chart.index.name = "Date"
    price_chart = price_chart.reset_index().melt(
        id_vars="Date", var_name="Indicator", value_name="Price"
    ).dropna(subset=["Date", "Price"])
    if not price_chart.empty:
        price_domain = [
            pd.Timestamp(price_chart["Date"].min()).to_pydatetime(),
            pd.Timestamp(price_chart["Date"].max()).to_pydatetime(),
        ]
        price_plot = alt.Chart(price_chart).mark_line(strokeWidth=2.4).encode(
            x=alt.X(
                "Date:T",
                title=None,
                scale=alt.Scale(domain=price_domain, nice=False),
                axis=alt.Axis(format="%b %Y", tickCount=7, labelAngle=0),
            ),
            y=alt.Y("Price:Q", title="Adjusted price (USD)"),
            color=alt.Color(
                "Indicator:N",
                title=None,
                scale=alt.Scale(
                    domain=("Adjusted close", "50-day SMA", "20-session resistance"),
                    range=("#6571C7", "#397DB5", "#54866A"),
                ),
                legend=alt.Legend(orient="top"),
            ),
            tooltip=[
                alt.Tooltip("Date:T", title="Date", format="%d %b %Y"),
                alt.Tooltip("Indicator:N", title="Series"),
                alt.Tooltip("Price:Q", title="Price", format="$,.2f"),
            ],
        ).properties(height=340)
        st.altair_chart(_pastel_chart(price_plot), width="stretch")
        st.caption(
            "Indicators use the full saved history; the range changes only the displayed dates."
        )
    else:
        st.info("There are no valid adjusted-close values to plot for this stock.")

    st.markdown("### Trading volume")
    volume_chart = chart_rows[["Volume", "avg_volume_20"]].copy()
    volume_chart = volume_chart.apply(pd.to_numeric, errors="coerce")
    volume_chart.index.name = "Date"
    volume_chart = volume_chart.reset_index().rename(
        columns={"Volume": "Daily_volume", "avg_volume_20": "Average_volume_20"}
    ).dropna(subset=["Date", "Daily_volume"])
    if not volume_chart.empty:
        volume_domain = [
            pd.Timestamp(volume_chart["Date"].min()).to_pydatetime(),
            pd.Timestamp(volume_chart["Date"].max()).to_pydatetime(),
        ]
        volume_long = volume_chart.melt(
            id_vars="Date", var_name="Series", value_name="Volume"
        ).dropna(subset=["Date", "Volume"])
        volume_long["Series"] = volume_long["Series"].map(
            {
                "Daily_volume": "Daily volume",
                "Average_volume_20": "Prior 20-session average",
            }
        )
        volume_colors = alt.Scale(
            domain=("Daily volume", "Prior 20-session average"),
            range=("#78A9D5", "#8279C9"),
        )
        volume_bars = alt.Chart(volume_long).transform_filter(
            alt.datum.Series == "Daily volume"
        ).mark_bar(
            opacity=0.72, cornerRadiusTopLeft=2, cornerRadiusTopRight=2
        ).encode(
            x=alt.X(
                "Date:T",
                title=None,
                scale=alt.Scale(domain=volume_domain, nice=False),
                axis=alt.Axis(format="%b %Y", tickCount=7, labelAngle=0),
            ),
            y=alt.Y(
                "Volume:Q",
                title="Shares traded",
                axis=alt.Axis(format="~s"),
            ),
            color=alt.Color(
                "Series:N",
                scale=volume_colors,
                legend=alt.Legend(title=None, orient="top"),
            ),
            tooltip=[
                alt.Tooltip("Date:T", title="Date", format="%d %b %Y"),
                alt.Tooltip("Volume:Q", title="Daily volume", format="~s"),
            ],
        )
        volume_average = alt.Chart(volume_long).transform_filter(
            alt.datum.Series == "Prior 20-session average"
        ).mark_line(
            strokeWidth=2.5, strokeDash=[6, 3]
        ).encode(
            x=alt.X(
                "Date:T",
                scale=alt.Scale(domain=volume_domain, nice=False),
                axis=alt.Axis(format="%b %Y", tickCount=7, labelAngle=0),
            ),
            y=alt.Y(
                "Volume:Q",
                title="Shares traded",
                axis=alt.Axis(format="~s"),
            ),
            color=alt.Color(
                "Series:N",
                scale=volume_colors,
                legend=alt.Legend(title=None, orient="top"),
            ),
            tooltip=[
                alt.Tooltip("Date:T", title="Date", format="%d %b %Y"),
                alt.Tooltip(
                    "Volume:Q",
                    title="Prior 20-session average",
                    format="~s",
                ),
            ],
        )
        volume_plot = (
            alt.layer(volume_bars, volume_average)
            .resolve_scale(y="shared")
            .properties(height=250)
        )
        st.altair_chart(_pastel_chart(volume_plot), width="stretch")
        st.caption("The average line uses the strategy's prior 20-session volume average.")
    else:
        st.info("There are no valid volume values to plot for this stock.")

    with st.expander("How YOLO Rating Works", expanded=False):
        st.markdown(
            """
            **Rule 1 — Resistance Breakout**

            The adjusted close moves above the highest adjusted close from the prior 20 trading sessions, and the previous session had not already closed above its own prior-20-session resistance.

            **Rule 2 — Trend Confirmation**

            The adjusted close is above its 50-session simple moving average, and today's 50-session average is above its value 10 sessions earlier.

            **Rule 3 — Volume Confirmation**

            Today's trading volume is at least 1.5 times the average volume of the prior 20 sessions (today is excluded from that average).

            **How the rating is formed**

            A **Breakout** requires all three rules to pass and no already-open five-session scored trade for that ticker. A repeated signal during that cooldown is shown as **Breakout (repeat, open trade)** and is not scored. **Watch** marks a first resistance crossing when Rule 2 or Rule 3 fails, or a rising trend within 2% below resistance without a first crossing. **No signal** applies when neither Watch nor Breakout conditions are met, or when fewer than 60 valid sessions are available.
            """
        )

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
    counts = (
        stock_ratings["Rating category"]
        .value_counts()
        .reindex(RATING_CATEGORIES, fill_value=0)
    )
    st.caption(
        f"Latest calculated ratings for {len(stock_ratings)} of {len(ticker_options)} tracked stocks. "
        "Repeat breakout states are grouped under Breakout."
    )
    overview_columns = st.columns(3)
    for column, label, color_class in zip(
        overview_columns,
        RATING_CATEGORIES,
        ("rating-breakout", "rating-watch", "rating-neutral"),
    ):
        with column:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">{html.escape(label)}</div>'
                f'<div class="kpi-value {color_class}">{int(counts[label])}</div>'
                f'<div class="kpi-detail">stocks</div></div>',
                unsafe_allow_html=True,
            )
    overview_data = pd.DataFrame(
        {"Rating": list(RATING_CATEGORIES), "Stocks": counts.to_list()}
    )
    overview_plot = alt.Chart(overview_data).mark_bar(
        cornerRadiusEnd=7, height=24
    ).encode(
        y=alt.Y(
            "Rating:N",
            sort=list(RATING_CATEGORIES),
            title=None,
            axis=alt.Axis(domain=False, ticks=False, grid=False, labelFontSize=13),
        ),
        x=alt.X(
            "Stocks:Q",
            title="Tracked stocks",
            scale=alt.Scale(domain=[0, max(1, int(counts.max()))], nice=False),
            axis=alt.Axis(tickMinStep=1),
        ),
        color=alt.Color(
            "Rating:N",
            title=None,
            scale=alt.Scale(
                domain=RATING_CATEGORIES,
                range=("#7482D2", "#9B7926", "#527CA2"),
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("Rating:N", title="Rating"),
            alt.Tooltip("Stocks:Q", title="Stocks", format="d"),
        ],
    ).properties(height=180)
    st.altair_chart(_pastel_chart(overview_plot), width="stretch")
    if skipped_stocks:
        st.caption(f"{skipped_stocks} tracked stock(s) were omitted because saved history was missing or invalid.")

    st.caption("Ratings and charts use saved data only. This educational project is not financial advice.")


if __name__ == "__main__":
    main()
