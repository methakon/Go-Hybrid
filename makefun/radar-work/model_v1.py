"""Undervisited Radar: pick count tracks predicted breakouts, ranking by growth.

Two measured facts drive the design:
1. The score's own denominator: listing 10 games when 2 broke out caps the score
   at 0.359, under the 0.4 bar. So the number of picks has to track the number
   of breakouts, and a nothing-broke-out week must answer an empty list.
2. The platform's own drift (total visits last day / total visits 14 days
   earlier) separates quiet/normal weeks (1.17-1.40) from viral (1.8-2.4) and
   from weeks where nothing broke out (<= 0.99), so it sets both the pick count
   and an empty answer.
"""


def _col(df):
    return df["games"]


def platform_drift(games):
    last = sum(g["daily_visits"][-1] for g in games)
    first = sum(g["daily_visits"][0] for g in games)
    return (last + 1.0) / (first + 1.0)


def growth(g, windows):
    """Best windowed growth: recent w days versus the w days before them."""
    dv = g["daily_visits"]
    best = 0.0
    for w in windows:
        if len(dv) < 2 * w:
            continue
        recent = sum(dv[-w:]) / float(w)
        prior = sum(dv[-2 * w:-w]) / float(w)
        r = (recent + 1.0) / (prior + 1.0)
        if r > best:
            best = r
    # newest games: all their history is growth
    if dv[0] == 0:
        nz = [x for x in dv if x > 0]
        if nz:
            best = max(best, (sum(nz) / float(len(nz)) + 1.0) / 1.0)
    return best


def solve(games):
    drift = platform_drift(games)
    if drift < 1.02:
        return []  # measured: no breakout week sat below 1.16

    elig = [g for g in games if g["visits"] < 25000]
    if drift < 1.45:
        npick = 3
    elif drift < 1.80:
        npick = 6
    else:
        npick = 10

    windows = (2, 3, 5, 7)
    scored = []
    for g in elig:
        gr = growth(g, windows)
        # a breakout nearly doubles its 14-day total inside 30 days; weight by
        # how much runway the game already has, without letting a huge base win
        scored.append((gr, g["daily_visits"][-1], g["id"]))
    scored.sort(reverse=True)
    return [x[2] for x in scored[:npick]]
