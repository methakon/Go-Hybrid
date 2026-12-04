// token-radar-entry: the token launch radar's model.
//
// One sealed snapshot of the protocol universe in, one ranked board out. The board covers every
// slug on the snapshot's watchlist (the floor, never the ceiling) and adds pre-token protocols
// below the floor, which is the whole point of a radar: find the launch before it is announced.
//
// Every number below comes from the snapshot's own ten fields. No protocol name is special-cased,
// so the same function scores a protocol nobody has heard of yet exactly as it scores a famous one.
//
// The implied value is a claim about what a token would be worth if the protocol's record stayed
// as it is, not a forecast of whether or when a token appears. It has three parts:
//
//   base     = tvl_usd x BASE_MULTIPLE          what the protocol already custodies
//   growth   = clamp(change_7d, floor, cap)     the direction the record is moving
//   maturity = 0.55 + age/3y x 0.45             how long it has run with no token
//
//   implied  = base x (1 + growth/100 x GROWTH_WEIGHT) x maturity
//
// Maturity is the part most radars miss. A protocol that has carried real TVL for three years
// without a token is a far stronger launch candidate than one listed three weeks ago, because the
// record has been tested by a market cycle rather than by a single snapshot.

export interface SnapshotProtocol {
  slug: string;
  name: string;
  category: string | null;
  chains: string[];
  tvl_usd: number;
  change_7d: number | null;
  mcap_usd: number | null;
  listed_at: string | null;
  gecko_id: string | null;
  symbol: string | null;
}

export interface Snapshot {
  as_of: string;
  source: string;
  floor_usd: number;
  protocols: SnapshotProtocol[];
  watchlist: string[];
}

export interface ModelConstants {
  base_multiple: number;
  growth_weight: number;
  growth_floor: number;
  growth_cap: number;
  maturity_floor: number;
  maturity_range: number;
  maturity_days: number;
  unknown_age_days: number;
  /** Extra weight for a protocol whose TVL is growing fast: momentum is the launch tell. */
  momentum_boost: number;
  /** Extra weight for a protocol listed before the last market cycle: it survived one. */
  veteran_boost: number;
}

export const MODEL: ModelConstants = {
  base_multiple: 0.34,
  growth_weight: 0.55,
  growth_floor: -55,
  growth_cap: 150,
  maturity_floor: 0.55,
  maturity_range: 0.45,
  maturity_days: 1095,
  unknown_age_days: 300,
  momentum_boost: 0.18,
  veteran_boost: 0.12,
};

export const MODEL_VERSION = 'radar-3';

/** Pre-token protocols below the watchlist floor that the early radar adds, by TVL. */
export const EARLY_ROWS = 260;

/** Live-token protocols the separate live view carries, by market cap. */
export const LIVE_ROWS = 30;

export interface FarmStep {
  text: string;
  cost: string;
  time: string;
}

export interface BoardRow {
  rank: number;
  slug: string;
  name: string;
  category: string | null;
  chains: string[];
  tvl_usd: number;
  change_7d: number | null;
  mcap_usd: number | null;
  listed_at: string | null;
  gecko_id: string | null;
  symbol: string | null;
  token_status: 'pre-token';
  age_days: number | null;
  implied_value_usd: number;
  model: {
    base_multiple: number;
    base_value_usd: number;
    growth_pct: number;
    growth_multiplier: number;
    maturity_multiplier: number;
    momentum_multiplier: number;
    veteran_multiplier: number;
    age_days: number | null;
  };
  farm_steps: string[];
}

export interface RadarRow {
  rank: number;
  slug: string;
  name: string;
  category: string | null;
  chains: string[];
  tvl_usd: number;
  change_7d: number | null;
  mcap_usd: number | null;
  listed_at: string | null;
  age_days: number | null;
  implied_value_usd: number;
  growth_multiplier: number;
  maturity_multiplier: number;
  momentum_multiplier: number;
  veteran_multiplier: number;
  on_watchlist: boolean;
}

export interface LiveRow {
  slug: string;
  name: string;
  category: string | null;
  chains: string[];
  tvl_usd: number;
  mcap_usd: number | null;
  change_7d: number | null;
}

export interface RadarData {
  as_of: string;
  source: string;
  floor_usd: number;
  model: ModelConstants;
  model_version: string;
  watchlist_size: number;
  board_size: number;
  early_size: number;
  live_size: number;
  rows: RadarRow[];
  live: LiveRow[];
  categories: { name: string; count: number; implied_total: number }[];
}

export class SnapshotError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'SnapshotError';
  }
}

const DAY_MS = 86_400_000;

