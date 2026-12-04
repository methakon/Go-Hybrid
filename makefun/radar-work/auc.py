"""Which measurable signal actually ranks breakouts above the field?

Reports pooled AUC over the 9 weeks that had breakouts, so I know whether the
task has real signal before spending more build time on it.
"""
import sys
import numpy as np

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case
import fitlib

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"


def auc(scores, labels):
    order = np.argsort(scores)
    ranks = np.empty(len(scores))
    ranks[order] = np.arange(1, len(scores) + 1)
    npos = labels.sum()
    nneg = len(labels) - npos
    if npos == 0 or nneg == 0:
        return 0.5
    return (ranks[labels == 1].sum() - npos * (npos + 1) / 2.0) / (npos * nneg)


def main():
    pooled = {}
    per_week = {}
    for i in range(1, 13):
        cid = "p%02d" % i
        inp, ref = load_case(KIT, cid)
        games = [g for g in inp["games"] if g["visits"] < 25000]
        if not ref["breakouts"]:
            continue
        rows = fitlib.featurize(games)
        y = np.array([1.0 if g["id"] in ref["breakouts"] else 0.0 for g in games])
        for k in rows[0]:
            s = np.array([r[k] for r in rows])
            a = auc(s, y)
            pooled.setdefault(k, []).append(a)
            per_week.setdefault(k, {})[cid] = a
    print("feature                      meanAUC  weeks")
    for k, v in sorted(pooled.items(), key=lambda kv: -np.mean(kv[1])):
        print("%-28s %.3f    %s" % (k, np.mean(v), " ".join("%.2f" % x for x in v)))


if __name__ == "__main__":
    main()
