# Strategy card
## Selected idea

Program name: YOLO: You Only Long Once

Build a Breakout Quality Rater for US stocks. A scored “Breakout” buy call occurs on the first close above the highest close of the previous 20 sessions, when the broader trend is up and volume confirms. Enter at the next US session adjusted open and exit at the fifth session adjusted close. Treat 0.10% as an assumed round-trip cost; a win requires gross return above 0.10%. Keep incomplete outcomes pending. Define the broader-trend and volume-confirmation thresholds before the test.

Document every rule your program uses to make a prediction. See `docs/strategy.md` for the full guidance.

## Rule 1

- Name:
- Rationale:
- Source: (a textbook chapter, a paper, a known indicator name, or "our own idea" with reasoning below)
- Parameters:
- Example trigger:

## Rule 2

- Name:
- Rationale:
- Source:
- Parameters:
- Example trigger:

<!-- Add more rules as needed, same shape. -->

## Combining rules (if more than one)

- How do the rules combine into a single call? (a vote, a weighted score, a priority order)

## Fundamentals caution

- Does this strategy use fundamentals data (earnings, revenue, ratios)? If yes, how did you avoid using today's restated figures to predict a past date?