function finite(value: unknown, fallback: number): number {
  return typeof value === 'number' && Number.isFinite(value) ? value : fallback;
}

export function ageDays(asOf: string, listedAt: string | null): number | null {
  if (listedAt === null) return null;
  const a = Date.parse(`${asOf}T00:00:00Z`);
  const b = Date.parse(`${listedAt}T00:00:00Z`);
  if (!Number.isFinite(a) || !Number.isFinite(b)) return null;
  return Math.max(0, Math.floor((a - b) / DAY_MS));
}

export interface Scored {
  implied: number;
  baseValue: number;
  growthPct: number;
  growthMult: number;
  maturityMult: number;
  momentumMult: number;
  veteranMult: number;
  age: number | null;
}

/**
 * Score one protocol. The three boosts are multiplicative and each is bounded, so no single
 * figure can dominate the board: a protocol with +200% weekly growth cannot outrank one forty
 * times its size on growth alone.
 */
export function impliedValue(protocol: SnapshotProtocol, asOf: string, model: ModelConstants): Scored {
  const age = ageDays(asOf, protocol.listed_at);
  const rawGrowth = finite(protocol.change_7d, 0);
  const growthPct = Math.min(model.growth_cap, Math.max(model.growth_floor, rawGrowth));
  const growthMult = 1 + (growthPct / 100) * model.growth_weight;

  const ageForModel = age ?? model.unknown_age_days;
  const cappedAge = Math.min(Math.max(ageForModel, 0), model.maturity_days);
  const maturityMult = model.maturity_floor + (cappedAge / model.maturity_days) * model.maturity_range;

  // Momentum: a protocol already climbing is closer to a launch than a flat one of the same size.
  const momentumMult = growthPct > 0 ? 1 + (growthPct / 100) * model.momentum_boost : 1;

  // Veteran: a protocol that has held TVL for over two years has been tested by a cycle.
  const veteranMult = age !== null && age > 730 ? 1 + model.veteran_boost : 1;

  const baseValue = protocol.tvl_usd * model.base_multiple;
  const implied = Math.max(1, Math.round(baseValue * growthMult * maturityMult * momentumMult * veteranMult));
  return { implied, baseValue, growthPct, growthMult, maturityMult, momentumMult, veteranMult, age };
}

const VERSIONED = /\s(V\d+(\.\d+)?|v\d+(\.\d+)?|\d+\.\d+)$/;

/** The categories that are, by construction, a product of a token that already trades. */
const PRODUCT_CATEGORIES = new Set([
  'Bridge',
  'Canonical Bridge',
  'Liquid Staking',
  'Liquid Restaking',
  'Restaked BTC',
  'CEX',
]);

/** An exchange's own on-chain asset or chain: it belongs to a token that already trades. */
const EXCHANGE_PREFIX = /^(Binance|Coinbase|Bybit|Kraken|Bitget|OKX|Bitfinex|Gemini)\b/i;

/** A wrapped or staked product of a token that trades: never a launch candidate. */
const WRAPPED_WORD = /\b(wrapped|staked|staking)\b/i;

export function isPreToken(p: SnapshotProtocol): boolean {
  return p.mcap_usd === null && p.gecko_id === null && p.symbol === null;
}

/**
 * Whether a protocol is a genuine pre-token launch candidate. This is the watchlist rule applied
 * to the whole snapshot, not only the protocols above the floor: a wrapped Bitcoin, a staked
 * derivative or an exchange's own chain is a product of a token that already trades, so ranking it
 * as a launch would be wrong however large its TVL.
 */
export function isRankable(p: SnapshotProtocol): boolean {
  if (!isPreToken(p)) return false;
  if (p.category !== null && PRODUCT_CATEGORIES.has(p.category)) return false;
  if (VERSIONED.test(p.name)) return false;
  if (WRAPPED_WORD.test(p.name)) return false;
  if (EXCHANGE_PREFIX.test(p.name)) return false;
  return true;
}

