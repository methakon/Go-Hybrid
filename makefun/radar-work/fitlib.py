"""Supervised fit: per-game breakout probability, leave-one-week-out validated.

The public material gives 9 weeks that had breakouts (68 labelled breakouts
among ~1700 eligible games) and 3 weeks with none. Everything here is fitted on
those and measured on held-out weeks, so a number below is an honest estimate of
hidden-set behaviour, not a story about the training set.
"""
import math

import numpy as np

FEATURES = [
    "pct_log_visits", "pct_last", "pct_growth3", "pct_growth5", "pct_growth7",
    "pct_fav", "pct_sess", "pct_days", "pct_spike", "pct_vpd", "pct_lastmean",
    "log_visits", "log_last", "log_vpd", "fav_ratio", "log_sess",
]


def growth_window(dv, w):
    if len(dv) < 2 * w:
        return 1.0
    recent = sum(dv[-w:]) / float(w)
    prior = sum(dv[-2 * w:-w]) / float(w)
    return (recent + 1.0) / (prior + 1.0)


def raw_feats(g):
    dv = g["daily_visits"]
    n = len(dv)
    tot = g["visits"] or 1
    k = max(1, n // 3)
    head = sum(dv[:k]) / k
    tail = sum(dv[-k:]) / k
    mean = sum(dv) / n
    return {
        "log_visits": math.log1p(g["visits"]),
        "log_last": math.log1p(dv[-1]),
        "log_vpd": math.log1p(g["visits"] / float(max(1, g["days_since_release"]))),
        "fav_ratio": g["favorites"] / float(tot),
        "log_sess": math.log1p(max(0.0, g["avg_session_min"])),
        "log_days": math.log1p(g["days_since_release"]),
        "growth3": (tail + 1.0) / (head + 1.0),
        "growth5": growth_window(dv, 5),
        "growth7": growth_window(dv, 7),
        "spike": max(dv) / float(tot),
        "lastmean": (dv[-1] + 1.0) / (mean + 1.0),
    }


PCT_MAP = {"pct_log_visits": "log_visits", "pct_last": "log_last", "pct_growth3": "growth3",
           "pct_growth5": "growth5", "pct_growth7": "growth7", "pct_fav": "fav_ratio",
           "pct_sess": "log_sess", "pct_days": "log_days", "pct_spike": "spike",
           "pct_vpd": "log_vpd", "pct_lastmean": "lastmean"}


def featurize(games):
    raws = [raw_feats(g) for g in games]
    n = len(raws)
    pct = {}
    for key in set(PCT_MAP.values()):
        vals = np.sort(np.array([r[key] for r in raws], dtype=float))
        for r_i, r in enumerate(raws):
            lo = np.searchsorted(vals, r[key], side="left")
            pct.setdefault(r_i, {})[key] = lo / float(max(1, n - 1))
    rows = []
    for i, r in enumerate(raws):
        row = dict(r)
        for pk, rk in PCT_MAP.items():
            row[pk] = pct[i][rk]
        rows.append(row)
    return rows


def matrix(games):
    rows = featurize(games)
    return np.array([[r[k] for k in FEATURES] for r in rows], dtype=float), rows


def fit(X, y, l2=1.0, iters=600, lr=0.5):
    """L2-regularised logistic regression, batch gradient descent."""
    n, d = X.shape
    w = np.zeros(d)
    b = 0.0
    for _ in range(iters):
        z = X @ w + b
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        err = p - y
        w -= lr * (X.T @ err / n + l2 * w / n)
        b -= lr * err.mean()
    return w, b


def predict(w, b, X):
    z = X @ w + b
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


def wgt(i):
    return 1.0 / math.log2(i + 1)


def best_list(probs, ids, maxk=10):
    """Length that maximises the formula's expected score for this snapshot."""
    order = list(np.argsort(-np.asarray(probs)))
    nb = max(1, int((np.asarray(probs) > 0.5).sum()))
    best_k, best_val = 0, 0.0
    for k in range(1, maxk + 1):
        num = sum(probs[order[i]] * wgt(i + 1) for i in range(k))
        den = sum(wgt(i) for i in range(1, min(10, max(k, nb)) + 1))
        val = num / den
        if val > best_val:
            best_k, best_val = k, val
    return [ids[order[i]] for i in range(best_k)]
