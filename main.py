"""Trend bot for the make.fun bounty btc-race-24h-20261130-0200.

Trades Coinbase Wrapped BTC (CBBTC) against USDC, one 1-minute bar at a
time, long only, starting from $1,000 of paper money.

Strategy (my own design, fitted on the kit's published dev window only
through a small parameter sweep over a broad plateau, not a single peak):
a slow-trend gate plus a momentum confirmation. The bot goes long, with
all of its cash, only when the trend is up and the price has actually
moved up recently, and it exits the whole position as soon as the trend
flips. It never trades on noise: most 1-minute bars move only a few
basis points while a full round trip costs roughly 20-40 bps, so the
entry bar is set well above the noise floor.

  - Entry (flat only): EMA(15) above EMA(45) on 1-minute closes AND the
    close is more than 40 bps above the close 30 bars ago.
  - Exit (holding only): the whole position as soon as EMA(15) drops
    below EMA(45), or the close falls 150 bps below the highest close
    since entry (a trailing stop: on the dev window it never fires, so
    it changes nothing there, but it caps the loss if a rally reverses
    while the slow EMA is still pointing up).
  - One position at a time, full cash on entry, whole position on exit.
  - Orders fill at the next bar's open (1-bar latency), so every signal
    is computed from closes already seen; no look-ahead.

The protocol words show up in the code because the bot speaks
agent-fun/bars-replay/v1: it answers hello once, then one reply per
batch of bars, sending its orders for the next bar.

Deterministic: plain float64 EMAs seeded from the mean of the first
span of closes, no clock, no network, no randomness, no files outside
the repository. Two runs on the same bars give the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
FAST_SPAN = 15
SLOW_SPAN = 45
LOOKBACK_BARS = 30
ENTRY_THRESHOLD_BPS = 40
TRAILING_STOP_BPS = 150
MAX_SLIPPAGE_BPS = 10000


class Ema:
    """One exponential moving average over closes.

    Seeded with the mean of its first ``span`` closes, then each new
    close moves it 2 / (span + 1) of the way towards that close.
    """

    def __init__(self, span):
        self.span = span
        self.warm = []
        self.value = None

    def step(self, close):
        if self.value is not None:
            self.value += (2.0 / (self.span + 1)) * (close - self.value)
            return
        self.warm.append(close)
        if len(self.warm) == self.span:
            self.value = sum(self.warm) / self.span


# One bar of history per batch: the closes seen so far, oldest first.
closes = []
fast_ema = Ema(FAST_SPAN)
slow_ema = Ema(SLOW_SPAN)
# Highest close since the current position was entered (None while flat).
peak_since_entry = None


def on_batch(state, batch):
    """Decide this batch's orders: buy, sell, or nothing.

    ``state`` is the shim's BarsState: cash, positions, and the latest
    bar per symbol, current before this batch is answered. The batch
    carries the bar that just closed; any order sent now fills at the
    next bar's open.
    """
    global peak_since_entry
    bar = None
    for candidate in batch.get("bars", []):
        if candidate.get("symbol") == SYMBOL:
            bar = candidate
            break
    if bar is None:
        return []
    close = float(int(bar["c"]))
    closes.append(close)
    fast_ema.step(close)
    slow_ema.step(close)
    if state.warming_up:
        return []
    if fast_ema.value is None or slow_ema.value is None:
        return []
    held = state.positions.get(SYMBOL)
    if held is None:
        # Flat: enter only on a confirmed up-trend with real momentum.
        if len(closes) <= LOOKBACK_BARS:
            return []
        if fast_ema.value <= slow_ema.value:
            return []
        then = closes[-1 - LOOKBACK_BARS]
        gain_bps = (close / then - 1.0) * 10000.0
        if gain_bps <= ENTRY_THRESHOLD_BPS:
            return []
        notional = state.cash
        if notional < int(state.hello["fees"]["min_notional_quote_units"]):
            return []
        peak_since_entry = close
        return [
            {
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": notional,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        ]
    # Holding: exit in full as soon as the fast EMA drops under the slow,
    # or the close falls 150 bps below the peak since entry.
    if peak_since_entry is not None and close > peak_since_entry:
        peak_since_entry = close
    if fast_ema.value < slow_ema.value or (
        peak_since_entry is not None
        and close <= peak_since_entry * (1.0 - TRAILING_STOP_BPS / 10000.0)
    ):
        return [
            {
                "side": "sell",
                "symbol": SYMBOL,
                "qty": held.qty,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        ]
    return []


makefun_bars.run(on_batch)
