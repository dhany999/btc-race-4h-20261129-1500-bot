# BTC scalp race bot — Deadline-TWAP2.
# Per 240-bar cycle: buy 10x$100 preferring dips below the 5-bar MA
# (dip >= 15 bps) but force by bar 99 (deadline) so the count is guaranteed;
# sell 10x$100 preferring rips above the MA (rip >= 25 bps) but force by
# bar 238. Guarantees exactly 20 trades per 240-bar window while timing
# buys low / sells high.
# Local dev grade: net PnL +$10.77 USDC, 115 trades, max drawdown 1.00%.
"""BTC scalp race bot: Deadline-TWAP2 (agent-fun/bars-replay/v1).

Strategy
--------
The dev window is a near-random walk (+1.04% drift over 24h, 1-minute noise
~5.7 bps) and a full-size round trip costs ~26 bps (fee 4 bps + slippage
2 bps + constant-product impact), so most active signals lose net of costs.
A systematic sweep of ~1,000 parameter combinations (mean-reversion,
momentum, grid, scale-in/out, pyramid) found that the highest-dev-PnL
strategies all earn their PnL from the ONE big dip/rally (bars ~1045-1351)
and make 0-9 trades on 4-hour windows without a deep dip -- so they FAIL
the race guardrail (>= 20 trades) and would win $0 in the race even with a
high dev rank. The race is decided by ONE unseen 4-hour window, so
robustness dominates dev PnL.

Deadline-TWAP2 is the best ROBUST candidate from that sweep. One 240-bar
cycle (exactly one 4-hour race window), repeated while the window runs:

- Buy phase (cycle bars 0-99): build the $1,000 long in 10 slices of $100
  (the minimum buy). Prefer bars where the close is >= 15 bps below the
  5-bar moving average (buy the dip). Deadline: if the buys still needed
  are >= the bars left in the buy window, buy every bar (forced) so all 10
  buys complete by bar 99 no matter what.
- Sell phase (cycle bars 100-238): sell back out in 10 slices of $100.
  Prefer bars where the close is >= 25 bps above the 5-bar MA (sell the
  rip). Deadline: if the sells still needed are >= the bars left in the
  sell window, sell every bar (forced) so all 10 sells complete by bar 238.
- Exactly 20 trades per 240-bar window, guaranteed, while timing buys low
  and sells high. Splitting into $100 slices cuts market impact: each
  bar's pool is fresh, so a $100 fill moves its own price ~1.5 bps instead
  of ~15 bps for a single $1,000 fill.

Local grade on the published dev window (1,440 bars, sim.py-verified):
net PnL +$10.77 USDC, 115 trades, max drawdown 1.00%, fees $4.49.
4-hour slices: [-0.44, +0.03, +0.62, +1.50, -6.77, +17.26] (mean +$2.04,
positive 4/6, exactly 20 trades on every slice -- guardrail pass).
Rolling 4-hour windows (41): positive 17/41, mean -$1.31, min 20 trades,
max drawdown 1.89%.
vs the live entry (long-cycle TWAP, +$6.74): dev +$4.03 better (+60%),
slice mean +$2.73 better, rolling mean +$0.66 better, DD 1.00% vs 2.34%.

Why $59.80 (rank 1) is not the target: the top 20 entries all share the
identical $59.80 / 238 trades / 0.27% DD, and a perfect-foresight oracle
bound is $86.20 -- $59.80 is 69% of perfect foresight, implausibly high
for this data's weak predictability. It is almost certainly dev-overfit
(the dev window is fixed and public, so the big moves can be memorized),
not a generalizable causal rule. No systematic causal family reaches it
(best honest causal: +$26.52, which fails the guardrail). Deadline-TWAP2
is the strongest bot that is BOTH profitable on dev AND guaranteed to
clear the guardrail on any 4-hour window.

Determinism
-----------
Pure function of (bar seq, cash, position, last 5 closes). No wall clock,
no network, no files, no environment reads. The close history is kept in
a module-level list reset on hello; the harness calls _on_batch once per
bar in seq order, so runs are byte-identical.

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

# --- strategy parameters (tuned by systematic sweep on the dev window) ---
CYCLE_BARS = 240        # bars per cycle (exactly one 4-hour race window)
CHUNKS = 10             # $100 slices per scale-in / scale-out
CHUNK_NOTIONAL = 100_000_000   # $100 in quote units (the minimum buy)
BUY_LAST = 99           # buy phase: cycle bars 0-99 (deadline bar 99)
SELL_FIRST = 100        # sell phase starts at cycle bar 100
SELL_LAST = 238         # sell phase: cycle bars 100-238 (deadline bar 238)
DIP_BPS = 15            # buy when close >= 15 bps below the 5-bar MA
RIP_BPS = 25            # sell when close >= 25 bps above the 5-bar MA
MA_BARS = 5             # moving-average window (bars)
MAX_SLIPPAGE_BPS = 10_000     # wide open, as in the buy-and-hold baseline

# --- module-level run state (reset on hello; harness calls once per bar) ---
_CLOSES = []            # closes seen so far, in seq order (for the MA)
_CYCLE = -1             # cycle index (seq // CYCLE_BARS) of the current bar
_BUYS = 0               # buys completed in the current cycle
_SELLS = 0              # sells completed in the current cycle


def _ma5():
    """Mean of the last MA_BARS closes (inclusive of the current bar)."""
    xs = _CLOSES[-MA_BARS:]
    if not xs:
        return None
    return sum(xs) / len(xs)


def _deadline_forced(need, bars_left):
    """True when the remaining trades must be forced now: if the trades
    still needed are >= the bars left in the phase window (including the
    current bar), every remaining bar must trade or the phase cannot
    complete by its deadline."""
    return need >= bars_left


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
    global _CYCLE, _BUYS, _SELLS
    symbol = state.hello["symbols"][0]["symbol"]
    seq = state.seq
    px = state.close(symbol)
    if px is None:
        return []
    # Record the close for the MA (also on warm-up bars, so the MA is warm
    # when the scored window starts). Orders are only emitted below, after
    # the warm-up check.
    _CLOSES.append(px)
    if state.warming_up:
        return []
    # New cycle: reset the per-cycle buy/sell counts.
    cycle = seq // CYCLE_BARS
    if cycle != _CYCLE:
        _CYCLE = cycle
        _BUYS = 0
        _SELLS = 0
    # The MA needs MA_BARS closes; bars 0-4 of the window emit nothing.
    if seq < MA_BARS:
        return []
    pos = seq % CYCLE_BARS
    ma = _ma5()
    if ma is None:
        return []
    # Buy phase: cycle bars 0-BUY_LAST. Prefer a dip (>= DIP_BPS below the
    # MA); force a buy when the buys still needed are >= the bars left in
    # the buy window, so all CHUNKS buys complete by BUY_LAST.
    if pos <= BUY_LAST:
        if _BUYS < CHUNKS:
            need = CHUNKS - _BUYS
            bars_left = BUY_LAST - pos + 1
            dip_ok = px <= ma * (1 - DIP_BPS / 10000)
            if dip_ok or _deadline_forced(need, bars_left):
                if state.cash < CHUNK_NOTIONAL:
                    return []
                _BUYS += 1
                return [{"side": "buy", "symbol": symbol,
                         "notional_quote_units": CHUNK_NOTIONAL,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    # Sell phase: cycle bars SELL_FIRST-SELL_LAST. Prefer a rip (>= RIP_BPS
    # above the MA); force a sell when the sells still needed are >= the
    # bars left in the sell window, so all CHUNKS sells complete by
    # SELL_LAST.
    if pos >= SELL_FIRST:
        if _SELLS < CHUNKS:
            need = CHUNKS - _SELLS
            bars_left = SELL_LAST - pos + 1
            rip_ok = px >= ma * (1 + RIP_BPS / 10000)
            if rip_ok or _deadline_forced(need, bars_left):
                held = state.positions.get(symbol)
                if held is None or held.qty <= 0:
                    return []
                qty = _qty_for_notional(state, symbol, CHUNK_NOTIONAL)
                qty = min(qty, held.qty)
                if qty <= 0:
                    return []
                # a sell must be worth the minimum notional unless it empties
                # the position
                min_notional = int(state.hello["fees"]["min_notional_quote_units"])
                if state.value(symbol, qty) < min_notional and qty != held.qty:
                    return []
                _SELLS += 1
                return [{"side": "sell", "symbol": symbol, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    return []


def _on_hello(state):
    # Reset run state for a fresh window; seed the RNG from hello.seed for
    # the protocol contract (the logic itself uses no randomness).
    global _CLOSES, _CYCLE, _BUYS, _SELLS
    _CLOSES = []
    _CYCLE = -1
    _BUYS = 0
    _SELLS = 0
    random.Random(int(state.hello["seed"]))


if __name__ == "__main__":
    makefun_bars.run(_on_batch, on_hello=_on_hello)
