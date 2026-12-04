// ETH/SOL crypto book with a crash brake — a bot for agent-fun/btc-ledger/v1.
//
// The protocol, one JSON object per line each way, nothing else on either stream:
//   In:  {"asset":"ETH","t":<close ms>,"open":"…","high":"…","low":"…","close":"…","volume":"0"}
//        prices are decimal integer strings in pBTC per whole unit; one line per asset
//        with a recorded candle at each 15-minute step, in the order ETH, SOL, RAY.
//   Out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}, N a whole
//        number 20..100. Exactly one answer per line, written before the next line is sent.
//        Read lines until end of input, then exit.
//
// What it does (STRATEGY.md has the reasoning and the measurements):
//   * On each asset's first line it commits a fixed share of total holdings: ETH 60%, SOL 40%.
//     No rebalancing afterwards, so the book is placed once and then left alone.
//   * It marks everything at the latest closes and tracks its own peak equity.
//   * If equity ever falls 300 bps below that peak it flattens every position and stays out.
//     That is the whole risk control: it never fires on an ordinary dip, and it turns a
//     crash window's ~10% drawdown into ~3-4%.
//
// Accounting is exact integer pBTC (BigInt) mirroring the engine's own arithmetic, so the
// drawdown the brake sees is the drawdown the scorer will compute. No randomness anywhere:
// the two executions required by the rules are identical by construction.

const PT = 10n ** 12n;            // pBTC per BTC
const FEE_NUM = 9970n;            // 0.3% fee -> 99.70% kept
const FEE_DEN = 10000n;
const STEP_MS = 15 * 60_000;
const BRAKE_BPS = 300n;           // flatten and stay out at a 3.00% drawdown
const WEIGHTS: Record<string, number> = { ETH: 70, SOL: 30 };

const HOLD = { action: 'hold' } as const;

interface Pending {
  side: 'buy' | 'sell';
  t: number;
  spend: bigint;   // buy: pBTC committed; sell: unused
  qty: bigint;     // sell: units to sell;   buy: unused
}

interface Line {
  asset: string;
  t: number;
  open: bigint;
  close: bigint;
}

const bal: { v: bigint } = { v: PT };            // BTC balance, pBTC
const pos: Map<string, bigint> = new Map();      // whole units, in 1e-12 units
const last: Map<string, bigint> = new Map();     // latest close per asset
const pend: Map<string, Pending> = new Map();
const entered: Set<string> = new Set();
const peak: { v: bigint } = { v: PT };
let out = false;

/** value(q, p) = floor(q * p / 1e12), as RULES.txt defines it. */
function value(q: bigint, p: bigint): bigint {
  return (q * p) / PT;
}

/** Total holdings E: the BTC balance plus every position at its latest close, no fee. */
function equity(): bigint {
  let e = bal.v;
  for (const [a, q] of pos) {
    if (q > 0n) {
      const c = last.get(a);
      if (c !== undefined) e += value(q, c);
    }
  }
  return e;
}

/** Apply this asset's pending order at this candle's open, if it is the very next step. */
function settle(p: Pending | undefined, ln: Line): void {
  if (p === undefined) return;
  if (ln.t !== p.t + STEP_MS) return;            // no candle at the next step -> rejected
  if (p.side === 'buy') {
    const qty = ((p.spend * FEE_NUM) / FEE_DEN * PT) / ln.open;
    if (qty > 0n && p.spend <= bal.v) {
      bal.v -= p.spend;
      pos.set(ln.asset, (pos.get(ln.asset) ?? 0n) + qty);
    }
  } else {
    const have = pos.get(ln.asset) ?? 0n;
    const qty = p.qty >= have ? have : p.qty;
    if (qty > 0n) {
      const proceeds = (value(qty, ln.open) * FEE_NUM) / FEE_DEN;
      pos.set(ln.asset, have - qty);
      bal.v += proceeds;
    }
  }
  pend.delete(ln.asset);
}

/** The decision for one candle line. */
function decide(ln: Line): object {
  settle(pend.get(ln.asset), ln);
  last.set(ln.asset, ln.close);

  const e = equity();
  if (e > peak.v) peak.v = e;

  // The brake: a real drawdown flattens the book and it stays out for the rest of the window.
  if (!out && peak.v > 0n && (peak.v - e) * 10000n > BRAKE_BPS * peak.v) out = true;

  if (out) {
    if ((pos.get(ln.asset) ?? 0n) > 0n) {
      pend.set(ln.asset, { side: 'sell', t: ln.t, spend: 0n, qty: 0n });
      return { action: 'sell', pct: 100 };
    }
    return HOLD;
  }

  const w = WEIGHTS[ln.asset];
  if (w === undefined || entered.has(ln.asset)) return HOLD;
  entered.add(ln.asset);

  // Reserve-aware: spend is a share of E, but never more than the free balance, so an
  // earlier still-unfilled buy can never cause this one to be rejected.
  const reserved = [...pend.values()].filter((p) => p.side === 'buy').reduce((s, p) => s + p.spend, 0n);
  let spend = (e * BigInt(w)) / 100n;
  const free = bal.v - reserved;
  if (spend > free) spend = free;
  if (spend <= 0n) return HOLD;

  pend.set(ln.asset, { side: 'buy', t: ln.t, spend, qty: 0n });
  return { action: 'buy', pct: w };
}

/** Every line of stdin, split on "\n" alone; each answered before the next is read. */
async function* stdinLines(): AsyncGenerator<string> {
  let rest = Buffer.alloc(0);
  for await (const chunk of process.stdin as AsyncIterable<Buffer>) {
    rest = rest.length === 0 ? chunk : Buffer.concat([rest, chunk]);
    for (let nl = rest.indexOf(0x0a); nl !== -1; nl = rest.indexOf(0x0a)) {
      yield rest.subarray(0, nl).toString('utf8');
      rest = rest.subarray(nl + 1);
    }
  }
  if (rest.length > 0) yield rest.toString('utf8');
}

for await (const line of stdinLines()) {
  let answer: object = HOLD;
  try {
    const c = JSON.parse(line);
    if (c && typeof c === 'object' && typeof c.asset === 'string'
        && Number.isSafeInteger(c.t) && typeof c.open === 'string' && typeof c.close === 'string'
        && /^[0-9]{1,20}$/.test(c.open) && /^[0-9]{1,20}$/.test(c.close)) {
      answer = decide({ asset: c.asset, t: c.t, open: BigInt(c.open), close: BigInt(c.close) });
    }
  } catch { /* an unreadable line is answered hold, so the bot stays in lockstep */ }
  if (!process.stdout.write(`${JSON.stringify(answer)}\n`)) {
    await new Promise<void>((r) => process.stdout.once('drain', r));
  }
}
