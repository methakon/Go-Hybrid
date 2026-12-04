"""Ranking quality vs list length, measured with the true breakout count.

The scoring denominator is what made length-10 lose every week with 2-3
breakouts. This isolates ranking (AUC-backed) from the length choice.
"""
import sys
import numpy as np

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, score

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"


def rank(games, key, top):
    return [g["id"] for g in sorted(games, key=key, reverse=True)[:top]]


def main():
    for key_name, key in [
        ("last_day", lambda g: g["daily_visits"][-1]),
        ("last_day_per_day", lambda g: g["daily_visits"][-1] / max(1, g["days_since_release"]) ** 0.5),
        ("growth5", lambda g: (sum(g["daily_visits"][-5:]) + 1.0) / (sum(g["daily_visits"][-10:-5]) + 1.0)),
        ("tail_day", lambda g: sum(g["daily_visits"][-3:])),
        ("visit_per_day", lambda g: g["visits"] / max(1, g["days_since_release"])),
    ]:
        oracle, fixed = 0, 0
        for i in range(1, 13):
            cid = "p%02d" % i
            inp, ref = load_case(KIT, cid)
            games = [g for g in inp["games"] if g["visits"] < 25000]
            br = ref["breakouts"]
            k = max(1, len(br))
            oracle += 8 if score(rank(games, key, k), br) >= 0.4 else 0
            fixed += 8 if score(rank(games, key, 10), br) >= 0.4 else 0
        print("%-20s oracle-k passes: %2d/12  pts=%3d   |  fixed-10 passes: %2d  pts=%3d"
              % (key_name, oracle // 8, oracle, fixed // 8, fixed))


if __name__ == "__main__":
    main()
