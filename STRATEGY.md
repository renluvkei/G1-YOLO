# Strategy card: YOLO Breakout Quality Rater

**Educational project, not financial advice.**

**Status: DRAFT.** The numbers below are proposed. After the team approves them, date this card and freeze it before running the official test. Any later change must be recorded as a new, dated version, and the test must be rerun from the start.

**Course source:** Lim, M. A. (2016). *The Handbook of Technical Analysis*. Wiley. Page numbers below refer to that book, as taught in FIN1209 Chapters 2 and 4 to 8.

## What the program does

The program evaluates each stock once per US trading day after the market close, using data available through that close. It assigns one rating: **Breakout**, **Watch**, or **No signal**. Only Breakout is a scored buy call. A Breakout requires Rules 1, 2, and 3 to all hold on the same day.

## Rule 1: Resistance break

**Name:** First close above the 20-day high close.

**Rationale:** A prior peak can act as a barrier that has held price back. A close through that level suggests the selling at that level has been absorbed and the move may continue. The course's price-confirmation rule says a signal counts once price breaks a level such as prior resistance.

**Source:** Lim (2016): a breakout is price getting through a level such as a prior peak (FIN1209 Chapter 5, citing pp. 130, 143, 148); price confirmation by breaching prior support or resistance (p. 241, FIN1209 Chapter 8); the trigger must be price action (pp. 241, 256). The 20-day window is our own choice.

**Parameters:**

- Resistance on day *t* is the highest adjusted close in the 20 trading sessions before *t*; day *t* is excluded.
- Rule 1 fires when the adjusted close on day *t* is above that resistance and the adjusted close on day *t−1* was not above its own 20-session resistance.
- This is a first-crossing rule: if the first crossing occurs without all three rules passing, a later close that remains above resistance does not create another Rule 1 signal for that crossing.
- Why 20: about one trading month, a short-term barrier that fits a five-session holding period. This is our choice, not a number from the book.

**Example:** The prior 20-session high close is $50.00. Yesterday's close was $49.60, not above its own resistance; today's close is $50.40. Rule 1 fires.

## Rule 2: Trend up

**Name:** Larger trend up (above a rising 50-day average).

**Rationale:** Breakouts in the direction of the larger trend may be more reliable than breakouts against it. The course recommends trading with the larger trend and describes moving averages as spreading apart and whipsawing less during a trending phase.

**Source:** Lim (2016): trade with the larger trend (p. 255, FIN1209 Chapter 8); trading in the direction of the trend is easier and safer (pp. 151–152, FIN1209 Chapter 5); moving-average behaviour across market phases (Figures 4.20 and 4.21, FIN1209 Chapter 4); uptrend as higher highs and higher lows (p. 126, FIN1209 Chapters 2 and 5). The 50-day and 10-day periods are our own choices.

**Parameters:** Both conditions must hold:

- Today's adjusted close is above the 50-day simple moving average (SMA) of adjusted closes, including today's close.
- Today's 50-day SMA is higher than the 50-day SMA 10 trading sessions earlier.
- Why 50 and 10: 50 sessions is our chosen medium-term trend measure; 10 sessions checks that it rose over about two trading weeks. These are our choices, not numbers from the book.

**Example:** Today's close is $50.40, today's 50-day SMA is $47.10, and the 50-day SMA 10 sessions earlier was $46.30. Rule 2 fires.

## Rule 3: Volume confirms

**Name:** Volume confirmation (1.5× average volume).

**Rationale:** Under Dow Theory, volume should expand in the direction of the trend. Volume counts shares traded; it does not tell us whether buyers outnumbered sellers. Higher volume on a breakout day is treated as increased participation in the move. A breakout on thin volume has less participation behind it and is expected to fail more often.

