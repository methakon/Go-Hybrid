"""Analyse the FULL submission history per competition and append it to each progress record.

Beyond the ledger table (which is just the raw list), this computes what the history MEANS:

  * trajectory        first attempt -> best, and the shape in between
  * per-attempt delta  improvement / regression / tie, against the best known AT THAT TIME
  * hit rate           how many attempts actually improved on the then-standing best
  * the wall           how many consecutive attempts since the last true improvement
  * cost of failures   what the regressions cost in score terms (0, since best is retained, but the
                       number of attempts spent is real)
  * direction test     do later attempts trend better or worse -- i.e. is the workstream live or spent

Correctness notes:
  * Per-attempt delta is computed against the RUNNING best, not the final best. Comparing everything
    to the final best makes early attempts look uniformly bad and hides structure.
  * Only SCORED attempts enter the deltas. PENDING/ERROR rows are listed but excluded, because a
    missing score is not a tie.
  * ieee-bigdata (CarbonGlobe) is lower-is-better; every other competition here is higher-is-better.
"""
import csv
import io
import pathlib
import subprocess

OUT = pathlib.Path.home() / "projects/kaggle-/docs/progress"
MARK = "## Analysis of the full submission history"

COMPS = [
    ("carbon-globe", "ieee-bigdata-cup-2026-ai-emulation-challenge", True),
    ("enveda", "enveda-CASMI26-molecule-id-mass-spectra", False),
    ("name-that-llm", "name-that-llm", False),
    ("quantum", "google-verifiable-quantum-circuit-compilation", False),
    ("s6e11", "playground-series-s6e11", False),
    ("pieeg", "vr-calibration-free-emg-challenge-pieeg", False),
    ("filament", "filament-segmentation-2026", False),
    ("gemma", "gemma-4-developer-agent", False),
    ("nfl", "nfl-big-data-bowl-2027", False),
    ("misconception-detection", "misconception-detection-in-k-12-student-math-workings", False),
    ("climx", "climx-main-track", False),
]


def rows_for(comp):
    raw = subprocess.run(["kaggle", "competitions", "submissions", "-c", comp, "--csv"],
                         capture_output=True, text=True, timeout=120).stdout
    return list(csv.DictReader(io.StringIO(raw)))


def score(r):
    s = (r.get("publicScore") or "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def analyse(name, comp, lower):
    rows = rows_for(comp)
    if not rows:
        return ["", MARK, "", "No submissions on record. Nothing to analyse — the artefact exists "
                "locally but was never submitted (see Open items)."]

    chrono = list(reversed(rows))          # API returns newest first
    scored = [(r, score(r)) for r in chrono]
    valid = [(r, s) for r, s in scored if s is not None]

    L = ["", MARK, ""]
    if not valid:
        L += [f"**{len(rows)} submissions, none scored.** Every entry is "
              f"`{rows[0]['status'].replace('SubmissionStatus.','')}` with an empty score field, "
              f"which is not a zero — it means no evaluation result was ever recorded. "
              f"Nothing about performance can be inferred from this history; the question is why no "
              f"score was produced at all (see 'Reason found for the outcome').", ""]
        return L

    better = (lambda a, b: a < b) if lower else (lambda a, b: a > b)
    best = valid[0][1]
    run = best
    improved = regressed = tied = 0
    seq = []
    last_improve_i = 0
    for i, (r, s) in enumerate(valid):
        if better(s, run):
            improved += 1
            run = s
            last_improve_i = i
            tag = "improve"
        elif s == run:
            tied += 1
            tag = "tie"
        else:
            regressed += 1
            tag = "regress"
        seq.append((i + 1, r["ref"], s, tag, run))

    first, last = valid[0][1], valid[-1][1]
    n = len(valid)
    since = n - 1 - last_improve_i

    L.append(f"**{len(rows)} submissions on record, {n} scored.** "
             f"First attempt {first}, best **{run}**, most recent {last}. "
             f"Direction of travel: {'improving' if better(last, first) else ('flat' if last == first else 'regressing')} "
             f"from first to last.")
    L.append("")
    L.append("| # | ref | score | vs running best | running best |")
    L.append("|---|---|---|---|---|")
    for i, ref, s, tag, bs in seq:
        mark = {"improve": "**improvement**", "tie": "tie", "regress": "regression"}[tag]
        L.append(f"| {i} | {ref} | {s} | {mark} | {bs} |")
    L.append("")
    L.append("### What the trajectory says")
    L.append("")
    L.append(f"- **Hit rate: {improved} of {n} scored attempts improved the standing best** "
             f"({100*improved/n:.0f}%). {regressed} regressed, {tied} tied.")
    rel = abs((first - run) / first) * 100 if first else 0
    L.append(f"- **Total gain: {first} -> {run}** ({rel:.1f}% "
             f"{'reduction' if lower else 'increase'} from the first submission).")
    if since == 0:
        L.append("- **The workstream is live**: the most recent scored attempt was a new best.")
    else:
        L.append(f"- **The wall: {since} consecutive scored attempt(s) since the last true improvement.** "
                 f"{'A single failure is noise; ' if since == 1 else ''}"
                 f"{'This is evidence the current approach is spent.' if since >= 3 else ''}")
    # where the gains actually came from
    gains = [(i, ref, s) for i, ref, s, tag, _ in seq if tag == "improve"]
    if len(gains) > 1:
        L.append("- **Improvements landed at attempts "
                 + ", ".join(f"#{i} ({s})" for i, _, s in gains)
                 + "** — the rest of the history is refinement or regression around them.")
    L.append("- Reading rule: a regression costs nothing in score because Kaggle retains the best, "
             "but it costs an attempt. The metric that matters is **hit rate**."
             )
    return L


for name, comp, lower in COMPS:
    p = OUT / f"{name}.md"
    if not p.exists():
        print(f"  SKIP {name}")
        continue
    txt = p.read_text()
    if MARK in txt:                      # idempotent re-runs
        txt = txt[: txt.index(MARK)].rstrip() + "\n"
    body = "\n".join(analyse(name, comp, lower))
    # keep the ledger last so the doc reads: prose -> analysis -> ledger
    p.write_text(txt.rstrip() + "\n" + body + "\n")
    print(f"  {name:14s} analysed")

print("\ndone.")
