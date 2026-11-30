[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# Hybrid Dip-TWAP v5 — BTC 4h race bot

Hybrid Dip-TWAP v4 (+$27.26) plus BUY-PHASE RALLY SELLS, so a carry
position bought on a sell-phase dip is sold into the rally top during
the next cycle's buy phase instead of riding back down. The sell-dip
threshold is also tightened 20 -> 21 bps.

## Strategy

Per 240-bar cycle (exactly one 4-hour race window):

- **Buy phase (bars 0–99):** build the $1,000 long in 10 slices of $100
  (the minimum buy). Prefer bars where the close is **≥ 50 bps below the
  20-bar MA** (a real deep dip). Fall back to the shallow dip (≥ 15 bps
  below the 5-bar MA). **Deadline:** if the buys still needed are ≥ the
  bars left in the buy window, buy every bar so all 10 buys complete by
  bar 99. **NEW: before buying, if the bot holds a carry position
  (bought on a sell-phase dip in an earlier cycle) and the close is
  ≥ 37 bps above the 20-bar MA, sell one $100 slice of the carry into
  the rip instead of buying.**
- **Sell phase (bars 100–238):** sell back out in 10 slices of $100.
  Prefer deep-dip exits: a **120-bp trailing stop from the cycle high**
  (the highest close since the cycle started), or the close rising to
  **+100 bps above the 20-bar MA**, both only while in profit vs the
  cycle's first buy. Fall back to the rip (≥ 20 bps above the 5-bar
  MA). On a deep dip (**≥ 21 bps below the 20-bar MA**) with cash
  available, **BUY another $100 slice** instead of selling (the v4
  sell-phase dip-buy; the bought qty is tracked as carry). **Deadline:**
  if the sells still needed are ≥ the bars left in the sell window,
  sell every bar so all 10 sells complete by bar 238. The **last sell
  empties the whole position**, so the cycle ends flat (except carry
  bought after the last sell, which rides into the next cycle).
- **No take-profit, no stop-loss:** the sweep showed both hurt.
- **Exactly 20 trades per 240-bar window, guaranteed** (more when dips
  appear).

## Local grade (dev window, 1,440 bars)

| Metric | Hybrid Dip-TWAP v5 | Hybrid v4 | Live entry |
|---|---|---|---|
| Net PnL | **+$28.52** | +$27.26 | +$6.74 |
| Trades | 140 | 126 | 29 |
| Max drawdown | 0.57% | 0.72% | 2.34% |
| Fees | $5.85 | $5.29 | — |

4-hour slices: [-0.21, +0.03, +0.62, +1.49, -2.47, +20.57], mean +$3.34,
positive 4/6, 20/20/20/20/29/27 trades (guardrail pass on every slice).

Rolling 4-hour windows (41): positive **18/41**, mean **-$1.09**,
min 20 trades, max drawdown 1.89% — identical to v4 on every rolling
metric, better on dev (+$1.26, +4.6%) and on dev drawdown (0.57% vs
0.72%).

## What was tried for v5 (and what lost)

- **Tiered dip sizes** ($150/$200/$300 on deeper dips): LOSE (best
  +$25.70). Bigger dip-buys crowd out other dip-buys.
- **Entry-based trailing stop**: LOSES badly (+$10–14). The cycle-high
  trail is the right reference.
- **Two-stage trail** (tighten after +100bp profit): LOSES (+$22–24).
- **Dip-buy position cap** ($1050/$1100/$1200): no effect, cash binds.
- **Finer threshold sweep**: selldip 21 beats 20 by +$0.27 (22 drops to
  +$23.93); buy_rip_sell 37–38 is the peak (+$28.52; 35–36: +$28.24,
  40: +$28.07, 45: +$27.81).

## Why it caps near +$28.52

The 20-trade guardrail forces $100 slices and same-cycle exits. The
$59.80 rank-1 figure is not replicable by any causal strategy (four
independent sweeps, ~4,100+ combos, 8+ strategy families, ML, genetic
programming — best causal is this +$28.52), and the $89.70 target
exceeds the $86.20 perfect-foresight oracle bound.

## Determinism

Pure function of (bar seq, cash, position, closes history). No wall clock,
no network, no files, no environment reads. Two runs on the same data
produce byte-identical action logs.

## Costs

Fee 4 bps per fill, slippage 2 bps, constant-product impact against the
bar's open depth (kit RULES.txt). A $100 buy spends $100 notional; a $100
sell names the quantity worth $100 at the latest close.