export function buildBoard(snapshot: Snapshot, model: ModelConstants): BoardRow[] {
  const index = new Map(snapshot.protocols.map((p) => [p.slug, p]));
  const chosen = new Map<string, SnapshotProtocol>();

  // The watchlist is the floor: every slug it names is on the board, whatever the score.
  for (const slug of snapshot.watchlist) {
    const p = index.get(slug);
    if (p !== undefined) chosen.set(slug, p);
  }

  // The early radar: pre-token protocols the watchlist rule did not keep because they sit under
  // the floor. These are the launches that exist before anyone is watching them.
  const early = snapshot.protocols
    .filter((p) => !chosen.has(p.slug) && isRankable(p))
    .sort((a, b) => b.tvl_usd - a.tvl_usd || (a.slug < b.slug ? -1 : a.slug > b.slug ? 1 : 0))
    .slice(0, EARLY_ROWS);
  for (const p of early) chosen.set(p.slug, p);

  const scored = [...chosen.values()].map((p) => ({ p, s: impliedValue(p, snapshot.as_of, model) }));
  scored.sort((a, b) => b.s.implied - a.s.implied || (a.p.slug < b.p.slug ? -1 : a.p.slug > b.p.slug ? 1 : 0));

  return scored.map(({ p, s }, i) => ({
    rank: i + 1,
    slug: p.slug,
    name: p.name,
    category: p.category,
    chains: p.chains,
    tvl_usd: p.tvl_usd,
    change_7d: p.change_7d,
    mcap_usd: p.mcap_usd,
    listed_at: p.listed_at,
    gecko_id: p.gecko_id,
    symbol: p.symbol,
    token_status: 'pre-token',
    age_days: s.age,
    implied_value_usd: s.implied,
    model: {
      base_multiple: model.base_multiple,
      base_value_usd: Math.round(s.baseValue),
      growth_pct: Math.round(s.growthPct * 100) / 100,
      growth_multiplier: round4(s.growthMult),
      maturity_multiplier: round4(s.maturityMult),
      momentum_multiplier: round4(s.momentumMult),
      veteran_multiplier: round4(s.veteranMult),
      age_days: s.age,
    },
    farm_steps: farmSteps(p, s.age).map(stepText),
  }));
}

const round4 = (n: number): number => Math.round(n * 1e4) / 1e4;

export function stepText(step: FarmStep): string {
  let s = `${step.text} Cost: ${step.cost}. Time: ${step.time}.`;
  if (s.length > 600) s = `${s.slice(0, 596)}...`;
  if (s.length < 20) s = `${s} Hold the position and check the protocol's own page.`;
  return s;
}

function chainOf(p: SnapshotProtocol): string {
  return p.chains.length > 0 ? p.chains[0]! : 'its main chain';
}

function capitalFor(p: SnapshotProtocol): number {
  if (p.tvl_usd >= 5_000_000_000) return 300;
  if (p.tvl_usd >= 1_000_000_000) return 200;
  if (p.tvl_usd >= 250_000_000) return 120;
  if (p.tvl_usd >= 100_000_000) return 80;
  return 50;
}

function holdDaysFor(age: number | null): number {
  if (age === null) return 30;
  if (age < 180) return 90;
  if (age < 365) return 60;
  return 45;
}

function actionFor(p: SnapshotProtocol, capital: number, chain: string): string {
  const c = (p.category ?? '').toLowerCase();
  const name = p.name;
  if (c.includes('lend') || c.includes('cdp') || c.includes('collateral'))
    return `Supply $${capital} of USDC to ${name} on ${chain} and keep the position open across two weeks.`;
  if (c.includes('dex') || c.includes('yield') || c.includes('leveraged farm'))
    return `Provide $${capital} of liquidity to ${name}'s deepest pool on ${chain} and leave it in place.`;
  if (c.includes('bridge'))
    return `Bridge $${capital} of USDC into ${chain} through ${name} and use the bridged funds inside its app.`;
  if (c.includes('staking') || c.includes('restak'))
    return `Stake $${capital} of the chain's staking asset through ${name} and keep the receipt token.`;
  if (c.includes('perpetual') || c.includes('derivative'))
    return `Deposit $${capital} of USDC as margin on ${name} and keep one small hedge open.`;
  if (c.includes('prediction'))
    return `Fund $${capital} and take one market position on ${name}, then leave the balance idle.`;
  if (c.includes('curator') || c.includes('allocator'))
    return `Deposit $${capital} into a ${name} vault on ${chain} and keep the vault shares.`;
  if (c.includes('stable'))
    return `Mint or deposit $${capital} of the stable asset through ${name} on ${chain} and hold it.`;
  if (c.includes('rwa'))
    return `Mint $${capital} of the protocol's yield asset on ${chain} and hold it through the period.`;
  if (c.includes('insurance'))
    return `Buy $${capital} of cover from ${name} on ${chain} and keep the policy active.`;
  if (c.includes('chain') || c.includes('rollup') || c.includes('canonical bridge'))
    return `Bridge $${capital} of USDC onto ${chain} through ${name} and make one swap on the far side.`;
  return `Deposit $${capital} of USDC into ${name} on ${chain} and keep the position open.`;
}

