import importlib.util, sys, time

spec = importlib.util.spec_from_file_location("eng", "/home/opc/projects/earnmoney/makefun/checkers-v2/engine.py")
E = importlib.util.module_from_spec(spec)
E.__dict__["__name__"] = "eng"
# stop the module before its main loop: BENCH is not set, so we must avoid running main.
src = open("/home/opc/projects/earnmoney/makefun/checkers-v2/engine.py").read()
src = src.split("g = post(\"/game\", {})")[0]
exec(compile(src, "eng", "exec"), E.__dict__)

START = [1] * 12 + [0] * 8 + [-1] * 12


def simple_ab(b, s, d, alpha, beta):
    ms = E.gen(b, s)
    if not ms:
        return (-30000 + d) if s > 0 else (30000 - d)
    if d <= 0:
        v = E.ev(b, 0)
        return v if s > 0 else -v
    best = -40000
    for mv in ms:
        seen = []
        E.play(b, mv, seen)
        sc = -simple_ab(b, -s, d - 1, -beta, -alpha)
        E.unplay(b, mv, seen)
        if sc > best:
            best = sc
            if sc > alpha:
                alpha = sc
                if alpha >= beta:
                    break
    return best


def simple_choose(b, s, d):
    best, bm = -10**9, None
    for mv in E.gen(b, s):
        seen = []
        E.play(b, mv, seen)
        sc = -simple_ab(b, -s, d - 1, -10**9, 10**9)
        E.unplay(b, mv, seen)
        if sc > best:
            best, bm = sc, mv
    return bm


def play_game(depth_white_opp, budget, verbose=False):
    b = START[:]
    s = 1
    plies = 0
    while plies < 200:
        ms = E.gen(b, s)
        if not ms:
            return ("black" if s < 0 else "white"), plies
        if s == 1:
            E.BUDGET[0] = budget
            E.NODES[0] = 0
            E.ABORT[0] = 0
            mv = E.search(b, s, 20, ms)
        else:
            mv = simple_choose(b, s, depth_white_opp)
        if verbose:
            print(("b" if s > 0 else "w"), "".join(E.NAME[q] for q in mv[0]), "caps", len(mv[1]))
        seen = []
        E.play(b, mv, seen)
        s = -s
        plies += 1
        if not mv[1]:
            pass
    return "draw", plies


for d in (1, 2, 4):
    t0 = time.time()
    res = play_game(d, 40000)
    print(f"me(black) vs depth-{d}: {res[0]} in {res[1]} plies, {time.time()-t0:.1f}s")
