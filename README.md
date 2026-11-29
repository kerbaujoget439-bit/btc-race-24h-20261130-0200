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
  below EMA(45).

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
(`dataset/bars/CBBTC.ndjson.gz`, 1,440 bars) — see the revision history
for the exact figure.