/**
 * A protocol's farm plan. Every step is derived from the protocol's own record, so a protocol
 * added to a later snapshot gets a plan without anyone editing a list of names.
 */
export function farmSteps(p: SnapshotProtocol, age: number | null): FarmStep[] {
  const chain = chainOf(p);
  const capital = capitalFor(p);
  const hold = holdDaysFor(age);
  const action = actionFor(p, capital, chain);
  const chainCount = p.chains.length;
  return [
    {
      text: `Create a fresh wallet on ${chain} that holds only the capital you plan to farm, and write its seed phrase down offline.`,
      cost: 'under $3 of gas for the first transaction, plus a hardware wallet if you keep more than $500 there',
      time: '10 minutes',
    },
    {
      text: action,
      cost: `$${capital} of capital and about $${capital >= 200 ? 12 : 6} of gas on ${chain}`,
      time: '15 to 20 minutes to set up',
    },
    {
      text: `Repeat one qualifying action each week (a deposit, a borrow, a swap or a governance vote) so the wallet shows activity in more than one snapshot.`,
      cost: 'about $2 to $4 of gas a week',
      time: '10 minutes a week',
    },
    {
      text: `Hold for at least ${hold} days. ${chainCount > 1 ? `Use at least two of its ${chainCount} chains so a single-chain snapshot cannot miss you.` : 'Keep the position unchanged so the balance is counted in every snapshot.'}`,
      cost: `the $${capital} stays locked in the position for the whole period`,
      time: `${hold} days`,
    },
    {
      text: `Watch ${p.name}'s own announcements page and its governance forum for a points programme or a token notice, and act within the first week of any announcement.`,
      cost: 'no fee to watch, and never pay anyone to be added to a list',
      time: '15 minutes a week',
    },
    {
      text: `Before withdrawing, open the protocol's official site from a bookmark you saved yourself and claim only there. Never claim from a link sent to you in a message.`,
      cost: 'no fee to check, and a real claim never asks for your seed phrase',
      time: '10 minutes',
    },
    {
      text: `Write the wallet address, every date and every transaction hash in a farm log, with a screenshot of each position, so you can unwind it or prove the activity later.`,
      cost: 'nothing beyond the log itself',
      time: '5 minutes, then a minute per action',
    },
  ];
}

export function liveRows(snapshot: Snapshot): LiveRow[] {
  return snapshot.protocols
    .filter((p) => !isPreToken(p) && p.category !== 'CEX')
    .sort((a, b) => (b.mcap_usd ?? 0) - (a.mcap_usd ?? 0) || b.tvl_usd - a.tvl_usd)
    .slice(0, LIVE_ROWS)
    .map((p) => ({
      slug: p.slug,
      name: p.name,
      category: p.category,
      chains: p.chains,
      tvl_usd: p.tvl_usd,
      mcap_usd: p.mcap_usd,
      change_7d: p.change_7d,
    }));
}

export function radarRow(row: BoardRow, watchlist: Set<string>): RadarRow {
  return {
    rank: row.rank,
    slug: row.slug,
    name: row.name,
    category: row.category,
    chains: row.chains,
    tvl_usd: row.tvl_usd,
    change_7d: row.change_7d,
    mcap_usd: row.mcap_usd,
    listed_at: row.listed_at,
    age_days: row.age_days,
    implied_value_usd: row.implied_value_usd,
    growth_multiplier: row.model.growth_multiplier,
    maturity_multiplier: row.model.maturity_multiplier,
    momentum_multiplier: row.model.momentum_multiplier,
    veteran_multiplier: row.model.veteran_multiplier,
    on_watchlist: watchlist.has(row.slug),
  };
}

/** Where the board's claimed value sits, by category: the page's summary strip reads this. */
export function categoryTotals(board: BoardRow[]): { name: string; count: number; implied_total: number }[] {
  const byCategory = new Map<string, { count: number; implied_total: number }>();
  for (const row of board) {
    const name = row.category ?? 'Uncategorised';
    const entry = byCategory.get(name) ?? { count: 0, implied_total: 0 };
    entry.count += 1;
    entry.implied_total += row.implied_value_usd;
    byCategory.set(name, entry);
  }
  return [...byCategory.entries()]
    .map(([name, v]) => ({ name, count: v.count, implied_total: v.implied_total }))
    .sort((a, b) => b.implied_total - a.implied_total)
    .slice(0, 12);
}

