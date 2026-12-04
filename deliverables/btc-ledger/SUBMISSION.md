# BTC Ledger entry — submitted artifact

Submitted to make.fun competition `u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4`
(*BTC Ledger: Trade 14 Assets, Keep the Most BTC*, $50 escrow, 3 paid places).

| field | value |
|---|---|
| submission id | `01a241c6-93c1-704b-9f38-0e8630f1ed2d` |
| title | ETH/SOL book with a crash brake |
| claim code | `AF-ZEX9V-VJAVT-9BMHT-PWDAZ` |
| source bundle | `bundle:bc698a2975b3607631ca1af9d5356a249b30b7c6` @ `2abe6616c025` |
| drand anchor | round 34532123 |
| payout wallet | `66pPC4i1SL11X6dqiEeEN8pFqYPrp2jCYSJXdhu8j3Nn` |
| live score | **1059880620297** (1.0599), F 1.0813, DD 1.98%, 2 trades |
| dev rank | **42 of 480** |
| closes | 2026-12-11T12:00Z, results 2026-12-14 |

## Files

| file | what it is |
|---|---|
| `main.ts` | the submitted bot (also `work/btc-ledger/repo/main.ts`, the submitted commit) |
| `STRATEGY.md` | the reasoning, the measurements, and what was rejected |
| `README.md` | the entry's own readme |
| `engine.py` | the scorer reimplementation, validated bit-for-bit against the house baseline |
| `lab.py` | the clean experiment harness (fresh state per resampled window) |

## Why the engine matters

`engine.py` replays any action log through an exact model of the house scorer. It was validated
by replaying the kit's own momentum baseline: it reproduces score `620892344722`, final
`787967223127`, 440 trades, fees `232407921365` and drawdown `212032` ppm — all five published
numbers — from the same inputs.

Two traps it caught, both of which would have produced silently wrong work:

1. **The kit's dataset is in USD; the harness streams alt/BTC ratios.** A simulator reading
   `dataset/candles/*.ndjson.gz` directly mis-scores every strategy.
2. **State leaks across resampled windows** unless the strategy object is rebuilt per run,
   which manufactures false medians of exactly 1.0 for any bot that stops trading.

Re-run the validation:

```bash
cd work/btc-ledger
/usr/bin/python3 build_input.py     # USD dataset -> the harness's real pBTC lines
/usr/bin/python3 engine.py          # asserts MATCH: True against the five published numbers
```