**Source:** Lim (2016): volume must confirm the trend (FIN1209 Chapter 2, tenet six); rising volume measures participation (pp. 173–174, FIN1209 Chapter 6); a bullish bar is more reliable when it closes near its high on high volume (p. 212, FIN1209 Chapter 7). The 1.5× threshold is our own choice.

**Parameters:**

- The signal day's volume must be at least 1.5 times the average volume of the 20 trading sessions before the signal day. The signal day is excluded from the average.
- Why 1.5×: our chosen threshold is clearly above normal activity without requiring an extreme spike that could make signals very rare. This is our choice, not a number from the book.

**Example:** Average volume over the prior 20 sessions is 10.0 million shares; today's volume is 16.2 million (1.62×). Rule 3 fires.

## Combining rules

- **Breakout (buy call, scored):** Rules 1, 2, and 3 all hold on the same day.
- **Watch (not scored):** Rule 1 holds but Rule 2 or Rule 3 fails; or Rule 2 holds, the close is at or below resistance, and (resistance − close) / resistance ≤ 0.02. Since the close must be at or below resistance, this means it is no more than 2% below resistance.
- **No signal (not scored):** All other cases.

**Cooldown, one call per breakout:** From a Breakout's signal day through its exit day, that stock cannot produce another scored call. If Rules 1–3 all hold again during that period, show **“Breakout (repeat, open trade)”** with the reason, but do not count it as a new call.

Every rating displays its reasons, including which rules passed or failed and the relevant values.

## What counts as a win

- **Entry:** The adjusted open on the next trading session after the signal day.
- **Exit:** The adjusted close on the fifth trading session after entry, counting the entry session as day 1. This is day *t+5* when the signal day is *t*.
- **Net return:** Exit adjusted close divided by entry adjusted open, minus 1, minus the assumed round-trip cost *c = 0.001* (0.10%).
- **Win:** Net return is greater than zero.
- **Cost sensitivity:** Report the same results with *c = 0.002* (0.20%). Both costs are assumptions; daily data cannot measure actual execution costs.
- **Pending:** If the exit has not occurred by the final run's data cutoff, mark the call pending and exclude it from the win-rate and average-return calculations. Report the pending count.

## Reported metrics

For the official test, report:

- The exact first and last signal dates in the test window and the final run/data-cutoff date.
- The number of eligible stock-days: stock-days with enough history to calculate all three rules.
- The number of scored Breakout calls and the number still pending.
- Win rate and average net return per completed call at both cost assumptions.
- The number of completed calls used in each calculation.
- **Base rate:** Among eligible stock-days in the same stocks and signal-date window with a complete five-session outcome by the final run, the share whose net return—using the same next-session entry, fifth-session exit, and cost formula—is above zero. Report the number of completed stock-days in this denominator; stock-days without a complete outcome remain pending and are not counted.
- **Buy-and-hold baseline:** An equal-weight portfolio of every stock in the frozen universe, measured from the adjusted close on the trading session immediately before the first day of the official signal window through the adjusted close on the last day of that window, minus one assumed 0.10% round-trip cost. Use the same fixed dates for every stock; do not anchor the period to the first Breakout call. Report the dates and portfolio return.

The official signal window is the 21 US trading sessions immediately before the team's final run, as specified in the starter-pack backtesting guidance. Print its exact start and end dates. Signals are evaluated only within that window; data after the window may be used to resolve their five-session outcomes if it is available by the final run. Any calls still unresolved at the final run are pending.

Any longer historical run (for example, the prior six months) uses the same frozen rules and is reported separately as a separate analysis. It does not replace the official test.

## Stock universe

Before testing, decide and freeze the ticker list, its source, and the date captured; save the list in the repository. The proposed universe is all S&P 500 Financials constituents. Use the captured membership list for the test. Applying today's constituents to older periods creates survivorship bias; disclose this in RESULTS.md.

## Fundamentals caution

This strategy uses price and volume only. It does not use fundamentals such as earnings, revenue, or ratios, so restated fundamentals cannot leak into the test.
