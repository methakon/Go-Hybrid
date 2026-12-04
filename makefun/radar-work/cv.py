"""Leave-one-week-out evaluation of the fitted breakout model.

For each held-out week: fit on the other 11, predict the held-out week, then
score with the bounty's own formula. Weeks with no breakouts are handled by a
drift gate, since a fitted per-game model cannot express "nothing happens".
"""
import sys
import numpy as np

sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, score
import fitlib

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"


def drift(games):
    return (sum(g["daily_visits"][-1] for g in games) + 1.0) / (sum(g["daily_visits"][0] for g in games) + 1.0)


def build(weeks):
    Xs, ys = [], []
    for games, br in weeks:
        M, _ = fitlib.matrix(games)
        Xs.append(M)
        ys.append(np.array([1.0 if g["id"] in br else 0.0 for g in games]))
    return np.vstack(Xs), np.concatenate(ys)


def main():
    data = []
    for i in range(1, 13):
        cid = "p%02d" % i
        inp, ref = load_case(KIT, cid)
        games = [g for g in inp["games"] if g["visits"] < 25000]
        data.append((cid, inp["games"], games, set(ref["breakouts"])))

    total_pts = 0
    for hold in range(12):
        cid, allg, games, br = data[hold]
        train = [(d[2], d[3]) for j, d in enumerate(data) if j != hold and d[3]]
        X, y = build(train)
        w, b = fitlib.fit(X, y)
        M, _ = fitlib.matrix(games)
        probs = [fitlib.predict(w, b, M[i]) for i in range(len(games))]
        ids = [g["id"] for g in games]
        if drift(allg) < 1.02:
            ans = []
        else:
            ans = fitlib.best_list(probs, ids)
        s = score(ans, br)
        total_pts += 8 if s >= 0.4 else 0
        top = sorted(zip(probs, ids), reverse=True)[:5]
        hit = sum(1 for p, gid in top if gid in br)
        print("hold %s  drift=%.3f  br=%-2d picks=%-2d score=%.3f %s  top5hit=%d %s" % (
            cid, drift(allg), len(br), len(ans), s, "PASS" if s >= 0.4 else "    ", hit,
            " ".join("%s:%.2f" % (g, p) for p, g in top)))


if __name__ == "__main__":
    main()
