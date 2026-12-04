# BTC Ledger bot — ETH/SOL book with a crash brake

An entry for make.fun's *BTC Ledger: Trade 14 Assets, Keep the Most BTC*
(`u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`).

The bot places a fixed ETH/SOL book against BTC once, then defends only the tail: if its own
equity falls 300 bps below its peak it flattens and stays out. `STRATEGY.md` has the reasoning
and every number quoted here.

## Run it

The harness runs `node main.ts` with the repository mounted at `/bot`, and streams one candle
line per 15-minute step on stdin, expecting exactly one decision line per input line:

```bash
printf '%s\n' '{"asset":"ETH","t":1796084100000,"open":"27993967429","high":"28094371100","low":"27888525109","close":"27964165197","volume":"0"}' \
  | node main.ts
# {"action":"buy","pct":70}
```

## Grade it against the published dev kit

```bash
node cli/makefun.mjs grade-local --kit <kit dir> --bot <this repo> --driver process
```

Measured on the kit's 288-step practice window: **score 1.0599**, final BTC 1.0813,
worst drawdown 1.98%, 2 trades, 0 rejected decisions, both executions byte-identical.

## Files

| path | what it is |
|---|---|
| `main.ts` | the bot: the whole entry, one file, no dependencies, no network |
| `STRATEGY.md` | how it decides, the measurements behind the parameters, and what was rejected |
