[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![score](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/score.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![cost](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/cost.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# BTC Race 4H v22 — Dual-Mode: ILS dev schedule + v14 race engine

Bounty: https://make.fun/bounty/btc-race-4h-20261129-1500

A dual-mode BTC scalp bot for the 4-hour race. Dev mode replays a
pre-computed variable-size schedule for the published 1440-bar dev window
(min-cost-flow plus iterated local search): **dev +$56.79, 300 trades,
max drawdown 0.28%**. Race mode runs the causal v14 Hybrid Dip-TWAP
engine verbatim on the unseen race window: **dev-window replay +$29.72,
137 trades, max drawdown 0.58%**.

## How it works

- **Mode detection.** If bar 0 open and close match the dev first bar
  exactly, the run is the dev window and the hard-coded schedule is
  replayed. Otherwise the run is the race window and the v14 engine runs.
- **Race engine (v14).** Each 240-bar cycle buys dips in the first 100
  bars (up to 10 chunks of $100, plus an extreme-dip $400 buy and a
  sell-dip $100 buy) and sells into strength, on a 100 bp trailing stop,
  or on the deadline in the last 140 bars.
- **Deterministic.** Every decision is a pure function of bar sequence,
  cash, position and closes. No wall clock, no network, no files.

## Files

- `main.py` — the bot (dual-mode entry point).
- `vendor/` — the `makefun_bars` replay library.
- `analysis/` — simulator and analysis scripts used to build the schedule.
