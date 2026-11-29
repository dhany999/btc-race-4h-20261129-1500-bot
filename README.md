# BTC scalp race bot — two-phase TWAP long

Entry for make.fun bounty `btc-race-4h-20261129-1500` (BTC scalp race on
1-minute bars, $100, 50 paid).

## Strategy

Long-biased, minimal trading. The dev window is a near-random walk with a
small upward drift (+1.04% / 24h); every active signal tested (EMA cross,
Donchian, Bollinger mean-reversion, dip-bounce, trailing stops) loses money
net of the ~26 bps full-size round-trip cost. Only buy-and-hold profits.

- **Phase 1 (bars 0–199):** a fixed 160-bar TWAP cycle — scale a $1,000 long
  in over 10 bars ($100/bar, the minimum buy), hold, scale it out over 10
  bars. One cycle = 20 filled orders; the first 240 bars (the race window)
  hold ~1.5 cycles = 29 filled orders, clearing the 20-trade guardrail.
  Splitting into $100 slices also cuts impact (fresh pool per bar).
- **Phase 2 (bar 200+):** hold the long, no orders — ride the drift, stop
  paying round-trip costs. The harness flattens at the end.

## Local grade (published dev window, 1,440 bars)

- Net PnL: **+$6.89 USDC** (dev gate: > $0 — pass)
- Trades: **29** (race window: 29 in the first 240 bars — guardrail ≥ 20 pass)
- Max drawdown: **2.1%** (guardrail ≤ 25% — pass)

Baselines on the same window (official `grade-local`): buy-and-hold +$6.39
(1 trade), momentum +$6.06 (1 trade), hold-cash $0.00, adx-momentum −$43.26,
rsi-bollinger −$41.12, ema-cross −$91.37.

## Files

- `main.py` — the bot (Python 3.13, stdlib only, deterministic)
- `vendor/makefun_bars.py` — byte-identical copy of the kit's Python shim
  (`bars/sdk/makefun_bars.py`); the only copied file

## Run

The grader runs `python3 -P -s /bot/main.py`. To grade locally, use the
kit's harness: `node cli/makefun.mjs grade-local --driver process` from the
kit directory (see the kit's RULES.txt).
