# FILAMENT READINESS — 2026-11-14

**Competition:** filament-segmentation-2026 (MAGFiLO 1.0), Community, $3,000, **1,515 teams, my rank 362**
**Deadline: 2026-11-15 06:00:00** — approximately 27 hours from the time of this check.
**Mode:** inspection only. No Google authentication attempted. Nothing published.

## Two different things are being conflated, and should not be

| artifact | destination | status |
|---|---|---|
| Kaggle leaderboard submission | Kaggle (`kaggle competitions submit`) | **ALREADY SUBMITTED** — scored **0.39** (ref 58137559) |
| Submission file + Technical Report | **Google Form** | **NOT SUBMITTED** — this is the outstanding deliverable |

The leaderboard entry is done and cannot be improved before the deadline. What remains is the form.

## 1. Submission file — VERIFIED COMPLETE AND VALID

```
file      results/submission_v1_champion.csv     319,064 B
sha256    080006aaa94033a667a27e5f32fa388b41fc01b23713276674069ebacb61a179
header    filament_id,segmentation_rle
rows      1177   unique ids 1177   duplicates 0   empty values 0
```

**Encoding confirmed by decoding, not by assumption.** An initial check flagged all 1,177 values as
malformed because it assumed plain integer pairs. They are not — the values are **ascii85-encoded**
(the `O`/`N`/`M`/`n`/`Q` character alphabet). Re-tested properly:

```
ascii85 decode succeeded for 1177 / 1177 values, 0 failures
decoded size  37 B .. 1239 B  (mean 200 B)
total         23,690 RLE runs across all filaments
```

**Spreadsheet variants (the format the form's Submission File field actually accepts):**

```
submission_v1_champion.xlsx                  156,888 B   1178 <row> = header + 1177   header strings
                                                          confirmed: filament_id, segmentation_rle
submission_v1_champion_as_spreadsheet.csv    320,245 B   1177 rows
CSV vs xlsx row match: TRUE
```

All three forms agree. No further work needed on the submission file.

## 2. Technical Report PDF — FOUR CANDIDATES, TWO DEFECTIVE

This is the only genuine risk in the deliverable.

| file | pages | text | assessment |
|---|---|---|---|
| `report.pdf` | 16 | 10,741 chars | **clean** |
| `report_clean.pdf` | 4 | 10,741 chars | **clean** — identical text, tighter layout |
| `report_for_form.pdf` | — | 11,555 chars | **DEFECTIVE** — contains "1. Introduction" immediately followed by "1. Summary", i.e. duplicated content with broken section numbering |
| `REPORT_TEMPLATE_ALIGNED.pdf` | — | 13,620 chars | **DEFECTIVE** — raw Markdown rendered literally (`# Solar Filament...`, `**Track:**` visible as text) |

`report.pdf` and `report_clean.pdf` carry **identical extracted text** (10,741 chars) and differ only
in pagination, so either represents the same report. **Recommendation: use `report_clean.pdf`** (or
`report.pdf`) and discard the other two. Submitting either defective file would send visibly broken
formatting.

**Not verified:** whether the report satisfies the provided Overleaf template's expected section
structure. Both clean candidates share the same body text, so this is a single decision, not two —
but I have not cross-checked its section list against the template.

## 3. DIRECTLY ESTABLISHED READINESS

```
submission file   READY   verified complete, correctly encoded, consistent across 3 formats
technical report  READY   pending a one-line choice between two clean candidates
form submission   NOT SUBMITTED   blocked on authorization (see below)
```

## 4. Exact remaining steps

1. **Confirm `report_clean.pdf` as the Technical Report** (or override with `report.pdf`). Discard
   `report_for_form.pdf` and `REPORT_TEMPLATE_ALIGNED.pdf` — both are defective.
2. **Open the competition's Google Form** (requires Google sign-in — **I will not authenticate**;
   this step is yours, or authorize me explicitly).
3. **Field "Submission File":** upload `results/submission_v1_champion.xlsx` (spreadsheet formats
   only — the field does not accept PDF).
4. **Field "Technical Report":** upload `report_clean.pdf` (PDF only).
5. **Submit before 2026-11-15 06:00 IST.** Each field allows 10 replacements.
6. Optionally confirm the report's sections against the Overleaf project before uploading.

Nothing else is outstanding. The work is inspection-complete; the only blockers are the report choice
and the sign-in I am not authorized to perform.

## 5. Honest note on the score

0.39 is the **reproduced public baseline** — the published weights' README states OOF PQ 0.4502 / LB
0.39 — not an original gain. v3/v4/v5 (0.38/0.36/0.38) all scored at or below it. The 0.70 frontier
needs `final_detector.pt` / `final_refiner.pt`, which are absent everywhere. The report's value is the
offline/online offset measurement (a reproducible 0.06 gap, and the finding that the OOF-optimal rule
is not the public-optimal rule) — not a new best score.
