#!/usr/bin/env python3
"""Engine replay over the real harness input lines (asset priced in BTC).

Reads practice.ndjson (or any ndjson), runs a decide() callback lockstep,
and scores exactly per RULES.txt.
"""
import json, sys

P = 10 ** 12
FEE_NUM, FEE_DEN = 9970, 10000
ASSETS = ('ETH', 'SOL', 'RAY')


def read_lines(path):
    out = []
    with open(path) as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                d = json.loads(ln)
                out.append({'asset': d['asset'], 't': d['t'], 'o': int(d['open']),
                            'h': int(d['high']), 'l': int(d['low']), 'c': int(d['close'])})
    return out


def value(q, p):
    return (q * p) // P


def run(lines, decide):
    """decide(state, line) -> None | ('buy',pct) | ('sell',pct)"""
    bal = P
    pos = {a: 0 for a in ASSETS}
    last = {}
    pending = []
    trades = rejected = fees = 0
    per_asset = {a: {'trades': 0, 'fees': 0} for a in ASSETS}
    equity = [P]
    step = -1
    cur_t = None

    def holdings():
        e = bal
        for a in ASSETS:
            if pos[a] and a in last:
                e += value(pos[a], last[a])
        return e

    def fill_at_open():
        nonlocal bal, trades, rejected, fees
        for (a, side, pct, amt) in pending:
            row = op.get(a)
            if row is None:
                rejected += 1
                continue
            if side == 'buy':
                if amt > bal:
                    rejected += 1
                    continue
                qty = ((amt * FEE_NUM // FEE_DEN) * P) // row
                if qty == 0:
                    rejected += 1
                    continue
                bal -= amt
                pos[a] += qty
                f = amt - (amt * FEE_NUM // FEE_DEN)
                fees += f
                per_asset[a]['fees'] += f
                trades += 1
                per_asset[a]['trades'] += 1
            else:
                if pos[a] == 0 or amt == 0:
                    rejected += 1
                    continue
                qty = min(amt, pos[a])
                gross = value(qty, row)
                proceeds = (gross * FEE_NUM) // FEE_DEN
                pos[a] -= qty
                bal += proceeds
                f = gross - proceeds
                fees += f
                per_asset[a]['fees'] += f
                trades += 1
                per_asset[a]['trades'] += 1

    i = 0
    n = len(lines)
    while i < n:
        t = lines[i]['t']
        # group this step's lines
        j = i
        op = {}
        while j < n and lines[j]['t'] == t:
            op[lines[j]['asset']] = lines[j]['o']
            j += 1
        # fills at this step's opens
        fill_at_open()
        pending = []
        step += 1
        # mark closes for every asset with a line at this step, then decide in order
        for k in range(i, j):
            ln = lines[k]
            last[ln['asset']] = ln['c']
            e = holdings()
            res = decide(dict(bal=bal, pos=dict(pos), last=dict(last), e=e, step=step,
                              asset=ln['asset']), ln)
            if res is None:
                continue
            side, pct = res
            if side == 'buy':
                spend = (e * pct) // 100
                resv = sum(x[3] for x in pending if x[1] == 'buy')
                if spend > bal - resv or spend == 0:
                    rejected += 1
                    continue
                pending.append((ln['asset'], 'buy', pct, spend))
            else:
                lc = last.get(ln['asset']) or ln['c']
                amt = (((e * pct) // 100) * P) // lc
                if pos[ln['asset']] == 0 or amt == 0:
                    rejected += 1
                    continue
                pending.append((ln['asset'], 'sell', pct, min(amt, pos[ln['asset']])))
        equity.append(holdings())
        i = j

    rejected += len(pending)
    for a in ASSETS:
        if pos[a] and a in last:
            gross = value(pos[a], last[a])
            proceeds = (gross * FEE_NUM) // FEE_DEN
            bal += proceeds
            fees += gross - proceeds
            pos[a] = 0
    F = bal
    curve = equity + [F]
    peak = curve[0]
    wn, wd, w = 0, 1, 0
    for k, e in enumerate(curve):
        if e > peak:
            peak = e
        if (peak - e) * wd > wn * peak:
            wn, wd, w = peak - e, peak, k
    pk_w = max(curve[:w + 1])
    score = (F * curve[w]) // pk_w
    return dict(score=score, final=F, trades=trades, rejected=rejected, fees=fees,
                dd=(wn * 10 ** 6) // wd if wd else 0, per_asset=per_asset, curve=curve)


def log_decider(decisions):
    it = iter(decisions)

    def d(state, ln):
        try:
            x = next(it)
        except StopIteration:
            return None
        if x == 'h':
            return None
        return ('buy' if x[0] == 'b' else 'sell', int(x[1:]))
    return d


if __name__ == '__main__':
    lines = read_lines('/home/opc/projects/earnmoney/work/btc-ledger/practice.ndjson')
    log = json.load(open('/home/opc/projects/earnmoney/work/btc-ledger/saved/action-log.json'))
    r = run(lines, log_decider(log['decisions']))
    print('TARGET      score 620892344722  final 787967223127  trades 440  fees 232407921365  dd 212032')
    print(f'REPLAY      score {r["score"]}  final {r["final"]}  trades {r["trades"]}  fees {r["fees"]}  dd {r["dd"]}  rej {r["rejected"]}')
    for a in ASSETS:
        print(' ', a, r['per_asset'][a])
    print('MATCH:', r['score'] == 620892344722 and r['final'] == 787967223127 and r['trades'] == 440)
