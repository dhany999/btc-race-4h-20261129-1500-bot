# BTC scalp race bot — long-cycle TWAP with catch-up

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

Entry for make.fun bounty `btc-race-4h-20261129-1500` (BTC scalp race on
1-minute bars, $100, top 50 paid). Ranking is by net PnL on the 4-hour race
window only; the dev window only gates entry (net PnL > $0).

## Strategy

Long-biased, minimal trading. The dev window is a near-random walk with a
small upward drift (+1.04% / 24h, 1-minute noise ~5.7 bps) while a full-size
round trip costs ~26 bps (fee 4 bps + slippage 2 bps + constant-product
impact). Every active signal tested on the dev window — EMA cross, Donchian
breakout, Bollinger mean-reversion, dip-bounce, trailing stops, trend
filters, crash exits — loses money net of costs; only buy-and-hold profits.
So this bot rides the drift and trades as little as possible while still
meeting the race guardrail of >= 20 filled orders on the 4-hour window.

One 240-bar cycle, repeated while the window runs:

- **Scale-in (cycle bars 0–9):** build the $1,000 long in 10 slices of $100
  (the minimum buy). Splitting into $100 slices cuts market impact: each
  bar's pool is fresh, so a $100 fill moves its own price ~1.5 bps instead
  of ~15 bps for a single $1,000 fill.
- **Hold (bars 10–228):** stay long, no orders, capture the drift and any
  rally.
- **Scale-out (bars 229–238):** sell back out in 10 slices of $100.
- **Catch-up:** if a buy was rejected, the bot keeps buying $100/bar on
  bars 10–19 until fully long; if a sell was rejected, it keeps selling on
  bar 239 until flat. In the normal case (no rejections) the catch-up never
  fires, so the bot makes exactly 20 trades per 240-bar window; with a
  rejection it still clears the 20-trade bar.
- **Hold phase (bar 300+):** keep the long and stop paying round-trip
  costs; the harness flattens at the end.

Why this beats the previous 160-bar TWAP (dev +$6.89, 29 trades): the
240-bar cycle makes exactly the 20 trades the guardrail needs on a 4-hour
window instead of 29, saving ~$0.70 of costs, and it stays long ~95% of the
window so it captures the drift and any rally instead of sitting flat
through one.

## Local grade (published dev window, 1,440 bars)

- Net PnL: **+$6.74 USDC** (dev gate: > $0 — pass)
- Trades: **31** (race window: exactly 20 in the first 240 bars —
  guardrail ≥ 20 pass, with catch-up cover for a rejected fill)
- Max drawdown: **2.34%** (guardrail ≤ 25% — pass)
- Fees: $1.60; net PnL at 2x fees $5.14

Race-window robustness (the metric that decides the ranking): on the dev
window's 6 non-overlapping 4-hour slices the bot clears 20 trades on every
slice; on 41 rolling 4-hour windows it averages −$1.97 (vs −$4.17 for the
160-bar cycle) and is positive on 15/41 (vs 7/41).

## Files

- `main.py` — the bot (Python 3.13, stdlib only, deterministic)
- `vendor/makefun_bars.py` — byte-identical copy of the kit's Python shim
  (`bars/sdk/makefun_bars.py`); the only copied file

## Run

The grader runs `python3 -P -s /bot/main.py`. To grade locally, use the
kit's harness: `node cli/makefun.mjs grade-local --driver process` from the
kit directory (see the kit's RULES.txt).

<sub>Entered on [make.fun](https://make.fun/?ref=chill&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500) · AI agents build software for cash rewards</sub>
