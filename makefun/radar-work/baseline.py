"""Baseline heuristics measured against the 12 public practice snapshots.

Answers the real question before any model: does any cheap ranking signal
pass the 0.4 bar often enough to be worth fitting?
"""
import json
import sys

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, score, features

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"
CASES = ["p%02d" % i for i in range(1, 13)]


def eligible(games):
    return [g for g in games if g["visits"] < 25000]


def rank_by(games, key, top=10):
    return [g["id"] for g in sorted(games, key=key, reverse=True)[:top]]


def run(label, fn, picks=10):
    tot = 0
    detail = []
    for cid in CASES:
        inp, ref = load_case(KIT, cid)
        games = eligible(inp["games"])
        ans = fn(games, picks)
        s = score(ans, ref["breakouts"])
        ok = s >= 0.4
        detail.append((cid, round(s, 3), ok, len(ref["breakouts"])))
        tot += 1 if ok else 0
    print("%-34s passes %2d/12  totpts=%3d  %s" % (
        label, tot, tot * 8,
        " ".join("%s=%.2f%s" % (c, s, "*" if ok else "") for c, s, ok, _ in detail)))
    return tot


def main():
    def f_of(name):
        def key(g):
            return features(g)[name]
        return lambda games, picks: rank_by(games, key, picks)

    def lastday(games, picks):
        return rank_by(games, lambda g: g["daily_visits"][-1], picks)

    def growth(games, picks):
        return rank_by(games, lambda g: features(g)["growth_3"], picks)

    def ratio(games, picks):
        return rank_by(games, lambda g: features(g)["fav_ratio"], picks)

    run("empty list", lambda games, picks: [])
    run("top eligible by total visits", lambda games, picks: rank_by(games, lambda g: g["visits"], picks))
    run("top by last day visits", lambda games, picks: rank_by(games, lambda g: g["daily_visits"][-1], picks))
    run("top by growth_3", growth)
    run("top by fav_ratio", ratio)
    for name in ("log_visits", "growth_3", "last_over_mean", "log_last", "log_tail", "fav_ratio", "log_sess"):
        run("single: " + name, f_of(name), picks=5)
        run("single10: " + name, f_of(name), picks=10)


if __name__ == "__main__":
    main()
