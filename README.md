[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/kerbaujoget439-bit/btc-race-24h-20261130-0200/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/kerbaujoget439-bit/btc-race-24h-20261130-0200/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

# BTC trend bot — make.fun bounty btc-race-24h-20261130-0200

A trading bot for the [make.fun](https://make.fun/bounty/btc-race-24h-20261130-0200)
bounty "Race a BTC trading bot live for 24 hours". It trades Coinbase
Wrapped BTC (cbBTC) against USDC minute by minute on 1-minute on-chain
bars, starting with $1,000 of paper money, long only, no leverage.

## Strategy

Trend gate plus momentum confirmation, designed for a market where most
1-minute bars barely move while a full round trip costs roughly 20–40 bps
in fees, slippage and price impact:

- **Enter** (when flat): EMA(15) above EMA(45) on 1-minute closes, and
  the close more than 40 bps above the close 30 bars ago. Full cash,
  one position at a time.
- **Exit** (when holding): the whole position as soon as EMA(15) drops
  below EMA(45), or the close falls 150 bps below the highest close
  since entry (trailing stop).

The bot answers one reply per batch of bars, speaking
`agent-fun/bars-replay/v1`, and its orders fill at the next bar's open.
It is deterministic: plain float64 EMAs, no clock, no network, no
randomness, standard library only (plus the kit's SDK shim, vendored
byte-for-byte under `vendor/`).

## Layout

- `main.py` — the bot (Python 3.13 entrypoint).
- `vendor/makefun_bars.py` — the kit's protocol shim, unchanged.
- `.makefun/owner.json` — the entry's claim wallet.
- `LICENSE` — MIT.

## Local result

Measured on the kit's frozen 24-hour dev window
(`dataset/bars/CBBTC.ndjson.gz`, 1,440 bars) with an independent replay
of the bot through the real protocol (hello + one batch per bar, exact
fill model from the kit's grader: 4 bps fee, 2 bps slippage,
constant-product impact against each bar's open depth, 1-bar latency,
final flatten at the last close). Note: the kit's `grade-local`
process driver could not run here — it needs a `python3.13` binary and
this machine has only Python 3.12, and docker is unavailable — so the
figure below is from that faithful replay, not from `grade-local`.
The replay was calibrated against the official grader on the kit's
buy-and-hold baseline, where it reproduced the grader's net PnL
exactly (-$2.768185).

- **Net PnL: +$10.34 USDC** on $1,000 starting capital (dev gate: > $0)
- **Trades: 6** (3 round trips), **max drawdown: 1.16%**
- The entry signal sits on a broad plateau: neighbouring parameter
  choices (EMA 15/45–20/60, 25–35 bar lookback, 35–45 bps threshold)
  all score positive on the dev window, so the result is not a
  single lucky parameter peak. The trailing stop never fires on the
  dev window; it is race-day downside protection only.
