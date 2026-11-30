# BTC scalp race bot — Hybrid Dip-TWAP v12.
# v11 (+$29.65) plus ONE deadline change, found by the v12 sweep
# (12th independent sweep, ~5,100+ combos total):
#  SELL_LAST 238 -> 239: the sell-phase deadline moves to the LAST bar
#  of the 240-bar cycle. v11 forced the final sells by bar 238, leaving
#  bar 239 idle; on dev the forced sells in cycles 0-3 land one bar
#  later (231-239 instead of 230-238) and sell into slightly higher
#  closes on the end-of-window drift-up, gaining +$0.07. Same 137
#  trades, same guardrails (min 20 trades on every rolling 4h window,
#  max DD 1.89% rolling). SELL_LAST 240 was tried and FAILS the
#  guardrail (min 19 trades — the cycle resets before the last sell
#  can fire), so 239 is the boundary: the last sell must complete by
#  the final bar of the cycle. Flagged honestly: a one-bar deadline
#  shift is the same sawtooth class as v11's dip20 70 (+$0.06) — one
#  set of forced sells at slightly better prices, not a generalizable
#  edge — but it is deterministic, stacks additively with v11's two
#  gains, and passes every guardrail.
# Together: net dev PnL +$29.72 USDC, 137 trades, max drawdown 0.58%.
# The extreme-dip all-in ($400 at >= 40bp below MA20) is unchanged.
# Per 240-bar cycle: buy 10x$100 preferring DEEP dips (>= 70 bps below
# the 20-bar MA) but force by bar 99; sell 10x$100 preferring deep-dip
# exits (a 120-bp trailing stop from the CYCLE HIGH, or the close 100
# bps above the 20-bar MA, both while in profit) but force by bar 239,
# plus sell-phase dip-buys (>= 21 bps below MA20, NEW-LOW CONFIRMED)
# and the extreme-dip all-in. In the buy phase, carry is sold into a
# strong rip (>= 37 bps above MA20). The last sell empties the whole
# position so the cycle ends flat (except carry bought after the last
# sell, which rides into the next cycle).
# Guarantees >= 20 trades per 240-bar window (exactly 20 on quiet windows,
# more when dips appear).
# Local dev grade: net PnL +$29.72 USDC, 137 trades, max drawdown 0.58%.
"""BTC scalp race bot: Hybrid Dip-TWAP v12 (agent-fun/bars-replay/v1).

Strategy
--------
Hybrid Dip-TWAP v11 (+$29.65 dev, 137 trades, DD 0.57%) fused the
deep-dip mean reversion onto the Deadline-TWAP2 skeleton, added
SELL-PHASE DIP-BUYS with the v9 NEW-LOW CONFIRMATION (dip-buy only
within 20 bps of the 20-bar local minimum) and BUY-PHASE RALLY SELLS,
and topped it with the EXTREME-DIP ALL-IN ($400 at >= 40bp below MA20)
and the v10 DIP20 70 buy-phase deep-dip threshold. v12 changes ONE
thing: the sell-phase deadline SELL_LAST 238 -> 239, the last bar of
the 240-bar cycle (12th sweep, ~100 configs on top of v11's 60+; full
results in analysis/RESULTS.md). On dev the forced sells in cycles 0-3
shift one bar later (231-239 instead of 230-238) and sell into
slightly higher closes on the end-of-window drift-up: +$0.07. SELL_LAST
240 FAILS the 20-trade guardrail (min 19 — the cycle resets before the
last sell fires), so 239 is the boundary. Everything else tried in the
v12 sweep lost or no-op'd (see README).

v12 sweep results (all on top of v11, dev PnL):
- Stacking: open-price dip trigger +$29.15-29.65 (no-op at 30bp);
  profit-gated early-exit NO-OP (+$29.65 — gate never fires while up);
  buy-phase new-low gate LOSES (+$28.71 at every window/threshold);
  gating the xdip NO-OP (+$29.65 — bar 1159 IS the 20-bar min);
  Kelly sizing on dip-buys LOSES (+$28.26).
- New-low WINDOW: 10/15-bar +$29.48, 30/40-bar +$23.27 (the longer
  min sits lower, so the gate blocks good dip-buys). 20-bar is the peak.
- Fresh-low gate (min set within last N bars, replacing the distance
  gate): LOSES BADLY (+$18.57-24.79). The distance gate is the right form.
- xdip: size $300 +$29.57, $500 +$29.59, bps 38/42 no-op, cap $2000 no-op.
- dip20 65 ties +$29.65, 75/80 lose (+$28.71); selldip 20 +$29.48,
  22/23 lose; dip5 20 ties, 10 loses (+$28.67).
- Structural: buy-phase $400 front-load LOSES and FAILS the trade
  guardrail (min 14 trades); last-sell-not-emptying LOSES (+$27.20);
  $200 rally-sell LOSES (+$27.69); $200 dip-buy at the exact low LOSES
  (+$28.71); phase boundaries buy_last 89 +$9.44 / 109 +$22.90,
  sell_last 228 +$28.67 — only sell_last 239 WINS (+$29.72).
- No-op stacks on 239 (dip20 65, newlow conf 15/25/30, open 30bp,
  trail 100, gate_xdip, xdip_bps 38, down-exit, dip5 20) all stay
  exactly +$29.722364: 239 is the sweep peak.

NEW-LOW CONFIRMATION. In the sell phase, a dip-buy (>= 21 bps below
the 20-bar MA) only fires when the close is within 20 bps of the
20-bar local minimum (min of the last 20 closes, inclusive). The
v9 DP oracle's buys are ALL at the 20-bar local min; causally, the
gate skips dip-buys that fire high above the local low — on dev
exactly one: bar 1361, the first bar of the 1361-1370 dip sequence,
bought before the price bottomed at 1369. The 20bp tolerance is the
middle of a 15-35bp plateau (all +$29.59), so it is not a knife-edge
threshold; 40bp+ never binds and 10bp and below block good dip-buys
too. The extreme-dip all-in is deliberately NOT gated (it fires at
bar 1159, which IS the 20-bar min, so gating it changes nothing).

DIP20 70. The buy-phase deep-dip threshold is 70 bps below MA20
(v10's grid peak: 50/55/60 +$29.42, 65/70 +$29.48, 75/80 +$28.45;
rolling stats identical to v7). Kept because it stacks additively
with the new-low gate (+$0.06 + +$0.17 = +$0.23 over v7) — but flagged
honestly: on its own it is one trade at a slightly better price, i.e.
sawtooth, not a generalizable edge. The new-low gate is the
principled part of this entry; dip20 70 is the cherry on top.

- Buy phase (cycle bars 0-99): build the $1,000 long in 10 slices of
  $100 (the minimum buy). Prefer bars where the close is >= 70 bps below
  the 20-bar MA (a REAL deep dip). Fall back to the shallow dip
  (>= 15 bps below the 5-bar MA). Deadline: if the buys still needed are
  >= the bars left in the buy window, buy every bar so all 10 buys
  complete by bar 99. Before buying, if the bot holds a carry position
  and the close is >= 37 bps above the 20-bar MA, sell one $100 slice of
  the carry into the rip instead.
- Sell phase (cycle bars 100-239): sell back out in 10 slices of $100.
  Prefer deep-dip exits: a 120-bp trailing stop from the CYCLE HIGH
  (the highest close since the cycle started), or the close rising to
  +100 bps above the 20-bar MA, both only while in profit vs the cycle's
  first buy. Fall back to the rip (>= 20 bps above the 5-bar MA). On a
  deep dip (>= 21 bps below the 20-bar MA) AND within 20 bps of the
  20-bar local minimum, with cash available, BUY another $100 slice
  instead of selling (the v11 new-low-confirmed dip-buy; the bought qty
  is tracked as carry). On a VERY deep dip (>= 40 bps below the 20-bar
  MA) with >= $400 cash, BUY a $400 slice instead (the v7 extreme-dip
  all-in; checked before the normal dip-buy, so the $400 replaces the
  $100 on that bar). Deadline: if the sells still needed are >= the bars
  left in the sell window, sell every bar so all 10 sells complete by
  bar 239 — the LAST bar of the cycle (v12: was 238; the forced sells
  land one bar later and catch slightly higher closes). The LAST sell
  empties the entire remaining position, so the cycle ends flat (except
  carry bought after the last sell, which rides into the next cycle).
- No take-profit and no stop-loss: the sweep showed both hurt.
- >= 20 trades per 240-bar window, guaranteed (exactly 20 on quiet
  windows, 26-27 on the dip windows, 137 total on dev).

Local grade on the published dev window (1,440 bars, sim.py-verified):
net PnL +$29.72 USDC, 137 trades, max drawdown 0.58%, fees $5.85.
4-hour slices: [-0.20, +0.12, +0.67, +1.43, -2.18, +20.84] (mean +$3.45,
positive 4/6, 20/20/20/20/26/27 trades — guardrail pass on every slice).
Rolling 4-hour windows (41): positive 18/41, mean -$1.05, min 20 trades,
max drawdown 1.89% — identical trade counts to v11 on every rolling
metric, better on dev (+$0.07, +0.2%) and on the worst window (-$17.85
vs -$17.95).
vs Hybrid v11 (+$29.65): dev +$0.07 better. vs Hybrid v7 (+$29.42):
dev +$0.30 better. vs the deep-dip bot (+$26.52): dev +$3.20 better
AND it passes the guardrail. vs the live entry (+$6.74): dev +$22.98
better (+341%).

Why it caps near +$29.72 (not +$59.80): the $59.80 rank-1 figure is
not replicable by any causal strategy (twelve independent sweeps,
~5,100+ combos, 10+ strategy families, ML, genetic programming,
DP-oracle reverse-engineering, event-driven architecture, and now
100+ v12 stacking/window/structural variations — best causal is this
+$29.72), and the $89.70 target exceeds the $86.20 perfect-foresight
oracle bound (exact all-in oracle: $40.80). The remaining gap is dozens
of 10-30bp swings at or below the ~15bp round-trip cost at $100 size.
v12 captures ~73% of the all-in oracle and ~90% of the big rally's
value; further gains per idea are now +$0.06-0.23 and mostly single-event
effects, not generalizable edges. The v12 gain itself (+$0.07, one-bar
deadline shift) is flagged as sawtooth-class, same as dip20 70.

Determinism
-----------
Pure function of (bar seq, cash, position, closes history). No wall clock,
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
# v7 adds XDIP (extreme-dip all-in) to the v5 values. Sweep notes (v7,
# ~50 configs on top of v5's ~80 and v4's ~40): XDIP_BPS 40 / XDIP_NOTIONAL
# $400 is the optimum ($200 +$29.24, $300 +$29.34, $400 +$29.42, $500
# +$29.36; $350 +$28.09 and $450 +$28.05 — sawtooth, so $400 is the sweep
# peak, not a smooth optimum). 45bp+ never fires (deepest sell-phase dip
# is -42bp). SELLDIP_BPS 21, BUYRIP_BPS 37, RIP5_BPS 20, TRAIL_BPS 120,
# EXITDEV_BPS 100, DIP5_BPS 15 keep the v5 values.
# v11 changed two things (60+ combination configs, analysis/RESULTS.md):
# NEWLOW_CONF_BPS 20 — the v9 new-low confirmation on the sell-phase
# dip-buy: the dip-buy only fires when the close is within 20 bps of the
# 20-bar local minimum. Plateau 15-35bp, all +$29.59 (exact-min +$24.68,
# 5bp +$26.28, 40bp+ no-op +$29.42). On dev it blocks exactly one
# dip-buy (bar 1361) and gains +$0.17.
# DIP20_BPS 50 -> 70 — the v10 grid peak (50/55/60 +$29.42, 65/70
# +$29.48, 75/80 +$28.45); stacks additively with the new-low gate
# (+$0.06 + +$0.17 = +$0.23 over v7). Flagged as sawtooth on its own.
# v12 changes one thing (~100 configs, analysis/RESULTS.md):
# SELL_LAST 238 -> 239 — the sell-phase deadline moves to the last bar
# of the cycle (+$0.07: forced sells land one bar later at slightly
# higher closes). 240 fails the 20-trade guardrail (min 19), so 239 is
# the boundary. Flagged as sawtooth-class, same as dip20 70.
CYCLE_BARS = 240        # bars per cycle (exactly one 4-hour race window)
CHUNKS = 10             # $100 slices per scale-in / scale-out
CHUNK_NOTIONAL = 100_000_000   # $100 in quote units (the minimum buy)
BUY_LAST = 99           # buy phase: cycle bars 0-99 (deadline bar 99)
SELL_FIRST = 100        # sell phase starts at cycle bar 100
SELL_LAST = 239         # sell phase: cycle bars 100-239 (deadline bar 239;
                        # v12: was 238 — the last bar of the cycle. 240 fails
                        # the 20-trade guardrail, so 239 is the boundary.)
DIP20_BPS = 70          # deep dip: buy when close >= 70 bps below MA20 (v11: was 50)
DIP5_BPS = 15           # shallow dip: buy when close >= 15 bps below MA5
RIP5_BPS = 20           # rip: sell when close >= 20 bps above MA5
MA20_BARS = 20          # moving-average window for the deep-dip reference
MA5_BARS = 5            # moving-average window for the shallow dip/rip
TRAIL_BPS = 120         # trailing stop from the cycle high (bps)
EXITDEV_BPS = 100       # exit when close >= 100 bps above MA20 (in profit)
SELLDIP_BPS = 21        # sell-phase dip-buy: buy when close >= 21 bps below MA20
NEWLOW_CONF_BPS = 20    # new-low confirmation: dip-buy only when close is within
                        # 20 bps above the 20-bar local minimum (v11; v9 oracle idea)
BUYRIP_BPS = 37         # buy-phase rally sell: sell carry when close >= 37 bps above MA20
XDIP_BPS = 40           # extreme dip: buy a big slice when close >= 40 bps below MA20
XDIP_NOTIONAL = 400_000_000    # $400 in quote units (the extreme-dip slice)
XDIP_CAP = 1_300_000_000       # position-value cap for the extreme-dip buy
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
    # BUY-PHASE RALLY SELL (v5). If the bot holds a carry position (qty
    # bought on a sell-phase dip in an earlier cycle) and the close is >=
    # BUYRIP_BPS above the 20-bar MA, sell one $100 slice of the carry
    # into the rip instead of buying this bar. This locks in the dip-buy
    # profit at the rally top instead of riding it back down to the next
    # sell phase. The carry gate matters: without it the bot would churn
    # its core TWAP slices (extra fees, no gain).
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
    # EXTREME-DIP ALL-IN (v7). If the close is >= XDIP_BPS below the
    # 20-bar MA and there is >= $400 cash (freed by earlier sells in this
    # phase) and the position value is below XDIP_CAP, BUY a $400 slice
    # instead of the usual $100 dip-buy. This check runs BEFORE the normal
    # dip-buy below, so on an extreme-dip bar the $400 REPLACES the $100
    # (one trade, not two) — the bigger slice rides the rally with real
    # size instead of splitting it across two small buys. This catches the deepest
    # sell-phase dip (bars 1157-1160, -42bp on dev) with real size and
    # rides its rally. It deliberately has NO "sells left" guard — it may
    # fire after all 10 sells are done, in which case it is cross-cycle
    # carry into the NEXT cycle (the $400 buy at bar 1159 rides into
    # cycle 5's rally to bar 1351). The next cycle's buy phase tops the
    # position back up with whatever cash remains, and the trade count
    # still clears 20 per window (the dip-buy itself is a trade).
    if pos >= SELL_FIRST:
        if px <= ma20 * (1 - XDIP_BPS / 10000):
            if state.cash >= XDIP_NOTIONAL:
                held = state.positions.get(symbol)
                held_qty = held.qty if held is not None else 0
                pos_val = state.value(symbol, held_qty) if held_qty > 0 else 0
                if pos_val < XDIP_CAP:
                    # _CARRY is an estimate: the filled qty is set by the
                    # NEXT bar's open (slippage/impact), while this uses
                    # the current close. The error is <1% of a slice and
                    # only gates/caps the buy-phase rally sell, which is
                    # profitable at any carry >= 1 slice.
                    _CARRY += _qty_for_notional(state, symbol, XDIP_NOTIONAL)
                    return [{"side": "buy", "symbol": symbol,
                             "notional_quote_units": XDIP_NOTIONAL,
                             "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        # SELL-PHASE DIP-BUY (v4, threshold tightened 20 -> 21 bps in v5;
        # v11 adds the NEW-LOW CONFIRMATION). If the close is >=
        # SELLDIP_BPS below the 20-bar MA AND within NEWLOW_CONF_BPS of the
        # 20-bar local minimum, and there is cash (freed by earlier sells
        # in this phase) and the position value is below $1,000, BUY
        # another $100 slice instead of only selling. This catches the dips
        # that fall in the sell phase (bars 1125, 1157-1160, 1364-1369 in
        # the dev window), which v3 could not buy at all. The new-low gate
        # is the v9 oracle idea made causal: every optimal buy sits AT the
        # 20-bar local min, so a dip-buy that fires high above the local
        # low is skipped — on dev exactly one, bar 1361 (the dip bottoms
        # at 1369). The extra dip-buys ride the rally and are sold by the
        # normal sell signals, by the buy-phase rally sell above, or by the
        # last-sell-empties rule below. NOTE: the dip-buy deliberately has NO
        # "sells left" guard — it may fire after all 10 sells are done. That
        # is the cross-cycle carry: the dip-buy then rides into the NEXT cycle
        # (e.g. buying the 1157-1160 dip at cycle 4's end and holding it
        # through cycle 5's rally to bar 1351). Blocking it costs -$5.11
        # on the dev window. The next cycle's buy phase tops the position
        # back up with whatever cash remains, and the trade count still
        # clears 20 per window (the dip-buy itself is a trade).
        # The 20-bar local minimum is the min of the last 20 closes
        # (inclusive of the current bar, already appended to _CLOSES).
        lo20 = min(_CLOSES[-MA20_BARS:])
        near_low = (px / lo20 - 1) * 10000 <= NEWLOW_CONF_BPS
        if px <= ma20 * (1 - SELLDIP_BPS / 10000) and near_low:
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
