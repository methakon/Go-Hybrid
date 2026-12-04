import json, os, sys
import urllib.request as U

FN = "abcdefgh"

# ---- 32 dark-square geometry -------------------------------------------------
ST = [[-1] * 4 for _ in range(32)]
JP = [[-1] * 4 for _ in range(32)]
MD = [[-1] * 4 for _ in range(32)]
NAME = [""] * 32
for _q in range(32):
    _r, _h = _q >> 2, _q & 3
    _f = _h * 2 + (_r & 1)
    NAME[_q] = FN[_f] + str(_r + 1)
    for _d, (_dr, _df) in enumerate(((1, -1), (1, 1), (-1, -1), (-1, 1))):
        _r1, _f1 = _r + _dr, _f + _df
        if 0 <= _r1 < 8 and 0 <= _f1 < 8:
            ST[_q][_d] = _r1 * 4 + (_f1 >> 1)
            _r2, _f2 = _r1 + _dr, _f1 + _df
            if 0 <= _r2 < 8 and 0 <= _f2 < 8:
                JP[_q][_d] = _r2 * 4 + (_f2 >> 1)
                MD[_q][_d] = _r1 * 4 + (_f1 >> 1)

MIR = [((7 - (q >> 2)) * 4 + (q & 3)) for q in range(32)]
# forward/backward direction sets, indexed by piece code + 2
# -2 white king, -1 white man, 0 empty, 1 black man, 2 black king
DS = {0: (0, 1, 2, 3), 1: (2, 3), 2: (0, 1, 2, 3), 3: (0, 1), 4: (0, 1, 2, 3)}


def _pv(q):
    r, f = q >> 2, (q & 3) * 2 + ((q >> 2) & 1)
    v = r * 4
    if r == 7:
        v += 12
    if f == 0 or f == 7:
        v -= 8
    elif f == 3 or f == 4:
        v += 5
    return v


PST = [_pv(q) for q in range(32)]
KST = [int(10 - abs(((q & 3) * 2 + ((q >> 2) & 1)) - 3.5) * 2 - abs((q >> 2) - 3.5) * 2) for q in range(32)]
MAN = 100
KING = 172

# Zobrist over piece codes -2..2 shifted to 0..4
_zs = 0x2545F491
Z = [[0] * 32 for _ in range(5)]
for _p in range(5):
    for _q in range(32):
        _zs = (_zs * 1103515245 + 12345) & 0xFFFFFFFF
        Z[_p][_q] = _zs | 1
ZSIDE = 0x9E3779B1


def _walk(b, q, p, path, caps, out):
    old = b[q]
    b[q] = 0
    ds = DS[p + 2]
    any_jump = 0
    for d in ds:
        j = JP[q][d]
        if j < 0 or b[j]:
            continue
        m = MD[q][d]
        t = b[m]
        if not t or (t > 0) == (p > 0):
            continue
        any_jump = 1
        b[m] = 0
        path.append(j)
        caps.append(m)
        if (p == 1 and j > 27) or (p == -1 and j < 4):
            out.append((path[:], caps[:], 1))
        elif not _walk(b, j, p, path, caps, out):
            out.append((path[:], caps[:], 0))
        caps.pop()
        path.pop()
        b[m] = t
    b[q] = old
    return any_jump


def gen(b, s):
    """Legal moves: every capture sequence if one exists, else every step."""
    bl = s > 0
    out = []
    for q in range(32):
        p = b[q]
        if p and (p > 0) == bl:
            _walk(b, q, p, [q], [], out)
    if out:
        return out
    for q in range(32):
        p = b[q]
        if not p or (p > 0) != bl:
            continue
        for d in DS[p + 2]:
            j = ST[q][d]
            if j >= 0 and not b[j]:
                out.append(([q, j], (), 1 if ((p == 1 and j > 27) or (p == -1 and j < 4)) else 0))
    return out


CAP = []
H = [0]


def play(b, mv):
    path, caps, cr = mv
    path0 = path[0]
    p = b[path0]
    h = H[0]
    h ^= Z[p + 2][path0]
    b[path0] = 0
    for c in caps:
        t = b[c]
        CAP.append(t)
        h ^= Z[t + 2][c]
        b[c] = 0
    last = path[-1]
    pl = ((2 if p > 0 else -2) if cr else p)
    b[last] = pl
    h ^= Z[pl + 2][last]
    H[0] = h ^ ZSIDE


def unplay(b, mv):
    path, caps, cr = mv
    last = path[-1]
    p = b[last]
    if cr:
        p = 1 if p > 0 else -1
    b[last] = 0
    for i in range(len(caps) - 1, -1, -1):
        b[caps[i]] = CAP.pop()
    b[path[0]] = p
    H[0] ^= ZSIDE


def ev(b):
    """Black's point of view, in centi-men."""
    m = 0
    bm = wm = bk = wk = 0
    for q in range(32):
        p = b[q]
        if not p:
            continue
        if p == 1:
            bm += 1
            m += MAN + PST[q]
        elif p == -1:
            wm += 1
            m -= MAN + PST[MIR[q]]
        elif p == 2:
            bk += 1
            m += KING + KST[q]
        else:
            wk += 1
            m -= KING + KST[MIR[q]]
    if not wm and not wk:
        return m + 800
    if not bm and not bk:
        return m - 800
    m += (b[0] == 1) * 8 + (b[1] == 1) * 4
    m -= (b[28] == -1) * 8 + (b[29] == -1) * 4
    if bk == 1 and wk == 1 and bm == 0 and wm == 0:
        return 0
    return m


