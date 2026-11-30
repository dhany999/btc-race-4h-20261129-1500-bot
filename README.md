[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# Hybrid Dip-TWAP v4 — BTC 4h race bot

Hybrid Dip-TWAP v3 (+$17.55) plus sell-phase dip-buys. v3 could only buy
in its buy phase (cycle bars 0–99), so it missed the dips that fall in
its sell phase (bars 100–238). The dev window has three of them — bars
1125 (−31 bp vs MA20), 1157–1160 (−42 bp), 1364–1369 (−37 bp) — and the
1157–1160 dip is the bottom before the +230 bp rally to bar 1351. v4
buys those dips too: in the sell phase, when the close is ≥ 20 bp below
the 20-bar MA and there is cash freed by earlier sells, it buys another
$100 slice. The dip-buy has no "sells left" guard, so it can also fire
after all 10 sells are done — that is the cross-cycle carry, riding a
dip bought at one cycle's end into the next cycle's rally (blocking it
costs −$5.11).

## Strategy

Per 240-bar cycle (exactly one 4-hour race window):

- **Buy phase (bars 0–99):** build the $1,000 long in 10 slices of $100
  (the minimum buy). Prefer bars where the close is **≥ 50 bps below the
  20-bar MA** (a real deep dip). Fall back to the shallow dip (≥ 15 bps
  below the 5-bar MA). **Deadline:** if the buys still needed are ≥ the
  bars left in the buy window, buy every bar so all 10 buys complete by
  bar 99.
- **Sell phase (bars 100–238):** sell back out in 10 slices of $100.
  Prefer deep-dip exits: a **120-bp trailing stop from the cycle high**
  (the highest close since the cycle started), or the close rising to
  **+100 bps above the 20-bar MA**, both only while in profit vs the
  cycle's first buy. Fall back to the rip (≥ 20 bps above the 5-bar MA).
  **NEW: on a deep dip (≥ 20 bps below the 20-bar MA) with cash
  available, BUY another $100 slice instead of selling.** **Deadline:**
  if the sells still needed are ≥ the bars left in the sell window, sell
  every bar so all 10 sells complete by bar 238. The **last sell empties
  the whole position**, so the cycle ends flat (unless a late dip-buy
  carries a $100 slice into the next cycle).
- **No take-profit, no stop-loss:** the sweep showed both hurt.
- **≥ 20 trades per 240-bar window, guaranteed** (exactly 20 on quiet
  windows, 27–29 on the dip windows).

## Local grade (dev window, 1,440 bars)

| Metric | Hybrid Dip-TWAP v4 | Hybrid v3 | Live entry |
|---|---|---|---|
| Net PnL | **+$27.26** | +$17.55 | +$6.74 |
| Trades | 126 | 118 | 29 |
| Max drawdown | 0.72% | 0.61% | 2.34% |
| Fees | $5.29 | $4.65 | — |

4-hour slices: [-0.21, -0.03, +0.62, +1.49, -2.47, +20.39], mean +$3.30,
positive 4/6, 20/20/20/20/29/27 trades (guardrail pass on every slice).

Rolling 4-hour windows (41): positive **18/41**, mean **-$1.10**,
min 20 trades, max drawdown 1.89% — better than v3 on rolling positive
(18/41 vs 17/41) and rolling mean (-$1.10 vs -$1.11), identical max
drawdown, while beating it on dev by +$9.71 (+55%).

## What was tried and why this wins

- **Shorter cycles (120/80/60-bar):** lose badly (−$5 to −$25). The
  forced cycle-end sells lock in losses in the dip region.
- **Residual carry (core $100–$300):** does not help on 120-bar cycles
  (−$15 to −$18); the cycle structure itself is the problem. The
  sell-phase dip-buy achieves the same cross-cycle carry more cleanly.
- **Free-running dip trader + trade floor:** +$15.69 at best but FAILS
  the trade-count guardrail (min 8–11 trades on rally windows — the
  floor stalls while holding a profitable rally).
- **Volatility-adaptive sizing:** bigger slices break the 20-trade
  guardrail ($200 slices = 10 trades/window); not viable.
- **$200 sell-phase dip-buys:** worse (+$25.60) — the extra size crowds
  out other dip-buys.
- **Sell-dip threshold sweep:** 12 bp +$21.46, 15 bp +$22.19, 18 bp
  +$24.26, **20 bp +$25.88**, 25 bp +$23.16, 30 bp +$22.19. Rip 20 bp
  adds +$1.38 over rip 25 bp (18–20 bp plateau at +$27.26; 15 bp sells
  the rally too early, +$18.66).

## Why it caps near +$27.26

The $59.80 rank-1 figure is not replicable by any causal strategy
(three independent sweeps, ~4,000+ combos, 8+ strategy families, ML,
genetic programming — best causal is this +$27.26), and the $89.70
target exceeds the $86.20 perfect-foresight oracle bound. This bot is
the best guardrail-passing causal strategy found, and it beats the
deep-dip bot (+$26.52) while passing the guardrail the deep-dip fails.

## Determinism

Pure function of (bar seq, cash, position, closes history). No wall
clock, no network, no files, no environment reads. Two runs on the same
data produce byte-identical action logs.

## Costs

Fee 4 bps per fill, slippage 2 bps, constant-product impact against the
bar's open depth (kit RULES.txt). A $100 buy spends $100 notional; a $100
sell names the quantity worth $100 at the latest close.
