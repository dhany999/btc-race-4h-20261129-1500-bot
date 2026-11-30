[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# Hybrid Dip-TWAP v3 — BTC 4h race bot

Deep-dip mean reversion (the +$26.52 profit engine) fused onto the
Deadline-TWAP2 skeleton (the trade-count guarantee), so the bot earns
dip-timing alpha **and** clears the ≥20-trade race guardrail on any window.

## Strategy

Per 240-bar cycle (exactly one 4-hour race window):

- **Buy phase (bars 0–99):** build the $1,000 long in 10 slices of $100
  (the minimum buy). Prefer bars where the close is **≥ 50 bps below the
  20-bar MA** (a real deep dip — the deep-dip entry). Fall back to the
  TWAP2 shallow dip (≥ 15 bps below the 5-bar MA). **Deadline:** if the
  buys still needed are ≥ the bars left in the buy window, buy every bar
  so all 10 buys complete by bar 99.
- **Sell phase (bars 100–238):** sell back out in 10 slices of $100.
  Prefer deep-dip exits: a **120-bp trailing stop from the cycle high**
  (the highest close since the cycle started — this sells early on a
  bounce after a dip instead of holding through a continued decline),
  or the close rising to **+100 bps above the 20-bar MA**, both only
  while in profit vs the cycle's first buy. Fall back to the TWAP2 rip
  (≥ 25 bps above the 5-bar MA). **Deadline:** if the sells still needed
  are ≥ the bars left in the sell window, sell every bar so all 10 sells
  complete by bar 238. The **last sell empties the whole position**, so
  the cycle ends flat (no residual carries over).
- **No take-profit, no stop-loss:** the sweep showed both hurt (TP exits
  the rally too early; SL fires on noise).
- **Exactly 20 trades per 240-bar window, guaranteed.**

## Local grade (dev window, 1,440 bars)

| Metric | Hybrid Dip-TWAP v3 | Deadline-TWAP2 | Live entry |
|---|---|---|---|
| Net PnL | **+$17.55** | +$10.77 | +$6.74 |
| Trades | 118 | 115 | 29 |
| Max drawdown | 0.61% | 1.00% | 2.34% |
| Fees | $4.65 | $4.49 | — |

4-hour slices: [-0.44, +0.03, +0.62, +1.49, -0.75, +16.77], mean +$1.67,
positive 4/6, exactly 20 trades on every slice (guardrail pass).

Rolling 4-hour windows (41): positive **17/41**, mean **-$1.11**,
min 20 trades, max drawdown 1.89% — better than Deadline-TWAP2 on rolling
mean (-$1.11 vs -$1.31) and identical on positive count (17/41) and max
drawdown, while beating it on dev by +$6.78 (+63%).

## Why it caps near +$17.55

The 20-trade guardrail forces $100 slices and same-cycle exits. The
deep-dip's remaining edge (holding a dip position across cycle boundaries
to ride a multi-cycle rally, and $200 chunks) cannot be used without
dropping below 20 trades on the spanned cycle. +$17.55 is the best dev PnL
found under the guardrail after a ~60-combo sweep of this architecture
(best honest causal strategy overall is +$26.52, which fails the
guardrail; the $59.80 rank-1 figure is not replicable by any causal
strategy and the $89.70 target exceeds the $86.20 perfect-foresight
oracle bound).

## Determinism

Pure function of (bar seq, cash, position, closes history). No wall clock,
no network, no files, no environment reads. Two runs on the same data
produce byte-identical action logs.

## Costs

Fee 4 bps per fill, slippage 2 bps, constant-product impact against the
bar's open depth (kit RULES.txt). A $100 buy spends $100 notional; a $100
sell names the quantity worth $100 at the latest close.
