"""Append the COMPLETE submission ledger (from the Kaggle API) to every progress record.

The records were written from the session's work plus notes, so they covered only the recent and
notable submissions. This pulls the authoritative history for each competition -- every ref, date,
score and status -- and appends it, so the doc can be reconciled against the API line by line rather
than taken on trust.

Score columns: for ieee-bigdata (CarbonGlobe) lower is better; everywhere else higher is better.
"""
import csv
import io
import json
import pathlib
import subprocess

OUT = pathlib.Path(__file__).resolve().parent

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
    ("smart-buildings", "neurips-2026-smart-buildings", True),
    ("generalist-gaming-agent", "generalist-gaming-agent", False),
    ("squares-in-squares", "squares-in-squares", True),
    ("santa", "santa-2026", True),
]

MARK = "## Complete submission ledger (from the API)"


def ledger(comp):
    raw = subprocess.run(["kaggle", "competitions", "submissions", "-c", comp, "--csv"],
                         capture_output=True, text=True, timeout=120).stdout
    lines = [line for line in raw.splitlines() if not line.startswith("Next Page Token")]
    return list(csv.DictReader(io.StringIO("\n".join(lines))))


for name, comp, lower in COMPS:
    p = OUT / f"{name}.md"
    if not p.exists():
        print(f"  SKIP {name}: no doc")
        continue
    rows = ledger(comp)
    txt = p.read_text()
    # strip any previously appended ledger so re-runs stay idempotent
    if MARK in txt:
        txt = txt[: txt.index(MARK)].rstrip() + "\n"
    scored = [float(r["publicScore"]) for r in rows if (r.get("publicScore") or "").strip()]
    pend = [r for r in rows if r["status"].endswith("PENDING")]
    err = [r for r in rows if r["status"].endswith(("ERROR", "FAILED"))]
    best = (min(scored) if lower else max(scored)) if scored else None

    L = ["", MARK, ""]
    L.append(f"Total entries: **{len(rows)}**  ·  with a score: **{len(scored)}**  ·  "
             f"pending: **{len(pend)}**  ·  errored: **{len(err)}**")
    L.append("")
    L.append(f"Best on record: **{best}** "
             f"({'lower' if lower else 'higher'} is better).")
    L.append("")
    L.append("| ref | date | score | status | description |")
    L.append("|---|---|---|---|---|")
    for r in rows:
        sc = (r.get("publicScore") or "").strip() or "—"
        st = r["status"].replace("SubmissionStatus.", "")
        desc = (r.get("description") or "").replace("|", "/").replace("\n", " ")[:78]
        date = (r.get("date") or "")[:16]
        star = ""
        if sc != "—" and best is not None:
            try:
                if float(sc) == best:
                    star = " ⭐"
            except ValueError:
                pass
        L.append(f"| {r['ref']}{star} | {date} | {sc} | {st} | {desc} |")
    L.append("")
    L.append("_Pulled from `kaggle competitions submissions`. ⭐ marks the standing best. "
             "This table is the authority; the prose above is commentary on it._")

    p.write_text(txt.rstrip() + "\n" + "\n".join(L) + "\n")
    print(f"  {name:14s} entries={len(rows):>3} scored={len(scored):>3} pending={len(pend)} errored={len(err)} best={best}")

print("\nledgers appended.")
