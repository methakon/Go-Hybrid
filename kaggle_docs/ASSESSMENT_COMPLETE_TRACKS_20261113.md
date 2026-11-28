# Cross-Track Assessment — COMPLETE-Status Competitions (2026-11-13)

Method for every track: read the live rules and metric, read back the submission history and
leaderboard from Kaggle, reconcile the two, then decide whether a better artefact exists. A track
is only pursued when a candidate can be shown to improve on the standing best; nothing is submitted
to fill quota.

---

## 1. CarbonGlobe / IEEE BigData Cup 2026 — deadline 2026-11-16 (3 days)

```
metric   relative MSE, LOWER IS BETTER, target = raw / global mean
submit   id,height,agb, 185,130 rows   (6171 sites x 15 ages x 2 scenarios)
prize    no cash
```

Verified: best **0.082** (ref 58300704). The apparent "best 0.089" in a naive parse is the error
produced by taking a max() of a lower-is-better metric; the true best is the minimum, 0.082.
Round trip: 0.086 -> 0.088 (regression) -> 0.082 (current best).

Action taken: **v5 `carbonglobe-apex-v5-full-coverage` is RUNNING** (CPU kernel, no GPU quota
consumed). Two hypotheses for the local-to-board gap were tested and REJECTED before building:

```
climate extrapolation   99.9% of test sites lie inside the training forcing range, 0.0% beyond it
anchor dilution         training on the anchor-residual changed held-out by -0.0001 (nothing)
```

v5 therefore changes only the two things left: full site coverage (30,720 -> all 54,152 sites) and a
larger boosting cap (3000 -> 6000 rounds). Auto-dispatch validates 185,130 rows / `id,height,agb`
and uploads on completion.

---

## 2. Enveda CASMI26 — deadline 2026-12-14

```
metric   (as configured) best 0.481, 5 submissions used, quota 5
prize    $50,000 Featured      entrants: 52
```

Verified: best **0.481** (ref 58286191), v4 0.481, v3 0.473. Trajectory 0.473 -> 0.481 -> 0.481.

**This is the most attractive un-pushed track: a $50,000 featured prize with only 52 teams.** The
last two submissions produced no gain, so the remaining work is a new approach rather than another
prior refit. Not pursued in this session; flagged as the highest expected value per unit effort.

---

## 3. Solar Filament 2026 — deadline 2026-11-15 (2 days)

```
metric   Panoptic Quality, with fragmentation and over-merging penalties
submit   filament_id,segmentation_rle CSV
prize    $3,000 pool, top 3, prize proportional to score^2
```

Verified history:

```
58137559  0.39  Apex v1 champion: 10-model U-Net ensemble        <- BEST
58139927  0.38  Apex v5 calibrated
58138823  0.38  Apex v3 dual-architecture consensus sieve
58139036  0.36  Apex v4 penumbra morphological dilation
58138283  0.33  Apex v2 panoptic morphology cascade
```

Every post-processing variant regressed. The v1 kernel log shows why: v1 **already uses the
out-of-fold-optimal keep rule** (`t_lo 0.35, t_hi 0.99, area 200, mean 0.85`, OOF PQ 0.4523), which
also dominates on the score-transformed estimate. Confirmed independently against the full
33,880-row OOF grid. The keep-rule axis is exhausted.

