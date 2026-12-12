# G1-YOLO — 4-Minute Video Presentation Script

**Prepared by:** Jasmine (`jasminejane232`)

**Script status:** Complete. Video production remains in progress under [Issue #16](https://github.com/renluvkei/G1-YOLO/issues/16).

## 1. Introduction and Problem (0:00–0:25)

Ever wonder how investors spot stocks about to jump in value?

Guessing on stocks is dangerous. So our team built G1-YOLO, short for You Only Long Once. It's an educational tool that finds potential breakout opportunities by looking at stock prices and trading volume.

It uses saved market data, so its ratings aren’t live trading signals.

## 2. Strategy and Indicators (0:25–1:10)

We use three technical indicators to evaluate stocks.

Our approach draws on Lim’s *Handbook of Technical Analysis*. We look for a price breakout supported by an upward trend and stronger-than-usual trading volume. The 20-, 50-, and 1.5-times settings are choices our team made.

One: the 20-day resistance break. The adjusted closing price must rise above the highest adjusted close from the previous 20 trading sessions. We count only the first close above that level.

Two: the 50-day moving average. The stock must trade above that average, and the average itself must be higher than it was 10 trading sessions earlier.

Three: volume confirmation. Current trading volume needs to hit at least 1.5 times the average volume from the previous 20 trading sessions.

A stock gets a Breakout rating only when all three conditions are met. If any condition is missing, it doesn’t get a Breakout rating.

## 3. How the Program Works (1:10–1:55)

Here's how our program works.

The program uses saved price and volume data for 77 S&P 500 Financials stocks. The current data snapshot ends December 10, 2026; it isn’t live.

We process that information and calculate technical indicators from it.

Each stock gets evaluated and sorted into one of three categories.

Breakout means all three conditions are met.

Watch means the stock looks promising but doesn't meet all breakout requirements. It either broke resistance but failed the trend or volume requirement, or is in an uptrend and within 2% below resistance.

No Signal means it doesn't qualify based on our strategy.

Users get consistent, predefined conditions to evaluate stocks instead of guessing with manual analysis.

The Streamlit screen shows the latest rating in the saved data and explains the result. A separate dashboard displays the stock chart, resistance level, moving average, volume comparison, and the results of each rule.

## 4. Team Contributions (1:55–2:15)

Our team divided the work across development, testing, and the video.

Kien and Carlin built the interfaces. Michaela worked on the ratings, while Kellie and Jaleisha handled the data. Shaira and Joana worked on backtesting, and Keren focused on the strategy, reviews, and quality assurance. Gracie handled the backend and project records. Jasmine prepared the script, Nur handled the recording, and Al and Stephen worked on video editing.

## 5. Live Demonstration (2:15–3:15)

Here's the G1-YOLO application in action.

We've got the app running. You can browse the available stock data and pick one of the 77 stocks to analyze.

Once you run it, the program evaluates the three technical indicators using saved data through December 10, 2026.

Watch what happens. You get a rating back: Breakout, Watch, or No Signal.

Along with that rating, you see why. Which conditions were met and which weren't. Users know exactly what influenced the result.

You're seeing the strategy work through an actual program using saved market data.

**Screen recording:** Show the app running, select a stock, display its latest rating in the saved data, and explain the results. Keep the educational disclaimer visible on screen.

## 6. Backtesting Results and Conclusion (3:15–4:00)

Our backtesting results show how the strategy performed. We used historical stock market data and compared it with a buy-and-hold baseline.

The test covered November 11 through December 10, 2026, across 21 US trading sessions. It produced three Breakout calls: two completed and one still pending. One of the two completed calls was profitable after the assumed 0.10% cost, giving us a 50% win rate: one win out of two completed calls.

Average net return was −0.33% at 0.10% cost and −0.43% at 0.20% cost. For context, an equal-weight buy-and-hold portfolio of the same 77 stocks returned −6.63% over the period.

These figures use different measures, and two completed calls are far too few to establish reliable performance.

G1-YOLO brings programming and technical analysis together. It makes stock evaluation more organized and systematic.

Thanks for watching.
