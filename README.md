[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/dhany999/btc-race-4h-20261129-1500-bot/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

# Hybrid Dip-TWAP v12 — BTC 4h race bot

Hybrid Dip-TWAP v11 (+$29.65) plus ONE deadline change: **SELL_LAST
238 → 239**, the last bar of the 240-bar cycle. v11 forced the final
sells by bar 238, leaving bar 239 idle; on dev the forced sells in
cycles 0–3 land one bar later (231–239 instead of 230–238) and sell
into slightly higher closes on the end-of-window drift-up, gaining
+$0.07. **Dev +$29.72, 137 trades, DD 0.58%** — the best causal,
guardrail-passing entry found in twelve sweeps. SELL_LAST 240 was
tried and FAILS the 20-trade guardrail (min 19 trades — the cycle
resets before the last sell can fire), so 239 is the boundary.

## Strategy

Per 240-bar cycle (exactly one 4-hour race window):

- **Buy phase (bars 0–99):** build the $1,000 long in 10 slices of $100
  (the minimum buy). Prefer bars where the close is **≥ 70 bps below the
  20-bar MA** (a real deep dip). Fall back to the shallow dip (≥ 15 bps
  below the 5-bar MA). **Deadline:** if the buys still needed are ≥ the
  bars left in the buy window, buy every bar so all 10 buys complete by
  bar 99. **Before buying, if the bot holds a carry position (bought on
  a sell-phase dip in an earlier cycle) and the close is ≥ 37 bps above
  the 20-bar MA, sell one $100 slice of the carry into the rip instead
  of buying.**
- **Sell phase (bars 100–239):** sell back out in 10 slices of $100.
  Prefer deep-dip exits: a **120-bp trailing stop from the cycle high**
  (the highest close since the cycle started), or the close rising to
  **+100 bps above the 20-bar MA**, both only while in profit vs the
  cycle's first buy. Fall back to the rip (≥ 20 bps above the 5-bar
  MA). On a deep dip (**≥ 21 bps below the 20-bar MA**) **AND within
  20 bps of the 20-bar local minimum** with cash available, **BUY
  another $100 slice** instead of selling (the v11 new-low-confirmed
  dip-buy; the bought qty is tracked as carry). **On a VERY deep dip
  (≥ 40 bps below the 20-bar MA) with ≥ $400 cash, BUY a $400 slice
  instead** (the v7 extreme-dip all-in; checked before the normal
  dip-buy, so the $400 replaces the $100 on that bar). **Deadline:** if
  the sells still needed are ≥ the bars left in the sell window, sell
  every bar so all 10 sells complete by bar 239 — the last bar of the
  cycle. The **last sell empties the whole position**, so the cycle
  ends flat (except carry bought after the last sell, which rides into
  the next cycle).
- **No take-profit, no stop-loss:** the sweep showed both hurt.
- **Exactly 20 trades per 240-bar window, guaranteed** (more when dips
  appear).

## Local grade (dev window, 1,440 bars)

| Metric | Hybrid Dip-TWAP v12 | Hybrid v11 | Hybrid v7 | Live entry |
|---|---|---|---|---|
| Net PnL | **+$29.72** | +$29.65 | +$29.42 | +$6.74 |
| Trades | 137 | 137 | 137 | 29 |
| Max drawdown | 0.58% | 0.57% | 0.57% | 2.34% |
| Fees | $5.85 | $5.85 | $5.85 | — |

4-hour slices: [-0.20, +0.12, +0.67, +1.43, -2.18, +20.84], mean +$3.45,
positive 4/6, 20/20/20/20/26/27 trades (guardrail pass on every slice).

Rolling 4-hour windows (41): positive **18/41**, mean **-$1.05**,
min 20 trades, max drawdown 1.89%, worst window -$17.85 (vs -$17.95
for v11) — identical trade counts and drawdown to v11 on every rolling
metric, better on dev (+$0.07, +0.2%) and on the worst window.

## What was tried for v12 (and what lost)

~100 configs on top of v11, in three rounds (full results in
analysis/RESULTS.md):

- **Stacking on v11:** open-price dip trigger LOSES (+$11.12–29.65);
  profit-gated early-exit NO-OP (+$29.65 — gate never fires while up);
  buy-phase new-low gate LOSES (+$28.71 at every window/threshold);
  gating the xdip NO-OP (+$29.65 — bar 1159 IS the 20-bar min); Kelly
  sizing on dip-buys LOSES (+$28.26).
- **New-low WINDOW (10/15/30/40-bar):** LOSES (+$29.48 at 10/15-bar,
  +$23.27 at 30/40-bar — the longer min sits lower, so the gate blocks
  good dip-buys). 20-bar is the peak.
- **Fresh-low gate (min set within last N bars, replacing the distance
  gate):** LOSES BADLY (+$18.57–24.79). The distance gate is the right
  form.
- **xdip:** size $300 +$29.57, $500 +$29.59; bps 38/42 no-op; cap $2000
  no-op.
- **dip20 / selldip / dip5 grids:** dip20 65 ties +$29.65, 75/80 lose;
  selldip 20 +$29.48, 22/23 lose; dip5 20 ties, 10 loses.
- **Structural:** buy-phase $400 front-load LOSES and FAILS the trade
  guardrail (min 14 trades); last-sell-not-emptying LOSES (+$27.20);
  $200 rally-sell LOSES (+$27.69); $200 dip-buy at the exact low LOSES
  (+$28.71); phase boundaries buy_last 89 +$9.44 / 109 +$22.90,
  sell_last 228 +$28.67 — **only sell_last 239 WINS (+$29.72)**.
- **Stacks on 239:** every no-op knob (dip20 65, newlow conf 15/25/30,
  open 30bp, trail 100, gate_xdip, xdip_bps 38, down-exit, dip5 20)
  stays bit-identical at +$29.722364. SELL_LAST 240 FAILS the guardrail
  (min 19 trades).

## Honest caveat

The +$0.07 over v11 is a one-bar deadline shift — the same sawtooth
class as v11's dip20 70 (+$0.06): one set of forced sells at slightly
better prices, not a generalizable edge (rolling mean is even slightly
worse, -$1.05 vs -$1.03). It is deterministic, stacks additively with
v11's two gains, and passes every guardrail, so it is kept — but it
should not be mistaken for a new edge. The principled part of this
entry remains v11's new-low gate (+$0.17, plateau 15–35bp).

## Why it caps near +$29.72

The 20-trade guardrail forces $100 slices and same-cycle exits. The
$59.80 rank-1 figure is not replicable by any causal strategy (twelve
independent sweeps, ~5,100+ combos, 10+ strategy families, ML, genetic
programming, DP-oracle reverse-engineering, event-driven architecture,
100+ v12 stacking/window/structural variations — best causal is this
+$29.72), and the $89.70 target exceeds the $86.20 perfect-foresight
oracle bound (exact all-in oracle: $40.80).

## Determinism

Pure function of (bar seq, cash, position, closes history). No wall clock,
no network, no files, no environment reads. Two runs on the same data
produce byte-identical action logs (verified: two full-dev runs of the
actual main.py give identical PnL/trades/DD to 6 decimals).

## Costs

Fee 4 bps per fill, slippage 2 bps, constant-product impact against the
bar's open depth (kit RULES.txt). A $100 buy spends $100 notional; a $100
sell names the quantity worth $100 at the latest close.