The real defect was elsewhere: the released repository could not reproduce anything. The notebook
resolved its weights through `find_file()` under `/kaggle/input`, and the repo contained no weights
at all, which under the rules ("cannot be reproduced without significant effort will not be
evaluated") is a non-evaluation. Fixed and independently verified:

```
weights downloaded   dariushafshar/solar-filament-unet-weights (10 folds + receipt + OOF grid)
integrity            all 10 checkpoints match the receipt sha256
notebook patched     loads weights/ from the repo, Kaggle mount retained as fallback
provenance           credited in NOTICE.md
pushed               commit be6d4e7; 16 files, 939 MB, anonymously readable
```

**Outstanding and blocking: the final-submission Google Form requires a Google sign-in.**
Deadline 2026-11-15 23:59 CDT. Attach `report.pdf`, link
`https://github.com/methakon/solar-filament-segmentation-2026`.

Note: the 0.39 best is the *public baseline reproduced* (that dataset card reports OOF 0.4502 /
public 0.39), not an original gain.

---

## 4. Google Quantum Compilation — deadline 2027-01-20

See `google-quantum-circuit-compilation/docs/ASSESSMENT_20261113.md` for the full write-up.

```
score = ( PROD cost_ref/cost )^(1/3)     invsqrt Q x C | dqi R(e+) x Q^2 x T | dfthcsos lambda_eff x T x Q
standing 25.30151 (ref 58302705), rank 924/2970, 4 quota left
leaderboard top 29.90871  ->  gap +4.6072 (+18.2%)
prize $150,000 + $30k single-task + $10k milestone (Nov 20) + $10k longest leader
```

Finding that is not about score: the milestone (Nov 20, 7 days) and longest-leader (Jan 4) prizes
require a **public** notebook; the kernels here are `is_private: true`, so those $20,000 are
currently unreachable regardless of score.

Leverage: a geometric mean means a 50% cost cut on one leg is worth +14.5% overall. The weakest leg
is chemistry (11.20x) against dqi (65.17x), so chemistry and dqi's squared Q term are where effort
pays. Verifiers are local: grade candidates in ~1 minute before spending a 45-minute scoring slot.

---

## 5. Name That LLM — deadline 2027-01-13

```
metric   balanced accuracy, mean over candidate models
type     CODE COMPETITION: the notebook is submitted and re-run against ~4000 hidden passages;
         the committed output holds only the example rows BY DESIGN
prize    $5,000 x 10
```

Verified: best **0.684** (ref 58286041). v16 submitted this session as a notebook, **ref 58304740
PENDING**, changing one axis (the complementary stack folded into the expert probabilities in log
space rather than a convex mix). Caveat recorded in the notebook itself: identical code has scored
0.643-0.654, so a single board result cannot confirm a +0.004-scale change.

Correction made this session: I had previously written v16 off as "blocked" because its committed
output was a 3-row stub. That was wrong: the stub is by design.

---

## 6. VR Calibration-Free EMG (piEEG) — deadline 2026-12-01

```
best 0.66570 (ref 58287108)   v4 regressed to 0.64607 (ref 58300050)
prize $1,000 Community, 16 entrants, 4 submissions used
```

The leak is exhausted (5 of 110 test_3 actions recoverable, stable across tolerances), and the
multi-seed variant regressed, which points at saturated variance rather than a fixable defect.
Lowest value per unit effort on the board: $1,000 across 16 teams.

---

## 7. Playground S6E11 — deadline 2026-11-30

```
metric ROC AUC   prize 3 Swag (no cash, no medals)   best 0.95354, rank 90/1665, top 0.95465
```

Four independent tests this session, all negative:

```
v25  pure OOF-validated diverse stack        LB 0.95141   (-0.00213)
v25b 50/50 stack + v24 anchor                LB 0.95286   (-0.00068)
v26  fresh CatBoost, native cats, 45 feats   OOF 0.945001 (below the pool's 0.950027)
v26  added to the stack                      +0.000000, optimiser weight 0.0 (rank corr 0.98346)
```

Structural finding: best OOF 0.950027 sits BELOW the LB score 0.95354, so the submission carries
signal the validation pool does not contain (other competitors' shared predictions). Nothing
self-trained can be validated against that. Prize is swag only; deprioritised.

---

## 8. Gemma 4 Developer Agent — deadline 2026-12-02

```
entries 3, ALL COMPLETE WITH NO SCORE RETURNED. quota 1 remaining.
```

The last entry moved from PENDING to COMPLETE with a blank score, matching all previous attempts.
This is a systemic evaluation issue rather than queue congestion, and it should be understood before
the final quota slot is spent.

---

## Summary

```
track                best       headroom            verdict
CarbonGlobe          0.082      top 0.022, 3 days   v5 RUNNING, auto-dispatch armed
Enveda CASMI26       0.481      $50k / 52 teams     HIGHEST VALUE, not yet pushed
Quantum              25.30151   +18.2% to #1, $150k leverage in chemistry; prize eligibility broken
Name That LLM        0.684      +0.085 to top       v16 PENDING (ref 58304740)
Solar Filament       0.390      plateau proven      repo fixed; FORM NEEDS USER SIGN-IN (2 days)
piEEG                0.66570    leak exhausted      lowest value ($1k / 16 teams)
S6E11                0.95354    swag only           no scope; 4 tests negative
Gemma                 no score   $75k+, 1 slot      blank-score cause unknown
```
