"""Is the week kind (quiet / normal / viral / nothing) readable from the snapshot?

The score formula makes this decisive: with 2 breakouts, listing 10 games caps
the score at 0.359, below the 0.4 bar, so the number of picks has to track the
number of breakouts. Nothing-broke-out weeks must answer an EMPTY list.
"""
import sys
sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, features

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"


def week_stats(inp):
    games = inp["games"]
    el = [g for g in games if g["visits"] < 25000]
    tot_last = sum(g["daily_visits"][-1] for g in games)
    tot_first = sum(g["daily_visits"][0] for g in games)
    # per-game median growth across all games (platform drift)
    gr = []
    for g in games:
        dv = g["daily_visits"]
        k = max(1, len(dv) // 3)
        h = sum(dv[:k]) / k
        t = sum(dv[-k:]) / k
        gr.append((t + 1.0) / (h + 1.0))
    gr.sort()
    med = gr[len(gr) // 2]
    # how many games are growing (ratio > 1.2)
    growing = sum(1 for x in gr if x > 1.2) / len(gr)
    # eligible-game drift
    gr_e = []
    for g in el:
        dv = g["daily_visits"]
        k = max(1, len(dv) // 3)
        h = sum(dv[:k]) / k
        t = sum(dv[-k:]) / k
        gr_e.append((t + 1.0) / (h + 1.0))
    gr_e.sort()
    med_e = gr_e[len(gr_e) // 2]
    return dict(n=len(games), tot_ratio=(tot_last + 1) / (tot_first + 1),
                med_growth=med, med_growth_elig=med_e, growing=growing,
                n_elig=len(el))


for i in range(1, 13):
    cid = "p%02d" % i
    inp, ref = load_case(KIT, cid)
    s = week_stats(inp)
    nb = len(ref["breakouts"])
    print("%s nbr=%-2d %s" % (cid, nb, " ".join("%s=%.3f" % (k, v) for k, v in s.items())))
