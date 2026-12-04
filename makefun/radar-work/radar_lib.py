"""Shared scorer + feature extraction for the Undervisited Radar bounty.

The score is the bounty's own formula: a correct pick at rank i earns
1 / log2(i + 1), and the sum is divided by that same weight summed over
1..max(picks, breakouts) (capped at 10 picks).
"""
import json
import math
import os


def w(i):
    return 1.0 / math.log2(i + 1)


def score(ranked, breakouts):
    T = set(breakouts)
    L = list(ranked)[:10]
    if not T:
        return 1.0 if not L else 0.0
    denom = sum(w(i) for i in range(1, min(10, max(len(L), len(T))) + 1))
    num = sum(w(i) for i, g in enumerate(L, 1) if g in T)
    return num / denom


def load_case(kit, cid):
    inp = json.load(open(os.path.join(kit, "examples/input/%s.in" % cid)))
    ref = json.load(open(os.path.join(kit, "examples/reference/%s.out" % cid)))
    return inp, ref


def features(g):
    """Per-game numeric features. All scale-free where it matters."""
    dv = g["daily_visits"]
    n = len(dv)
    tot = g["visits"]
    fav = g["favorites"]
    sess = g["avg_session_min"]
    dsr = g["days_since_release"]
    f = {}
    f["log_visits"] = math.log1p(tot)
    f["fav_ratio"] = fav / tot if tot else 0.0
    f["log_sess"] = math.log1p(max(0.0, sess))
    f["log_days"] = math.log1p(dsr)
    # recency-weighted growth: last third vs first third of the daily window
    k = max(1, n // 3)
    head = sum(dv[:k]) / k
    tail = sum(dv[-k:]) / k
    f["growth_3"] = (tail + 1.0) / (head + 1.0)
    # day-over-day ratio of last day to window mean
    mean = sum(dv) / n if n else 1.0
    f["last_over_mean"] = (dv[-1] + 1.0) / (mean + 1.0)
    # largest single-day spike share (measures "carried by one spike")
    f["spike_share"] = (max(dv) / tot) if tot else 0.0
    # how many days are zero (new game)
    f["zero_days"] = sum(1 for x in dv if x == 0) / n
    # last-day absolute level, log
    f["log_last"] = math.log1p(dv[-1])
    # visits per day of life
    f["log_vpd"] = math.log1p(tot / max(1, dsr))
    # tail absolute level log
    f["log_tail"] = math.log1p(sum(dv[-k:]) / k)
    return f
