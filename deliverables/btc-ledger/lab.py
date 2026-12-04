#!/usr/bin/env python3
"""CLEAN experiment harness.

Bug fixed: the earlier scripts built one strategy closure and re-ran it across
windows, so per-asset state leaked between runs and results were meaningless.
Here every (strategy, window) pair gets a fresh state object from a factory.

Scoring honours the competition's rules:
  * score = F x (1 - worst drawdown), exact integers, floored once
  * an entry with 0 filled trades is DISQUALIFIED, so it scores 0 here
"""
import json, random, sys
sys.path.insert(0, '/home/opc/projects/earnmoney/work/btc-ledger')
from engine import read_lines, run, ASSETS, P

BASE = read_lines('/home/opc/projects/earnmoney/work/btc-ledger/practice.ndjson')


def steps_of(lines):
    idx, order = {}, []
    for ln in lines:
        t = ln['t']
        if t not in idx:
            idx[t] = []
            order.append(t)
        idx[t].append(ln)
    return order, idx


ORDER, IDX = steps_of(BASE)


def resample(seed, block=12):
    rng = random.Random(seed)
    n = len(ORDER)
    out = []
    for _ in range((n + block - 1) // block):
        s = rng.randrange(0, n - block + 1)
        out.extend(ln for k in range(block) if s + k < n for ln in IDX[ORDER[s + k]])
    return out[:n * 3]


def mirror(lines):
    """Alt/BTC ratio path inverted -> a window where the trade goes the other way."""
    order, idx = steps_of(lines)
    first = {}
    out = []
    for t in order:
        for ln in idx[t]:
            a = ln['asset']
            f = first.setdefault(a, ln['c'])
            nc = (f * f) // ln['c']
            no = (f * f) // ln['o']
            out.append({'asset': a, 't': t, 'o': no,
                        'h': max(no, nc, (f * f) // ln['l']),
                        'l': min(no, nc, (f * f) // ln['h']), 'c': nc})
    return out


# ---------------- strategy factories ----------------

def f_hodl(pct=100, asset='ETH'):
    def make():
        st = {'done': False}

        def decide(state, ln):
            if st['done'] or ln['asset'] != asset:
                return None
            st['done'] = True
            return ('buy', pct)
        return decide
    return make


def f_trend(N=8, entry=100, exit_=-50, size=25, seed_pct=20, seed_asset='ETH'):
    """Seed one trade (bar safety), then trend-follow each asset independently."""
    def make():
        hist = {a: [] for a in ASSETS}
        held = {a: False for a in ASSETS}
        st = {'seeded': False}

        def decide(state, ln):
            a = ln['asset']
            h = hist[a] = hist[a] + [ln['c']]
            if len(h) > N + 1:
                h.pop(0)
            if not st['seeded'] and a == seed_asset:
                st['seeded'] = True
                held[a] = True
                return ('buy', seed_pct)
            if len(h) <= N:
                return None
            mom = (h[-1] / h[-1 - N] - 1) * 1e4
            if held[a] and mom < exit_:
                held[a] = False
                return ('sell', 100)
            if not held[a] and mom > entry:
                held[a] = True
                return ('buy', size)
            return None
        return decide
    return make


def f_brake(N=8, entry=100, exit_=-50, size=25, seed_pct=20, brake=200, cool=8,
            resume_bps=0):
    """Trend per asset + a portfolio drawdown brake that flattens and sits out."""
    def make():
        hist = {a: [] for a in ASSETS}
        held = {a: False for a in ASSETS}
        peak = [P]
        cd = [0]
        st = {'seeded': False}

        def decide(state, ln):
            a = ln['asset']
            h = hist[a] = hist[a] + [ln['c']]
            if len(h) > N + 1:
                h.pop(0)
            e = state['e']
            if e > peak[0]:
                peak[0] = e
            if cd[0] > 0:
                cd[0] -= 1
            if not st['seeded'] and a == 'ETH':
                st['seeded'] = True
                held[a] = True
                peak[0] = e
                return ('buy', seed_pct)
            if brake and peak[0] > 0 and (peak[0] - e) * 1e4 / peak[0] > brake:
                if held[a]:
                    held[a] = False
                    cd[0] = cool
                    return ('sell', 100)
                return None
            if len(h) <= N:
                return None
            mom = (h[-1] / h[-1 - N] - 1) * 1e4
            if held[a] and mom < exit_:
                held[a] = False
                return ('sell', 100)
            if not held[a] and mom > entry and cd[0] == 0:
                held[a] = True
                return ('buy', size)
            return None
        return decide
    return make


def f_trail(N=8, entry=100, size=25, seed_pct=20, trail=300, brake=250, cool=8):
    """Trend entry with a per-position trailing stop off the post-entry high close."""
    def make():
        hist = {a: [] for a in ASSETS}
        held = {a: False for a in ASSETS}
        hw = {a: None for a in ASSETS}
        peak = [P]
        cd = [0]
        st = {'seeded': False}

        def decide(state, ln):
            a = ln['asset']
            h = hist[a] = hist[a] + [ln['c']]
            if len(h) > N + 1:
                h.pop(0)
            e = state['e']
            if e > peak[0]:
                peak[0] = e
            if cd[0] > 0:
                cd[0] -= 1
            if not st['seeded'] and a == 'ETH':
                st['seeded'] = True
                held[a] = True
                hw[a] = ln['c']
                peak[0] = e
                return ('buy', seed_pct)
            if brake and peak[0] > 0 and (peak[0] - e) * 1e4 / peak[0] > brake:
                if held[a]:
                    held[a] = False
                    hw[a] = None
                    cd[0] = cool
                    return ('sell', 100)
                return None
            if held[a]:
                if hw[a] is None or ln['c'] > hw[a]:
                    hw[a] = ln['c']
                if trail and (hw[a] - ln['c']) * 1e4 / hw[a] > trail:
                    held[a] = False
                    hw[a] = None
                    return ('sell', 100)
            if len(h) <= N:
                return None
            mom = (h[-1] / h[-1 - N] - 1) * 1e4
            if held[a] and mom < 0:
                held[a] = False
                hw[a] = None
                return ('sell', 100)
            if not held[a] and mom > entry and cd[0] == 0:
                held[a] = True
                hw[a] = ln['c']
                return ('buy', size)
            return None
        return decide
    return make


def score_of(factory, lines):
    r = run(lines, factory())
    return r['score'] if r['trades'] >= 1 else 0


def evaluate(factory, wins):
    sc = sorted(score_of(factory, w) for w in wins)
    return {'min': sc[0], 'p10': sc[int(len(sc) * .1)],
            'median': sc[len(sc) // 2], 'best': sc[-1]}


WINS = [BASE] + [resample(s) for s in range(31)]
DOWN = [mirror(BASE)]

if __name__ == '__main__':
    rows = []
    rows.append(('HODL 100 ETH', evaluate(f_hodl(100), WINS), score_of(f_hodl(100), mirror(BASE))))
    for N in (4, 6, 8, 12):
        for entry in (50, 150, 250):
            for size in (20, 25, 34):
                rows.append((f'trend N={N} e={entry} sz={size}',
                             evaluate(f_trend(N, entry, -50, size), WINS),
                             score_of(f_trend(N, entry, -50, size), mirror(BASE))))
    for N in (6, 8, 12):
        for entry in (100, 200):
            for size in (20, 25):
                for brake in (150, 250, 400):
                    rows.append((f'brake N={N} e={entry} sz={size} b={brake}',
                                 evaluate(f_brake(N, entry, -50, size, 20, brake, 8), WINS),
                                 score_of(f_brake(N, entry, -50, size, 20, brake, 8), mirror(BASE))))
    for N in (6, 8, 12):
        for size in (20, 25):
            for tr in (200, 350, 600):
                rows.append((f'trail N={N} sz={size} tr={tr}',
                             evaluate(f_trail(N, 100, size, 20, tr, 250, 8), WINS),
                             score_of(f_trail(N, 100, size, 20, tr, 250, 8), mirror(BASE))))

    rows.sort(key=lambda r: (r[1]['median'], r[1]['min']), reverse=True)
    print(f'{"median":>14} {"p10":>14} {"min":>14} {"down":>14}  name')
    for name, ev, down in rows[:24]:
        print(f'{ev["median"]:>14} {ev["p10"]:>14} {ev["min"]:>14} {down:>14}  {name}')
    json.dump([{'name': n, **ev, 'down': d} for n, ev, d in rows],
              open('/home/opc/projects/earnmoney/work/btc-ledger/clean_boot.json', 'w'), indent=1)
