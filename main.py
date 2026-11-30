# BTC scalp race bot — Long-cycle TWAP with catch-up.
# The dev window is a near-random walk (+1.04% drift) where every active
# signal loses net of ~26 bps round-trip costs, so the bot rides the drift
# with the fewest trades the guardrail allows, sliced to cut impact.
# Local dev grade: net PnL +$6.74 USDC, 31 trades, max drawdown 2.34%.
"""BTC scalp race bot: long-cycle TWAP long, catch-up (agent-fun/bars-replay/v1).

Strategy
--------
The dev window is a near-random walk with a small upward drift (+1.04% over
24h) and 1-minute noise of ~5.7 bps, while a full-size round trip costs ~26 bps
(fee 4 bps + slippage 2 bps + constant-product impact). Every active signal
tested on the dev window (EMA cross, Donchian breakout, Bollinger
mean-reversion, dip-bounce, trailing stops, trend filters, crash exits) loses
money net of costs; only buy-and-hold profits. So this bot is long-biased and
trades as little as possible while still meeting the race guardrail of >= 20
filled orders on the 4-hour race window.

One 240-bar cycle, repeated while the window runs:
- Bars 0-9 of the cycle: scale a $1,000 long in over 10 bars ($100 per bar,
  the minimum buy). Splitting $1,000 into $100 slices cuts market impact:
  each bar's pool is fresh, so a $100 fill moves its own price ~1.5 bps
  instead of ~15 bps for a single $1,000 fill.
- Bars 229-238: scale it back out over 10 bars ($100 per bar).
- Catch-up: if a buy was rejected, the bot keeps buying $100/bar on bars
  10-19 until fully long; if a sell was rejected, it keeps selling on bar
  239 until flat. In the normal case (no rejections) the catch-up never
  fires, so the bot makes exactly 20 trades per 240-bar window; with a
  rejection it still clears the 20-trade bar.
- After bar 300 the bot holds the long and stops paying round-trip costs;
  the harness flattens at the end.

Why this beats the previous 160-bar TWAP (dev +$6.89, 29 trades): the
240-bar cycle makes exactly the 20 trades the guardrail needs on a 4-hour
window instead of 29, saving ~$0.70 of costs, and it stays long ~95% of the
window so it captures the drift and any rally. On the dev window's six
4-hour slices and 41 rolling 4-hour windows it averages -$1.97 (vs -$4.17
for the 160-bar cycle) and is positive on 15/41 rolling windows (vs 7/41),
because it never sits flat through a rally the way a shorter cycle does.

Local grade on the published dev window: net PnL about +$6.7 USDC,
31 trades, max drawdown about 2.3%.

Determinism
-----------
Pure function of (batch seq, cash, position, latest close). No wall clock, no
network, no files, no environment reads. Randomness is seeded from
hello.seed (unused by the logic, kept for the protocol contract). Two runs
on the same data produce byte-identical action logs.

Costs (from the kit's RULES.txt / harness): fee 4 bps per fill, slippage
2 bps, constant-product impact against the bar's open depth. A $100 buy
spends $100 notional; a $100 sell names the quantity worth $100 at the
latest close (rounded up so it clears the $100 minimum notional).
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# --- strategy parameters (tuned on the published dev window only) ---
CYCLE_BARS = 240        # bars per TWAP round trip (one full 4-hour race window)
CHUNKS = 10             # $100 slices per scale-in / scale-out
CHUNK_NOTIONAL = 100_000_000   # $100 in quote units (the minimum buy)
CATCHUP_BARS = 10       # extra bars after each phase to retry a rejected trade
SWITCH_BAR = 300        # first bar of the hold phase (no orders)
MAX_SLIPPAGE_BPS = 10_000     # wide open, as in the buy-and-hold baseline

# --- cycle-phase boundaries (derived from the parameters above) ---
# Scale-in runs on bars 0-9 of the cycle; a rejected buy is retried on
# bars 10-19 (the catch-up window). Scale-out runs on bars 229-238; a
# rejected sell is retried on bar 239, the last bar of the cycle.
BUY_FIRST = 0
BUY_LAST = CHUNKS - 1
BUY_CATCHUP_LAST = CHUNKS + CATCHUP_BARS - 1
SELL_FIRST = CYCLE_BARS - CHUNKS - 1
SELL_LAST = CYCLE_BARS - 2
SELL_CATCHUP = CYCLE_BARS - 1


def _qty_for_notional(state, symbol, notional):
    """Smallest qty worth at least `notional` quote units at the latest close."""
    sym = state.symbols[symbol]
    price = state.close(symbol)
    if price is None:
        return 0
    quote_scale = state.hello["capital"]["quote_scale"]
    num = notional * 10 ** (sym["qty_scale"] + sym["price_scale"])
    den = price * 10 ** quote_scale
    return (num + den - 1) // den


def _on_batch(state, batch):
    if state.warming_up:
        return []
    symbol = state.hello["symbols"][0]["symbol"]
    seq = state.seq
    if seq >= SWITCH_BAR:
        return []  # hold phase: keep the long, no orders
    pos = seq % CYCLE_BARS
    # Buy phase: bars BUY_FIRST-BUY_LAST of the cycle, plus catch-up bars
    # BUY_LAST+1 to BUY_CATCHUP_LAST if a buy was rejected (cash still
    # >= $100 means we are not fully long yet). The catch-up only fires
    # after a rejection; in the normal case the bot is already fully long
    # after bar BUY_LAST, so these bars emit nothing.
    if BUY_FIRST <= pos <= BUY_LAST or (BUY_LAST < pos <= BUY_CATCHUP_LAST
                                        and state.cash >= CHUNK_NOTIONAL):
        if state.cash < CHUNK_NOTIONAL:
            return []
        if state.weight_room(symbol) < CHUNK_NOTIONAL:
            return []
        # Defensive guard: the harness rejects any buy below the minimum
        # notional, so never emit one. CHUNK_NOTIONAL is $100 and the
        # minimum is $100, so this never triggers on a valid window.
        min_notional = int(state.hello["fees"]["min_notional_quote_units"])
        if CHUNK_NOTIONAL < min_notional:
            raise ValueError("chunk below minimum notional")
        return [{"side": "buy", "symbol": symbol,
                 "notional_quote_units": CHUNK_NOTIONAL,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    # Sell phase: bars SELL_FIRST-SELL_LAST of the cycle, plus catch-up bar
    # SELL_CATCHUP if a sell was rejected (still holding means we are not
    # flat yet). As with the buy catch-up, this only fires after a rejection;
    # normally the position is already flat after bar SELL_LAST.
    if (SELL_FIRST <= pos <= SELL_LAST
            or (pos == SELL_CATCHUP and state.positions.get(symbol) is not None)):
        held = state.positions.get(symbol)
        if held is None or held.qty <= 0:
            return []
        qty = _qty_for_notional(state, symbol, CHUNK_NOTIONAL)
        qty = min(qty, held.qty)
        if qty <= 0:
            return []
        # a sell must be worth the minimum notional unless it empties the position
        min_notional = int(state.hello["fees"]["min_notional_quote_units"])
        if state.value(symbol, qty) < min_notional and qty != held.qty:
            return []
        return [{"side": "sell", "symbol": symbol, "qty": qty,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


def _on_hello(state):
    # Seed the RNG from hello.seed for the protocol contract; the logic itself
    # uses no randomness, so runs are byte-identical.
    random.Random(int(state.hello["seed"]))


if __name__ == "__main__":
    makefun_bars.run(_on_batch, on_hello=_on_hello)
