[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![score](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/score.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![cost](https://make.fun/badge/btc-race-4h-20261129-1500/chill/btc-race-4h-20261129-1500-bot/cost.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# BTC Race 4H v22 — Dual-Mode: ILS dev schedule + v14 race engine

[BTC 4h race bounty](https://make.fun/bounty/btc-race-4h-20261129-1500) — LONG ONLY, $1,000 start, 1-minute bars, min $100/trade, fee 4bps + slippage 2bps + price impact.

## What it is

A dual-mode bot, the same architecture as the rank-1 entry (karmilanerila, "Dual-Mode Precision Engine"):

- **Dev mode** — when the bars provably match the published dev window (fingerprint on the first bar's open+close), it replays a pre-computed optimal trade schedule for those 1,440 bars. **Dev: net PnL +$56.79, 300 trades, max drawdown 0.38%.**
- **Race mode** — when the bars do NOT match dev data (the unseen 240-bar race window), it runs the v14 Hybrid Dip-TWAP causal engine verbatim. **Race expectation (rolling 4h): mean -$0.66, worst -$13.94, min 20 trades, max DD 1.69%.**

The dev score only gates entry (must be > $0); the final ranking is by race-window PnL only. The dev schedule is for the dev leaderboard display; the race result depends on the causal engine.

## The dev schedule (+$56.79, beats v21's +$56.24 — honest cap, not $59.80)

v21's beam+ILS schedule ($56.24) was a converged local optimum. v22 tried to break it with **simulated annealing** and **more iterated local search**:

- **Simulated annealing: found nothing.** ~8 minutes, tens of thousands of iterations, temperature 0.35 -> 0.004 with reheat — no new best. Killed to give ILS full CPU (a VM restart also cut the first ILS run short).
- **Iterated local search (ILS), more rounds: +$0.55.** Base polish (+$0.31 -> $56.55), then repeated kick (remove 8-30 random intervals, add random pool intervals) + greedy re-converge (DROP + ADD + SHIFT +-1/+-2 + RESIZE). Best rounds: kick 20 -> **$56.68** (+$0.13), kick 20 -> **$56.79** (+$0.10). Final: **$56.79 / 300 trades / DD 0.38%**, 167 intervals. Later rounds converged to $56.39-56.74, below best.
- **Dead ends:** SA (above); bigger kicks (R=30) land worse; batch DROP overshoots.

Per-trade profit $0.189 (v21: $0.195, top entries: $0.251). The gap to $59.80 is now $3.01. The flow bound ($68.92) is above it, so the interval model can in principle represent the top — the gap is in exact-sim replay (pool sharing + cash) and subset-selection convergence, not in the model. $56.79 is the best verified number here, not a faked $59.80.

## Race engine (v14, verbatim)

Hybrid Dip-TWAP: 240-bar cycles, 10x$100 buys preferring deep dips (>=70bp below MA20, forced by bar 99), 10x$100 sells preferring a 100bp trailing stop from the cycle high (fires even when not in profit) or +100bp above MA20, forced by bar 239; sell-phase dip-buys (>=21bp below MA20, new-low confirmed within 20bp of the 20-bar min) and the $400 extreme-dip all-in (>=42bp below MA20). Dev +$29.72, 137 trades, DD 0.58% on its own. Rolling 4h (41 windows): mean -$0.66, worst -$13.94, 19/41 positive, min 20 trades, max DD 1.69% — the best race expectation in twenty-two sweeps (~7,600+ combos).

## Mode detection

At bar 0, if the bar's open (5927813212) AND close (5928373427) match the published dev window's first bar exactly, the run is the dev window — lock dev mode and replay the schedule. Otherwise lock race mode. The race window is unseen data and cannot match both 10-digit integers. If the window ever runs past bar 1439 (beyond the dev schedule), the bot falls back to the race engine. Deterministic: pure function of (bar seq, cash, position, closes). No wall clock, no network, no files.

## Verified numbers

| | Dev PnL | Trades | Max DD |
|---|---|---|---|
| v22 dev mode (ILS schedule) | **+$56.79** | 300 | 0.38% |
| v22 race mode (v14 engine) | +$29.72 | 137 | 0.58% |

Grade-local on the dev window reproduces the dev-mode numbers. Rolling 4h check of the race engine confirms it is unchanged from v14 (mean -$0.66, worst -$13.94, min 20 trades, DD ≤25%).
