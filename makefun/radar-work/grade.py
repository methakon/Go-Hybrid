"""Measure a solver module against the 12 public practice snapshots."""
import importlib
import sys

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, score

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"
BARS = {1: 0.4, 2: 0.4, 3: 0.4, 4: 0.4, 5: 0.4, 6: 0.4, 7: 0.4, 8: 0.4, 9: 0.4, 10: 0.4, 11: 0.4, 12: 0.4}


def run(modname="model_v1", show=False):
    mod = importlib.import_module(modname)
    pts = 0
    passes = 0
    lines = []
    for i in range(1, 13):
        cid = "p%02d" % i
        inp, ref = load_case(KIT, cid)
        ans = mod.solve(inp["games"])
        s = score(ans, ref["breakouts"])
        ok = s >= 0.4
        passes += 1 if ok else 0
        pts += 8 if ok else 0
        lines.append("%s=%.2f%s(%d picks/%d br)" % (cid, s, "*" if ok else "", len(ans), len(ref["breakouts"])))
    print("%-15s passes %2d/12  pts=%3d" % (modname, passes, pts))
    if show:
        for ln in lines:
            print("   ", ln)
    return passes, pts


if __name__ == "__main__":
    names = sys.argv[1:] or ["model_v1"]
    for n in names:
        run(n, show=True)
