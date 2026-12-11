# Team file

This file is the single source of truth for your onboarding answers and current status. Any member's AI agent should be able to read this file and know exactly where your team is.

## Team

- Team name: Group 1
- Repository link: https://github.com/renluvkei/G1-YOLO
- Project name: G1-YOLO
- Project board: https://github.com/users/renluvkei/projects/2 (public; linked to this repo; issues #13-#17 added)

## Members and roles

| Member | Primary role | Secondary role (if any) |
|---|---|---|
| Kien (`kiensabio11`) | Frontend | |
| Carlin (`annecarlin`) | Frontend | |
| Michaela (`michaeladelacruz0803-lab`) | Backend | |
| Stephen (`soriastephen17-sys`) | Video/presentation (editing) | |
| Kellie (`kelliejuinioo-source`) | Data pipeline | |
| Jaleisha (`jaleishagayya-bot`) | Data pipeline | |
| Shaira (`shairadatucan`) | Backtesting/analytics | |
| Joana (`joanagallardo`) | Backtesting/analytics | |
| Jasmine (`jasminejane232`) | Video/presentation (script) | |
| Nur (`nurahmad0528-ship-it`) | Video/presentation (recording) | |
| Al (`acgalario80-byte`) | Video/presentation (editing) | |
| Keren (`renluvkei`) | PR reviewer/QA | |
| Gracie (`artozagracie-bot`) | Backend | |

Update this as the project goes, it should match your commit and pull request history by submission time.
## Idea

- Program name: YOLO: You Only Long Once

- One-sentence summary: A breakout quality rater that checks whether a US stock breakout has trend and volume confirmation.
- What the program calls: “Breakout” (buy) on the first close above the highest close of the previous 20 sessions, when the broader trend is up and volume confirms. “Watch” and “no signal” are not scored. Define trend and volume thresholds before the test; allow only one scored call per ticker during each five-session holding window.
- What counts as a "win": Enter at the next US session adjusted open and exit at the fifth session adjusted close. A win is a gross return greater than 0.10%, treating 0.10% as an assumed round-trip cost; net return = gross return minus 0.10%. Keep signals whose five-session outcome is incomplete as pending and exclude them from scoring.
- Report alongside: win rate, breakout-call count, average net five-session return, and a sensitivity result using 0.20% assumed round-trip costs.
- Comparisons: five-session base rate across all eligible stock-days using the same return threshold, plus an equal-weight buy-and-hold portfolio over the same universe and calendar test period.
- Test window: the pack’s last 21 US trading days before the final run; report exact scored dates and exclude pending outcomes.

## Data

- Stocks tracked: All S&P 500 Financials constituents; freeze and save the membership list before the earliest test window.
- Data source: yfinance (free daily OHLCV data; no API key)

## Current checkpoint

- Last completed checkpoint (see `docs/checkpoints.md`): Official backtest/scorecard (Issue #14, PR #34) and both ratings interfaces (Issue #15, PRs #35 and #36).
- Next step: Complete the project video (Issue #16), then run submission QA (Issue #17) before submitting.

## Onboarding status

- [x] Repository link confirmed (public, accessible to all members)
- [x] Team and project named
- [x] Members and roles assigned
- [x] Idea chosen
- [x] "What counts as a win" decided
- [x] Stocks and data source chosen
- [x] Starter files (TEAM.md, STRATEGY.md, ROLES.md, RESULTS.md) copied to the root of the team repo, not a subfolder
- [x] docs/ copied into team repo
- [x] Skills copied into team repo
- [x] First commit made on main (README with the disclaimer line)
- [x] Branch protection set on main
- [x] Task board set up
- [x] First pull request opened
















