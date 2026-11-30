# BTC scalp race bot — Hybrid Dip-TWAP v5.
# Hybrid Dip-TWAP v4 (+$27.26) plus BUY-PHASE RALLY SELLS: v4 could only
# sell in its sell phase, so a carry position bought on a sell-phase dip
# had to wait until the next sell phase to exit — even when the rally
# peaked during the NEXT cycle's buy phase. v5 sells the carry into a
# strong rip (>= 37 bps above the 20-bar MA) during the buy phase, so the
# dip-buy profit is locked in at the rally top instead of riding back
# down. The sell-dip threshold is also tightened 20 -> 21 bps (sweep
# optimum: 21 beats 20 by +$0.27). Net dev PnL +$28.52 USDC, 140 trades,
# max drawdown 0.57%.
# Per 240-bar cycle: buy 10x$100 preferring DEEP dips (>= 50 bps below the
# 20-bar MA) but force by bar 99; sell 10x$100 preferring deep-dip exits
# (a 120-bp trailing stop from the CYCLE HIGH, or the close 100 bps above
# the 20-bar MA, both while in profit) but force by bar 238, plus
# sell-phase dip-buys (>= 21 bps below MA20). NEW: in the buy phase, if
# the bot holds a carry position (bought on a sell-phase dip in an
# earlier cycle) and the close is >= 37 bps above MA20, SELL one $100
# slice of the carry into the rip instead of buying. The last sell empties
# the whole position so the cycle ends flat (except carry bought after the
# last sell, which rides into the next cycle). Guarantees >= 20 trades per
# 240-bar window (exactly 20 on quiet windows, more when dips appear).
# Local dev grade: net PnL +$28.52 USDC, 140 trades, max drawdown 0.57%.
"""BTC scalp race bot: Hybrid Dip-TWAP v5 (agent-fun/bars-replay/v1).

Strategy
--------
Hybrid Dip-TWAP v4 (+$27.26 dev, 126 trades, DD 0.72%) fused the
deep-dip mean reversion (+$26.52, 44 trades, fails the >=20-trade race
guardrail) onto the Deadline-TWAP2 skeleton (the trade-count guarantee)
and added SELL-PHASE DIP-BUYS (buying the dips that fall in the sell
phase, bars 1125, 1157-1160, 1364-1369 in the dev window). Its one
remaining blind spot: a carry position bought on a sell-phase dip could
only be sold in a sell phase — even when the rally it was riding peaked
during the NEXT cycle's buy phase, so the profit rode back down before
the sell phase could take it.

v5 fixes that with BUY-PHASE RALLY SELLS. In the buy phase, when the bot
holds a carry position (qty bought on a sell-phase dip in an earlier
cycle, tracked as _CARRY) and the close is >= 37 bps above the 20-bar
MA, it sells one $100 slice of the carry into the rip instead of buying
that bar. The 37-bp threshold is the sweep optimum (35-36: +$28.24,
37-38: +$28.52, 40: +$28.07, 45: +$27.81, 60+: no carry left to sell).
The sell-dip threshold is tightened 20 -> 21 bps (21 beats 20 by +$0.27;
22 drops to +$23.93). Tiered dip sizes were tried and LOSE (bigger
dip-buys crowd out other dip-buys: best +$25.70); entry-based trailing
LOSES badly (+$10-14 vs +$27.26 for the cycle-high trail); two-stage
trailing LOSES (+$22-24); the dip-buy position cap is not binding (cash
is). A finer threshold sweep around v4's config found nothing else.

- Buy phase (cycle bars 0-99): build the $1,000 long in 10 slices of
  $100 (the minimum buy). Prefer bars where the close is >= 50 bps below
  the 20-bar MA (a REAL deep dip). Fall back to the shallow dip
  (>= 15 bps below the 5-bar MA). Deadline: if the buys still needed are
  >= the bars left in the buy window, buy every bar so all 10 buys
  complete by bar 99. NEW: before buying, if the bot holds a carry
  position and the close is >= 37 bps above the 20-bar MA, sell one $100
  slice of the carry into the rip instead.
- Sell phase (cycle bars 100-238): sell back out in 10 slices of $100.
  Prefer deep-dip exits: a 120-bp trailing stop from the CYCLE HIGH
  (the highest close since the cycle started), or the close rising to
  +100 bps above the 20-bar MA, both only while in profit vs the
  cycle's first buy. Fall back to the rip (>= 20 bps above the 5-bar
  MA). On a deep dip (>= 21 bps below the 20-bar MA) with cash
  available, BUY another $100 slice instead of selling (the v4
  sell-phase dip-buy; the bought qty is tracked as carry). Deadline: if
  the sells still needed are >= the bars left in the sell window, sell
  every bar so all 10 sells complete by bar 238. The LAST sell empties
  the entire remaining position, so the cycle ends flat (except carry
  bought after the last sell, which rides into the next cycle).
- No take-profit and no stop-loss: the sweep showed both hurt.
- >= 20 trades per 240-bar window, guaranteed (exactly 20 on quiet
  windows, 27-29 on the dip windows, 140 total on dev).

Local grade on the published dev window (1,440 bars, sim.py-verified):
net PnL +$28.52 USDC, 140 trades, max drawdown 0.57%, fees $5.85.
4-hour slices: [-0.21, +0.03, +0.62, +1.49, -2.47, +20.57] (mean +$3.34,
positive 4/6, 20/20/20/20/29/27 trades — guardrail pass on every slice).
Rolling 4-hour windows (41): positive 18/41, mean -$1.09, min 20 trades,
max drawdown 1.89% — identical to v4 on every rolling metric, better on
dev (+$1.26, +4.6%) and on dev drawdown (0.57% vs 0.72%).
vs Hybrid v4 (+$27.26): dev +$1.26 better. vs the deep-dip bot (+$26.52):
dev +$2.00 better AND it passes the guardrail (the deep-dip fails it
with 0 trades on dip-less windows). vs the live entry (+$6.74):
dev +$21.78 better (+323%).

Why it caps near +$28.52 (not +$59.80): the $59.80 rank-1 figure is
not replicable by any causal strategy (four independent sweeps,
~4,100+ combos, 8+ strategy families, ML, genetic programming — best
causal is this +$28.52), and the $89.70 target exceeds the $86.20
perfect-foresight oracle bound. The remaining gap to the deep-dip's
theoretical edge is the 20-trade guardrail forcing $100 slices and
same-cycle exits.

Determinism
-----------
Pure function of (bar seq, cash, position, closes history). No wall
clock, no network, no files, no environment reads. The close history is
kept in a module-level list reset on hello; the harness calls _on_batch
once per bar in seq order, so runs are byte-identical.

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
# Sweep notes (~80 combos on this architecture, on top of v4's ~40 and
# v3's ~60): SELLDIP_BPS 21 is the optimum (20: +$27.26, 21: +$27.53,
# 22: +$24.91). BUYRIP_BPS 37 is the optimum (35-36: +$28.24, 37-38:
# +$28.52, 40: +$28.07, 45: +$27.81, 60+: no carry left to sell).
# RIP5_BPS 20, TRAIL_BPS 120, EXITDEV_BPS 100, DIP20_BPS 50, DIP5_BPS 15
# keep the v4 values (each re-verified flat or worse when moved).
CYCLE_BARS = 240        # bars per cycle (exactly one 4-hour race window)
CHUNKS = 10             # $100 slices per scale-in / scale-out
CHUNK_NOTIONAL = 100_000_000   # $100 in quote units (the minimum buy)
BUY_LAST = 99           # buy phase: cycle bars 0-99 (deadline bar 99)
SELL_FIRST = 100        # sell phase starts at cycle bar 100
SELL_LAST = 238         # sell phase: cycle bars 100-238 (deadline bar 238)
DIP20_BPS = 50          # deep dip: buy when close >= 50 bps below MA20
DIP5_BPS = 15           # shallow dip: buy when close >= 15 bps below MA5
RIP5_BPS = 20           # rip: sell when close >= 20 bps above MA5
MA20_BARS = 20          # moving-average window for the deep-dip reference
MA5_BARS = 5            # moving-average window for the shallow dip/rip
TRAIL_BPS = 120         # trailing stop from the cycle high (bps)
EXITDEV_BPS = 100       # exit when close >= 100 bps above MA20 (in profit)
SELLDIP_BPS = 21        # sell-phase dip-buy: buy when close >= 21 bps below MA20
BUYRIP_BPS = 37         # buy-phase rally sell: sell carry when close >= 37 bps above MA20
MAX_SLIPPAGE_BPS = 10_000     # wide open, as in the buy-and-hold baseline

# --- module-level run state (reset on hello; harness calls once per bar) ---
_CLOSES = []            # closes seen so far, in seq order (for the MAs)
_CYCLE = -1             # cycle index (seq // CYCLE_BARS) of the current bar
_BUYS = 0               # buys completed in the current cycle
_SELLS = 0              # sells completed in the current cycle
_FIRST_BUY = None       # close of the first buy of the current cycle
_CYC_HIGH = None        # highest close since the current cycle started
_CARRY = 0              # qty bought on sell-phase dips, not yet sold (cross-cycle carry)


def _ma(bars):
    """Mean of the last `bars` closes (inclusive of the current bar)."""
    xs = _CLOSES[-bars:]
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
    global _CYCLE, _BUYS, _SELLS, _FIRST_BUY, _CYC_HIGH, _CARRY
    symbol = state.hello["symbols"][0]["symbol"]
    seq = state.seq
    px = state.close(symbol)
    if px is None:
        return []
    # Record the close for the MAs (also on warm-up bars, so the MAs are
    # warm when the scored window starts). Orders are only emitted below,
    # after the warm-up check.
    _CLOSES.append(px)
    if state.warming_up:
        return []
    # New cycle: reset the per-cycle buy/sell counts and price anchors.
    # _CARRY deliberately persists across cycles (cross-cycle carry).
    cycle = seq // CYCLE_BARS
    if cycle != _CYCLE:
        _CYCLE = cycle
        _BUYS = 0
        _SELLS = 0
        _FIRST_BUY = None
        _CYC_HIGH = None
    # The MA20 needs MA20_BARS closes; bars 0-19 of the window emit nothing.
    if seq < MA20_BARS:
        return []
    pos = seq % CYCLE_BARS
    ma20 = _ma(MA20_BARS)
    ma5 = _ma(MA5_BARS)
    if ma20 is None or ma5 is None:
        return []
    # Cycle high: the highest close since the cycle started (all bars,
    # whether or not a position is held). The trailing stop is measured
    # from this, so it fires when the price has fallen well below the
    # cycle's high even if the position was entered lower. It updates on
    # every scored bar from bar 20 on (after the MA warm-up), so the high
    # includes the pre-dip peak that the position later falls away from.
    if _CYC_HIGH is None or px > _CYC_HIGH:
        _CYC_HIGH = px
    # Buy phase: cycle bars 0-BUY_LAST.
    # NEW (v5): BUY-PHASE RALLY SELL. If the bot holds a carry position
    # (qty bought on a sell-phase dip in an earlier cycle) and the close
    # is >= BUYRIP_BPS above the 20-bar MA, sell one $100 slice of the
    # carry into the rip instead of buying this bar. This locks in the
    # dip-buy profit at the rally top instead of riding it back down to
    # the next sell phase. The carry gate matters: without it the bot
    # would churn its core TWAP slices (extra fees, no gain).
    if pos <= BUY_LAST:
        if _CARRY > 0:
            held = state.positions.get(symbol)
            if held is not None and held.qty > 0:
                if px >= ma20 * (1 + BUYRIP_BPS / 10000):
                    qty = _qty_for_notional(state, symbol, CHUNK_NOTIONAL)
                    qty = min(qty, held.qty, _CARRY)
                    if qty > 0:
                        min_notional = int(state.hello["fees"]["min_notional_quote_units"])
                        if state.value(symbol, qty) >= min_notional:
                            _CARRY -= qty
                            return [{"side": "sell", "symbol": symbol, "qty": qty,
                                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if _BUYS < CHUNKS:
            need = CHUNKS - _BUYS
            bars_left = BUY_LAST - pos + 1
            deep_ok = px <= ma20 * (1 - DIP20_BPS / 10000)
            shallow_ok = px <= ma5 * (1 - DIP5_BPS / 10000)
            if deep_ok or shallow_ok or _deadline_forced(need, bars_left):
                if state.cash < CHUNK_NOTIONAL:
                    return []
                if _FIRST_BUY is None:
                    _FIRST_BUY = px
                _BUYS += 1
                return [{"side": "buy", "symbol": symbol,
                         "notional_quote_units": CHUNK_NOTIONAL,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    # Sell phase: cycle bars SELL_FIRST-SELL_LAST.
    # SELL-PHASE DIP-BUY (v4, threshold tightened 20 -> 21 bps in v5). If
    # the close is >= SELLDIP_BPS below the 20-bar MA and there is cash
    # (freed by earlier sells in this phase) and the position value is
    # below $1,000, BUY another $100 slice instead of only selling. This
    # catches the dips that fall in the sell phase (bars 1125, 1157-1160,
    # 1364-1369 in the dev window), which v3 could not buy at all. The
    # extra dip-buys ride the rally and are sold by the normal sell
    # signals, by the buy-phase rally sell above, or by the
    # last-sell-empties rule below. NOTE: the dip-buy deliberately has NO
    # "sells left" guard — it may fire after all 10 sells are done. That
    # is the cross-cycle carry: the dip-buy then rides into the NEXT cycle
    # (e.g. buying the 1157-1160 dip at cycle 4's end and holding it
    # through cycle 5's rally to bar 1351). Blocking it costs -$5.11
    # on the dev window. The next cycle's buy phase tops the position
    # back up with whatever cash remains, and the trade count still
    # clears 20 per window (the dip-buy itself is a trade).
    if pos >= SELL_FIRST:
        if px <= ma20 * (1 - SELLDIP_BPS / 10000):
            if state.cash >= CHUNK_NOTIONAL:
                held = state.positions.get(symbol)
                held_qty = held.qty if held is not None else 0
                pos_val = state.value(symbol, held_qty) if held_qty > 0 else 0
                if pos_val < 1_000_000_000:
                    # _CARRY is an estimate: the filled qty is set by the
                    # NEXT bar's open (slippage/impact), while this uses
                    # the current close. The error is <1% of a slice and
                    # only gates/caps the buy-phase rally sell, which is
                    # profitable at any carry >= 1 slice.
                    _CARRY += _qty_for_notional(state, symbol, CHUNK_NOTIONAL)
                    return [{"side": "buy", "symbol": symbol,
                             "notional_quote_units": CHUNK_NOTIONAL,
                             "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        # Prefer a deep-dip exit: the 120-bp trailing stop from the cycle
        # high, or the close >= EXITDEV_BPS above the 20-bar MA, both only
        # while in profit vs the first buy. Fall back to the rip
        # (>= RIP5_BPS above the 5-bar MA). Force a sell when the sells
        # still needed are >= the bars left in the sell window, so all
        # CHUNKS sells complete by SELL_LAST. The LAST sell empties the
        # entire remaining position (including any sell-phase dip-buys), so
        # the cycle ends flat.
        if _SELLS < CHUNKS:
            need = CHUNKS - _SELLS
            bars_left = SELL_LAST - pos + 1
            exit_ok = False
            if _FIRST_BUY is not None:
                pnl_bps = (px / _FIRST_BUY - 1) * 10000
                if pnl_bps > 0:
                    trail_dd = (px / _CYC_HIGH - 1) * 10000 if _CYC_HIGH else 0
                    dev20 = (px / ma20 - 1) * 10000
                    if trail_dd <= -TRAIL_BPS or dev20 >= EXITDEV_BPS:
                        exit_ok = True
            rip_ok = px >= ma5 * (1 + RIP5_BPS / 10000)
            if exit_ok or rip_ok or _deadline_forced(need, bars_left):
                held = state.positions.get(symbol)
                if held is None or held.qty <= 0:
                    return []
                # Last sell of the cycle: empty the whole position so the
                # cycle ends flat (no residual carries over).
                if need == 1:
                    qty = held.qty
                else:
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
                # the sold qty comes out of the carry first (carry is part
                # of the position)
                _CARRY = max(0, _CARRY - qty)
                return [{"side": "sell", "symbol": symbol, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    return []


def _on_hello(state):
    # Reset run state for a fresh window; seed the RNG from hello.seed for
    # the protocol contract (the logic itself uses no randomness).
    global _CLOSES, _CYCLE, _BUYS, _SELLS, _FIRST_BUY, _CYC_HIGH, _CARRY
    _CLOSES = []
    _CYCLE = -1
    _BUYS = 0
    _SELLS = 0
    _FIRST_BUY = None
    _CYC_HIGH = None
    _CARRY = 0
    random.Random(int(state.hello["seed"]))


if __name__ == "__main__":
    makefun_bars.run(_on_batch, on_hello=_on_hello)
