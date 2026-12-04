"""Which (score, list length) actually passes? Measured over all 12 weeks."""
import sys
import numpy as np

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, score

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"


def tail(g, w):
    return sum(g["daily_visits"][-w:])


def gr(g, w):
    return (sum(g["daily_visits"][-w:]) + 1.0) / (sum(g["daily_visits"][-2 * w:-w]) + 1.0)


KEYS = {
    "last": lambda g: g["daily_visits"][-1],
    "last_x_growth5": lambda g: g["daily_visits"][-1] * gr(g, 5),
    "last_x_growth3": lambda g: g["daily_visits"][-1] * gr(g, 3),
    "tail3_x_growth5": lambda g: tail(g, 3) * gr(g, 5),
    "last_x_fav": lambda g: g["daily_visits"][-1] * (1 + g["favorites"] / max(1.0, g["visits"])),
    "last_over_dsr": lambda g: g["daily_visits"][-1] / (g["days_since_release"] ** 0.3),
    "last_x_sess": lambda g: g["daily_visits"][-1] * (1 + g["avg_session_min"] / 10.0),
}


def main():
    for name, key in KEYS.items():
        best = None
        for k in (1, 2, 3, 4, 5, 6, 8, 10):
            passes = 0
            for i in range(1, 13):
                cid = "p%02d" % i
                inp, ref = load_case(KIT, cid)
                games = [g for g in inp["games"] if g["visits"] < 25000]
                ans = [g["id"] for g in sorted(games, key=key, reverse=True)[:k]]
                if score(ans, ref["breakouts"]) >= 0.4:
                    passes += 1
            if best is None or passes > best[1]:
                best = (k, passes)
            print("  %-18s k=%-2d passes=%d" % (name, k, passes))
        print("%-22s BEST k=%d passes=%d pts=%d" % (name, best[0], best[1], best[1] * 8))


if __name__ == "__main__":
    main()