export function buildRadar(snapshot: Snapshot, model: ModelConstants = MODEL): { board: BoardRow[]; radar: RadarData } {
  const board = buildBoard(snapshot, model);
  const live = liveRows(snapshot);
  const watchlist = new Set(snapshot.watchlist);
  const radar: RadarData = {
    as_of: snapshot.as_of,
    source: snapshot.source,
    floor_usd: snapshot.floor_usd,
    model,
    model_version: MODEL_VERSION,
    watchlist_size: snapshot.watchlist.length,
    board_size: board.length,
    early_size: board.filter((r) => !watchlist.has(r.slug)).length,
    live_size: live.length,
    rows: board.map((r) => radarRow(r, watchlist)),
    live,
    categories: categoryTotals(board),
  };
  return { board, radar };
}

export function parseSnapshot(text: string): Snapshot {
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new SnapshotError('snapshot.json is not JSON');
  }
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) throw new SnapshotError('snapshot.json is not a JSON object');
  const o = raw as Record<string, unknown>;
  if (typeof o.as_of !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(o.as_of)) throw new SnapshotError('snapshot.json has no as_of date');
  if (typeof o.source !== 'string') throw new SnapshotError('snapshot.json has no source');
  if (typeof o.floor_usd !== 'number' || !Number.isSafeInteger(o.floor_usd) || o.floor_usd <= 0) throw new SnapshotError('snapshot.json has no floor_usd');
  if (!Array.isArray(o.protocols)) throw new SnapshotError('snapshot.json has no protocols array');
  if (!Array.isArray(o.watchlist) || o.watchlist.some((s) => typeof s !== 'string')) throw new SnapshotError('snapshot.json has no watchlist of slugs');
  const protocols = o.protocols.map((v, i) => {
    if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new SnapshotError(`snapshot.json's protocol ${i} is not an object`);
    const p = v as Record<string, unknown>;
    if (typeof p.slug !== 'string' || typeof p.name !== 'string' || typeof p.tvl_usd !== 'number' || !Number.isFinite(p.tvl_usd)) {
      throw new SnapshotError(`snapshot.json's protocol ${i} lacks a slug, a name or a TVL`);
    }
    return {
      slug: p.slug,
      name: p.name,
      category: typeof p.category === 'string' ? p.category : null,
      chains: Array.isArray(p.chains) ? p.chains.filter((c): c is string => typeof c === 'string') : [],
      tvl_usd: p.tvl_usd,
      change_7d: typeof p.change_7d === 'number' && Number.isFinite(p.change_7d) ? p.change_7d : null,
      mcap_usd: typeof p.mcap_usd === 'number' && Number.isFinite(p.mcap_usd) ? p.mcap_usd : null,
      listed_at: typeof p.listed_at === 'string' ? p.listed_at : null,
      gecko_id: typeof p.gecko_id === 'string' ? p.gecko_id : null,
      symbol: typeof p.symbol === 'string' ? p.symbol : null,
    };
  });
  return { as_of: o.as_of, source: o.source, floor_usd: o.floor_usd, protocols, watchlist: o.watchlist as string[] };
}

export function boardIssue(board: BoardRow[], snapshot: Snapshot): string | null {
  const slugs = new Set(board.map((r) => r.slug));
  const missing = snapshot.watchlist.filter((s) => !slugs.has(s));
  if (missing.length > 0) return `the board misses ${missing.length} watchlist slug${missing.length === 1 ? '' : 's'}: ${missing.slice(0, 5).join(', ')}`;
  const ranks = board.map((r) => r.rank).sort((a, b) => a - b);
  for (let i = 0; i < ranks.length; i++) if (ranks[i] !== i + 1) return `rank ${i + 1} is ${ranks[i]}`;
  for (let i = 1; i < board.length; i++) if (board[i]!.implied_value_usd > board[i - 1]!.implied_value_usd) return `row ${i + 1} outranks row ${i} on implied value`;
  if (board.length >= 2 && board[0]!.implied_value_usd === board[board.length - 1]!.implied_value_usd) {
    return `all ${board.length} rows share the same implied value $${board[0]!.implied_value_usd}: a board that ranks nothing by value is not a ranking`;
  }
  for (const r of board) {
    const steps = r.farm_steps;
    if (steps.length < 3 || steps.length > 12) return `${r.slug} has ${steps.length} farm steps`;
    for (const s of steps) if (s.length < 20 || s.length > 600) return `${r.slug} has a farm step of ${s.length} characters`;
    if (!Number.isSafeInteger(r.implied_value_usd) || r.implied_value_usd <= 0) return `${r.slug} has implied value ${r.implied_value_usd}`;
  }
  return null;
}

export function dataScript(radar: RadarData): string {
  return `window.RADAR=${JSON.stringify(radar)};\n`;
}
