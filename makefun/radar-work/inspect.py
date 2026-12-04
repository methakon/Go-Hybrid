"""What separates a labelled breakout from the rest? Measured, not assumed."""
import sys
sys.path.insert(0, "/home/opc/projects/earnmoney/makefun/radar-work")
from radar_lib import load_case, features

KIT = "/home/opc/projects/earnmoney/makefun/radar-kit/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit"
CASES = ["p%02d" % i for i in range(1, 8)]

for cid in CASES:
    inp, ref = load_case(KIT, cid)
    br = set(ref["breakouts"])
    games = [g for g in inp["games"] if g["visits"] < 25000]
    ids = {g["id"] for g in games}
    missing = br - ids
    rows = []
    for g in games:
        f = features(g)
        rows.append((g["id"] in br, g, f))
    nb = sum(1 for r in rows if r[0])
    print("=== %s  eligible=%d breakouts=%d missing=%s" % (cid, len(games), nb, missing or "-"))
    # percentile of each breakout within eligible games, per feature
    names = ["log_visits", "fav_ratio", "log_sess", "log_days", "growth_3", "last_over_mean", "spike_share", "zero_days", "log_last", "log_vpd"]
    for nm in names:
        allv = sorted(r[2][nm] for r in rows)
        def pct(v):
            lo = sum(1 for x in allv if x < v)
            return 100.0 * lo / max(1, len(allv) - 1)
        bp = [pct(r[2][nm]) for r in rows if r[0]]
        if bp:
            print("  %-16s breakout pct: %s" % (nm, " ".join("%.0f" % x for x in sorted(bp))))
    # how far below 25000 are breakouts, and what final outcome they reached
    for isb, g, f in rows:
        if isb:
            print("   BR %s visits=%-6d last=%-5d out=%-8s dsr=%-4d sess=%.1f fav=%d growth3=%.2f" % (
                g["id"], g["visits"], g["daily_visits"][-1], ref["outcomes"].get(g["id"]),
                g["days_since_release"], g["avg_session_min"], g["favorites"], f["growth_3"]))