NODES = [0]
BUDGET = [0]
ABORT = [0]
TT = {}
HIST = [[0] * 32 for _ in range(2)]


def ordm(ms, s, ply):
    if len(ms) < 2:
        return ms
    hi = HIST[0 if s > 0 else 1]
    out = []
    for m in ms:
        out.append(((len(m[1]) << 9) + (m[2] << 6) + hi[m[0][-1]], m))
    out.sort(key=lambda t: -t[0])
    return [t[1] for t in out]


def qs(b, s, alpha, beta, depth):
    NODES[0] += 1
    if NODES[0] > BUDGET[0]:
        ABORT[0] = 1
        return 0
    stand = ev(b) if s > 0 else -ev(b)
    if stand >= beta or depth > 8:
        return stand
    if stand > alpha:
        alpha = stand
    caps = []
    bl = s > 0
    for q in range(32):
        p = b[q]
        if p and (p > 0) == bl:
            _walk(b, q, p, [q], [], caps)
    for mv in ordm(caps, s, 0):
        play(b, mv)
        sc = -qs(b, -s, -beta, -alpha, depth + 1)
        unplay(b, mv)
        if ABORT[0]:
            return stand
        if sc > alpha:
            alpha = sc
            if alpha >= beta:
                break
    return alpha


def ab(b, s, d, alpha, beta, ply, quiet):
    NODES[0] += 1
    if NODES[0] > BUDGET[0]:
        ABORT[0] = 1
        return 0
    if quiet >= 40:
        return 0
    k = H[0]
    hit = TT.get(k)
    if hit is not None and hit[0] >= d:
        flag, val = hit[1], hit[2]
        if flag == 0:
            return val
        if flag == 1:
            if val <= alpha:
                return val
        elif val >= beta:
            return val
    ms = gen(b, s)
    if not ms:
        return (-30000 + ply) if s > 0 else (30000 - ply)
    if d <= 0:
        return qs(b, s, alpha, beta, 0)
    a0 = alpha
    best = -40000
    for mv in ordm(ms, s, ply):
        play(b, mv)
        sc = -ab(b, -s, d - 1, -beta, -alpha, ply + 1, 0 if mv[1] else quiet + 1)
        unplay(b, mv)
        if ABORT[0]:
            return best if best > -40000 else 0
        if sc > best:
            best = sc
            if sc > alpha:
                alpha = sc
                if alpha >= beta:
                    HIST[0 if s > 0 else 1][mv[0][-1]] += d * d
                    break
    if not ABORT[0] and len(TT) < 800000:
        TT[k] = (d, 0 if a0 < best < beta else (1 if best <= a0 else 2), best)
    return best


def search(b, s, dmax, root, quiet):
    best = root[0]
    order = ordm(root, s, 0)
    for d in range(2, dmax + 1):
        ABORT[0] = 0
        alpha, cur = -40000, None
        for mv in order:
            play(b, mv)
            sc = -ab(b, -s, d - 1, -40000, -alpha, 1, 0 if mv[1] else quiet + 1)
            unplay(b, mv)
            if ABORT[0]:
                break
            if cur is None or sc > alpha:
                alpha, cur = sc, mv
        if ABORT[0]:
            break
        if cur is not None:
            best = cur
            order = [best] + [m for m in order if m is not best]
        if alpha > 25000 or alpha < -25000:
            break
    return best


ENV = os.environ.get("MAKEFUN_ENV_URL", "")
BENCH = os.environ.get("CHK_BENCH")

if BENCH:
    import time
    b = [1] * 12 + [0] * 8 + [-1] * 12
    BUDGET[0] = 400000
    NODES[0] = 0
    t0 = time.time()
    mv = search(b, 1, 24, gen(b, 1), 0)
    el = time.time() - t0
    print("%d nodes %.2fs = %.0f nps, move %s" % (NODES[0], el, NODES[0] / el, "".join(NAME[q] for q in mv[0])))
    sys.exit(0)


def post(path, body):
    req = U.Request(ENV + path, json.dumps(body).encode(), {"content-type": "application/json"})
    with U.urlopen(req) as r:
        return json.loads(r.read().decode())


PERMOVE = 120000
TOTAL = 7000000
spent = 0

g = post("/game", {})
while g.get("status") != "done":
    if g.get("status") != "your_move":
        g = post("/game", {})
        continue
    parts = g["position"].split()
    legal = g.get("legal_moves") or []
    if len(legal) == 1:
        g = post("/move", {"game": g["game"], "move": legal[0]})
        continue
    b = [0] * 32
    hh = 0
    for i, c in enumerate(parts[0][:32]):
        v = {"b": 1, "B": 2, "w": -1, "W": -2}.get(c, 0)
        b[i] = v
        if v:
            hh ^= Z[v + 2][i]
    s = 1 if parts[1] == "b" else -1
    if s < 0:
        hh ^= ZSIDE
    H[0] = hh
    TT.clear()
    qy = int(parts[2])
    BUDGET[0] = max(4000, min(PERMOVE, TOTAL - spent))
    NODES[0] = 0
    ABORT[0] = 0
    mv = search(b, s, 24, gen(b, s), qy)
    spent += NODES[0]
    txt = "".join(NAME[q] for q in mv[0])
    if txt not in legal:
        txt = legal[0]
    g = post("/move", {"game": g["game"], "move": txt})
