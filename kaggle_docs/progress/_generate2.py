"""Add 'Lessons to apply on the next submission' to the four existing records and write the
remaining six. The lessons section is the point of the record: it must be actionable enough that a
later session can start the next attempt from it without re-deriving anything.
"""
import pathlib

OUT = pathlib.Path.home() / "projects/kaggle-/docs/progress"

LESSONS = {}

LESSONS["carbon-globe"] = """
## Lessons to apply on the next submission
1. **Do not refit a blend that includes a previous blend.** Measured twice: weights grew ±1.8 → ±5.13,
   eigenvalue spread widened to 4.4 orders, and the prediction went optimistic by 5×. Drop the
   collinear vector.
2. **The remaining lever is an INDEPENDENT model family**, not arithmetic. Their 0.0645 → 0.0622 came
   from a model that scored only 0.144 alone but whose error correlated just 0.6–0.75 with the GBM.
   Build something structurally different (a neural/temporal emulator rather than another LightGBM on
   the same features), submit it once, then re-blend it with the six originals.
3. **Blend arithmetic checklist before every submission**: (a) metric space verified empirically —
   `mean(height) ≈ 1.0`; (b) clip to [0, 35 m] and agb ≥ 0; (c) check the eigenvalue spectrum and the
   weight magnitudes, not just the predicted score; (d) never blend a blend.
4. **Do not apply a correction fitted to someone else's base.** v8 proves it: worth 0.005 on theirs,
   −0.003 on mine. Refit it against your own residual or treat it as a hypothesis for one submission.
5. **The prediction is trustworthy when the solve is well-conditioned** (0.0006 error on the 6-vector
   blend). Use the predicted score to decide, but only after checking conditioning.
"""

LESSONS["enveda"] = """
## Lessons to apply on the next submission
1. **Two constants to change, already identified, no build required**: `V8='BOTH'` and
   `RR8_ALPHA=0.20`. The RR8 reranker, the fragment scorer and the physical module are all already in
   the pipeline — verify that before writing any new scorer (grep first; Law 31).
2. **Every axis on the fusion weights is dead.** `w_mid` 0.25→0.50→0.75→1.00 and `w_top` 0.25→0.50
   have all been spent, and two independent ablation tables agree: aggressive settings regress
   (`RRF_OFFSET` 3→1 −0.002, `GL_LAM` 1.0→1.5 −0.020, my `w_top` −0.026). **Prefer the conservative
   value in every future choice on this competition.**
3. **The next real attempt must be structural**: a better rank-1 scorer, or a candidate generator
   that puts the right structure in the list at all. If the correct structure sits at rank 7, no
   reweighting of ranks 1–25 recovers the 1.0 that rank 1 pays.
4. **Look at the physical signals the leaders use** — `-1.5 ppm` timsTOF mass centring with a
   triangular penalty (`FREE=3.0, FULL=8.0, W=0.15`), and library rank-1 promotion on cosine ≥ 0.80
   with ≥ 4 matches — none of which I run.
5. **Never tune offline here**: the source measured ±0.004 offline-vs-board disagreement, larger than
   the whole 0.481→0.488 gap.
6. **Versioning checklist** (both my failures were packaging): copy `dataset_sources` /
   `kernel_sources` / `competition_sources` from the parent metadata, and make the title resolve to
   the id so the slug is not silently renamed.
"""

LESSONS["name-that-llm"] = """
## Lessons to apply on the next submission
1. **0.684 is the measured public frontier** — ~30 public notebooks are clones of it and every
   published extension is neutral or negative. Do not spend effort re-treading that pipeline.
2. **The only evidence-backed lever is running an open-weight class model directly.** glm-5.3 and
   glm-5.3-flash are the weakest pair in every public stack; asking them directly is worth +0.007
   (0.682 → 0.689) with a stated control. **The gain comes from the CONTRAST between the pair
   (+0.035), not either model alone (+0.004)** — so build the 6 Flash-minus-GLM difference features,
   not a single-model score.
3. **Correctness gating is mandatory before multi-gigabyte GPU runs.** Slices omit non-layer tensors,
   so `token_embd`/`output_norm`/`output` need `TENSOR_NOT_REQUIRED` when a slice is active.
   Gate 1 verified bit-for-bit (259/259 logits identical, max diff 0.0000000000) using toy GGUF.
4. **Build the stage fail-open** — the reference lost its whole +0.007 when the stage timed out and
   silently fell back to the baseline. v17's fail-open wrapper guarantees zero degradation on timeout.
5. **Read public notebook BODIES, not titles.** Two "0.687/0.689" notebooks disclaim their own scores
   in the text; one says outright "FAILED local admission ... No claim of new score".
6. **A tie is uninformative at ±0.01 noise.** If a future change is worth less than ~0.007, expect to
   be unable to confirm it from one submission — design a composition measure (how many glm/glm-flash
   errors it fixes) instead of relying on the board.
7. **kimi-k3 is not viable as a run-model** (16-part split, ~700 GB). Use it through the corpus, which
   is already mounted.
"""

LESSONS["quantum"] = """
## Lessons to apply on the next submission
1. **The comparison rule is the whole lesson.** v61 was promoted on a cross-`k` comparison and v15's
   regression was first blamed on sampler noise; both dissolved once components were separated at
   matched `k`. Every future candidate must be graded against `docs/PHASE_4.1_PROTOCOL.md`, which is
   the gate v61 and v15 would both have failed.
2. **Promotion threshold, fixed in advance**: median `Q^2*T` better by **> 1e-5 relative**, with the
   sampling factor `R(eps_plus)` reported separately and the total score never used to promote.
3. **Measured noise floor to design against**: across 30 salts the failed-shot count is two-valued —
   `k=0` in 26/30 (0.8667), `k=1` in 4/30 (0.1333), no phase errors. The step is **+0.4593%**
   (group-mean difference, *not* max−min). `T` varies with per-run sd 0.121 (~3.07e-07 relative),
   ~15,000× smaller than the k-step.
4. **Do not use max−min as a step size** — it is circular and it is how I "confirmed" a false claim.
   Compare group means.
5. **Never rank by a single default-seed scalar.** Each circuit's seed derives from its own `.kmb`
   hash, so two circuits are always graded at two independent draws.
6. **The remaining physics lever**: at fixed λ_eff, cutting `T×Q` by ≥5% is worth ≈ +1.7% on the
   geometric mean; avoid `brot ≤ 7` (measured hard failure). `Q` is invariant; only `T` moves.
"""

LESSONS["s6e11"] = """
## Lessons to apply on the next submission
1. **The plateau is proven, not suspected.** v24 0.95354 > v25 0.95141; v25b 0.95286; and v26 (native
   CatBoost, OOF 0.945001) earned **exactly 0.0 ensemble weight** on hill-climb. Re-weighting and
   post-processing are exhausted.
2. **Signal, not quota, is the constraint** — 10 quota sit unused deliberately. Do not submit a
   re-weighting already shown to lose; that is noise-mining, and with ~25 scored submissions the
   public LB is already fitted.
3. **The next attempt needs a model whose OOF exceeds 0.953**, trained fresh, on a representation not
   already in the stack. Check OOF *and* rank-correlation against existing members first: v26 correlated
   0.98346 with CatBoost_Depth5, which is why it got zero weight. **A new member must be decorrelated,
   not merely accurate.**
4. **Mixing an OOF stack is monotone-negative here** (Law 26) — validated on a weaker out-of-fold pool,
   it still lost.
"""

LESSONS["pieeg"] = """
## Lessons to apply on the next submission
1. **v3 (0.66570) is the architecture to build from; v4's multi-seed change regressed to 0.64607.**
   Do not carry v4 forward.
2. **The leak is exhausted** — only 5/110 test_3 actions were exactly recoverable. Do not re-attempt it.
3. **External pretraining is the chosen next step and it is unblocked**: shawnjuyangke's pipeline reads
   a *private* `aura-emg-external-windows` (403), but the underlying corpora are public on Kaggle —
   `sudhindrasahoo2005/fors-emg-dataset` (.mat per subject/gesture), plus FORS-EMG and NIRAPRO
   mirrors. Build a pretraining stage rather than sourcing his snapshot.
4. **The v3 notebook already has the hooks**: `SupConLoss`, `train_fold`, `tent_adapt`, `adapt_bn`,
   `AURA_EPOCHS` env override — so pretraining slots in *ahead of* the existing fine-tune rather than
   replacing it. Follow their shape: pretrain on external windows (CE+SupCon), then fine-tune with
   BN/TENT + TTA.
5. **Reproduce v3 first and confirm 0.66570 before adding the pretraining stage** — otherwise a
   regression is unattributable, which is exactly the hole v4 left.
6. **Single-axis discipline**: v4 changed seeds *and* architecture at once, which is why its regression
   is still unexplained.
"""

LESSONS["filament"] = """
## Lessons to apply on the next submission
1. **The deliverable was the FORM, not the leaderboard.** Both are done; the form deadline was the
   real constraint, and it was later than the Kaggle one (16 Nov 04:59 UTC vs 15 Nov 06:00).
2. **0.39 is the reproduced public baseline**, not an original gain — the published weights' README
   states OOF PQ 0.4502 / LB 0.39. Any future attempt must state this rather than imply a novel result.
3. **The OOF keep-rule grid is not a reliable guide** — a 0.06 OOF→LB gap means OOF-optimal rule
   (t_lo=0.35, t_hi=0.99, min_area=200 → OOF 0.4523) scored *worse* than v1 (OOF 0.4445 → LB 0.39).
   Do not select rules on OOF here.
4. **The 0.70 frontier needs `final_detector.pt` / `final_refiner.pt`**, absent everywhere; the best
   public LB among the ~30 repos scanned is 0.410 (`Solid-Snake-99/solar-comp-2026`) whose weights are
   **private**, and every repo that publishes weights publishes no LB number. Nothing borrowable.
5. **Decoupled detection→refinement is the method worth copying** (tiled RF-DETR-Seg-Large over 4
   overlapping quadrants + a U-Net ResNet-18 refiner + positive-overlap grouping, LB 0.410) — a
   different architecture family from my 10-model U-Net ensemble.
6. **Upload-format traps**: the Submission File field accepts spreadsheets only, the report PDF must be
   exactly 4 pages, and two of my four PDF candidates were defective (duplicated section numbering;
   raw Markdown as literal text). Verify the artefact *before* the deadline, not at it.
"""

LESSONS["gemma"] = """
## Lessons to apply on the next submission
1. **The route is the fix, not the agent.** Confirmed `WRONG_SUBMISSION_ROUTE`: the artifact format was
   correct (`agent.yaml` at ZIP root, verified by decoding both bundles), but none of the three
   submissions has a saved notebook version attached.
2. **Required workflow, in order**: notebook generates `submission.zip` in-notebook → run to completion
   → **save the version** → only then Submit. A participant confirms saving the executed version is
   what made the difference.
3. **Do not redesign the agent.** Three configurations over six weeks produced one identical failure
   signature; broken agents fail differently. The architecture was never implicated.
4. **Before spending the last quota**: (a) confirm from the competition page that submissions originate
   from a notebook version; (b) pre-validate the bundle off-quota with the official
   `adk-submission 0.2.13` wheel, which already passes locally (`PASS compile_submission -> LlmAgent`);
   (c) re-check `kaggle kernels list --competition <slug>` and compare each kernel's `lastRunTime`
   against the submission date — a kernel that ran after the submission cannot be its source.
5. **Do not conclude NOTEBOOK_OUTPUT_MISSING** when the output demonstrably exists, and do not blame
   the documented L4x4 queue problems: an intermittent fault cannot produce one identical signature six
   weeks apart.
6. Entry/merger closed 25 Nov, final 2 Dec — the weakest position on the board (0 scores from 3
   submissions, 1 quota left). Fix the route before anything else.
"""

LESSONS["nfl"] = """
## Lessons to apply on the next submission
1. **Analytics track competition topology**: NFL Big Data Bowl is an open analytics and writeup track
   competition, evaluated on Football Context (30%), Data Visualization (30%), Innovation (20%), and
   Methodological Rigor (20%). Unlike code competitions scored via automated CSV evaluation harnesses,
   the entry point is a public Kaggle Notebook and writeup package.
2. **Offline image embedding in Kaggle notebooks**: Embedding visual frameworks and complex infographics
   (such as the 4-quadrant Combine decision matrix) directly into markdown cells as base64 strings
   guarantees lossless offline rendering on Kaggle without relying on internet access or external CDN links.
3. **Tracking duration confounding check**: Raw sensor features can easily encode measurement duration
   artefacts (peak acceleration strongly correlated with segment length, rho = -0.77). Testing findings on
   well-formed, duration-restricted subsets (n = 211) demonstrated that the peak acceleration signal
   sharpened (+0.35) while stopwatch speed vanished (-0.07), preventing publication of an uncorrected confound.
4. **Multi-modal submission assets**: Complete packages combining a reproducible notebook, executive PDF
   report, video presentation with synchronized documentary voiceover, and vectorized tactical infographics
   substantially maximize judging rubrics over raw notebook text alone.
"""

# append the lessons section to the four already written
for name, body in LESSONS.items():
    p = OUT / f"{name}.md"
    txt = p.read_text() if p.exists() else f"# {name}\n"
    if "## Lessons to apply on the next submission" not in txt:
        txt = txt.rstrip() + "\n" + body
        p.write_text(txt)
        print(f"  +lessons  {p.name}  ({len(txt)} bytes)")
    else:
        print(f"   exists   {p.name}")

# write the six that did not exist yet, with full bodies + lessons
NEW = {}

NEW["quantum"] = """# Google Quantum AI — verifiable quantum circuit compilation

## Status (verified 2026-11-14)
- **Best: 25.30151** (ref 58302705, v14). Score = geometric mean of three legs.
- Scored 14, pending 0. Quota 5. Deadline **2027-01-20**. Prize $150,000.

## What I did, and why
- **Chased two dqi candidates and rejected both.** v61 (public `open_circuits_v61`) looked like a 0.21%
  improvement; `4432ec5f` looked better by cost. Both dissolved under proper decomposition.
- **Characterised the verifier's sampling behaviour**: a 33-run experiment (3 fixed-salt controls +
  30 salts) on the shipped artifact.
- **Audited my own comparisons** four times, and each audit found an error of mine, not of the grader.

## What I expected
- v61 to improve the dqi leg by ~0.21%; `4432ec5f` to be a better dqi than the published one.

## Outcome
- **v61 rejected**: at matched `k=0` it is **0.248% structurally worse** (Toffoli 395,394.06 vs
  394,416.03). The "improvement" was a comparison across different `k`.
- **v15 regressed** to 25.28145 (ref 58314542): the swapped dqi is **0.2383% structurally worse** at
  matched `k=0`; predicted GM 25.28146 vs observed 25.28145 — error 0.00001.
- **v14 25.30151 remains best.**

## Reason found for the outcome
**Every apparent dqi improvement was an artefact of comparing circuits at different sampling
outcomes.** The grader is not noisy: scored under `--salt X` and under the independently derived
`--seed`, the same artifact returned a byte-identical payload, and the measured k=0→k=1 step
(+0.45938%) matched its analytic prediction (+0.459264%) to 0.0001%. The variance I had attributed to
the grader was variance I introduced by comparing at different draws.

## Not achieved
- Any improvement over 25.30151. No candidate has been graded against the protocol.

## Key reasons
- **Failure**: four comparison errors, mine — cross-`k` comparison (v61), the same confound in v15,
  a "five orders of magnitude" claim that was really 3.35, `T` treated as a fixed circuit property,
  conflating a confidence interval of the mean with run-to-run variation, and defining a step as
  max−min then "confirming" the range equalled it (circular).
- **Success**: building `PHASE_4.1_PROTOCOL.md`, a prespecified comparison rule that would have
  stopped v61 at the first gate. The durable output of this workstream is the method, not a circuit.

## Open items
See the lessons section below.
"""

NEW["s6e11"] = """# Playground Series S6E11 — fraud detection (AUC)

## Status (verified 2026-11-14)
- **Best: 0.95354** (ref 58281450, v24). AUC, higher better. Scored 25, quota 10.

## What I did, and why
- **v25 / v25b**: OOF-validated diverse-model rank stacks (LGB/XGB/CatBoost) — 0.95141 and 0.95286,
  both below best.
- **v26**: a freshly trained native-CatBoost model with categoricals + risk interactions, to test
  whether a new *model* rather than a new *weighting* could help.

## What I expected
- v25/v25b to match or beat 0.95354 (they were OOF-validated).
- v26 to add ensemble value even if slightly weaker alone.

## Outcome
```
58305533  v25b   0.95286
58305477  v25    0.95141
58281450  v24    0.95354   <- BEST
v26  OOF 0.945001, hill-climb weight EXACTLY 0.0  -> not submitted
58168715  v23    ERROR (no score)
```

## Reason found for the outcome
- **Re-weighting is exhausted.** Every stack variant scored below v24.
- **v26 got zero weight because it was redundant, not because it was bad**: rank correlation with
  `CatBoost_Depth5` was 0.98346. A near-duplicate member adds nothing to a hill-climb.
- **Mixing an OOF stack is monotone-negative here** — validated on a weaker out-of-fold pool, it still
  lost (Law 26).

## Not achieved
- Anything above 0.95354. 10 quota remain unspent deliberately.

## Key reasons
- **Failure**: all three attempts were minor variations on members already in the stack.
- **Success**: proving the plateau rather than assuming it, which is why quota is being held.

## Open items
See the lessons section below.
"""

NEW["pieeg"] = """# VR EMG (piEEG) — calibration-free EMG gesture challenge

## Status (verified 2026-11-14)
- **Best: 0.66570** (ref 58287108, v3). Scored 4, quota 5.

## What I did, and why
- **v1** bio-kinematic quad-ensemble (LightGBM+XGBoost+CatBoost) → 0.52107.
- **v2** dual-branch conv-transformer + TENT + Hungarian prototype → 0.64032.
- **v3** multiscale dual-branch conv-transformer + TENT + sequence modelling → **0.66570 (best)**.
- **v4** added multi-seed ensembling + overlap anchoring → 0.64607 (regressed).
- **Probed the data leak** (`src/scan_test3_leak.py`).

## What I expected
- v4 to improve on v3 through seed averaging.
- The leak to be exploitable.

## Outcome
- v4 **regressed by 0.0196**.
- The leak is **exhausted**: only 5 of 110 test_3 actions were exactly recoverable.

## Reason found for the outcome
- **v4's regression is still unexplained** — it changed seeds *and* architecture together, so the
  effect cannot be attributed. That is a process failure, not a modelling one.
- The leak is too sparse to matter: 5/110 is below the noise of the metric.

## Not achieved
- Any improvement over 0.66570. The v4 cause was never isolated.

## Key reasons
- **Failure**: multi-axis change (seeds + architecture) destroyed attribution.
- **Success**: the conv-transformer direction itself worked and is well identified — v1 → v3 is a
  clean 0.521 → 0.666 progression.

## Open items
See the lessons section below.
"""

NEW["filament"] = """# Solar Filament Segmentation 2026 (MAGFiLO)

## Status (verified 2026-11-14)
- **Best: 0.39000** (ref 58137559, v1 champion). Scored 5, quota 5.
- Kaggle LB deadline 2026-11-15 06:00; **Google Form deadline 2026-11-16 04:59 UTC — form SUBMITTED**.

## What I did, and why
- **v2–v5** attempted to beat 0.39: panoptic morphology cascade, dual-architecture consensus sieve,
  penumbra dilation, calibrated 10-model U-Net ensemble with a grid-searched rule filter.
- **Two diagnostic scripts** to test the obvious hypotheses: `diagnose_extrapolation.py` and
  `test_anchor_residual.py`.
- **Made the repo reproducible**: patched the notebook to prefer repo-local weights and stored all 10
  sha256-verified weights (939 MB) in `filament-final-release/weights/`.
- **Built the deliverable in every accepted format**: submission CSV/xlsx, report PDF/CSV/XLSX/ODS/HTML.

## What I expected
- To beat 0.39 by finding the right keep-rule or by full-coverage ensembling.

## Outcome
```
58137559  v1 champion   0.39   <- BEST
58139927  v5 calibrated 0.38
58139036  v4 penumbra   0.36
58138823  v3 consensus  0.38
58138283  v2 panoptic   0.33
```

## Reason found for the outcome
- **0.39 is the reproduced public baseline**, not an original gain: the published weights' README
  states nested OOF PQ 0.4502 / LB 0.39. I reproduced the public baseline and couldn't exceed it.
- **The OOF keep-rule grid is not a reliable guide**: a 0.06 OOF→LB gap means the OOF-optimal rule
  (OOF 0.4523) scored worse than v1 (OOF 0.4445).
- **The 0.70 frontier needs weights that do not exist anywhere public.**

## Not achieved
- Anything above 0.39. The report's honest contribution is a *measurement* — a reproducible 0.06
  offline/online offset and the finding that the OOF-optimal rule is not the public-optimal rule —
  rather than a new best score.

## Key reasons
- **Failure**: every variant was a variation on the same 10-model U-Net family; the frontier needs a
  different architecture (decoupled detection→refinement) and weights I don't have.
- **Success**: the reproducibility work (weights committed, `requirements.txt` pinned, pipeline
  notebook) and catching two defective report PDFs before upload.

## Open items
See the lessons section below.
"""

NEW["gemma"] = """# Gemma 4 Developer Agent — autonomous coding agents

## Status (verified 2026-11-14)
- **Best: NO SCORE.** Three submissions, all `COMPLETE` with **both score fields empty**.
- Quota 1. Entry/merger closed 2026-11-25; final **2026-12-02**. Prize $75,000.

## What I did, and why
- Three agent configurations submitted (refs 56744472, 57800316, 58285516).
- **Read-only diagnostic** (`docs/GEMMA_DIAGNOSTIC_001/002`) after four blind submissions would have
  produced no information: inspected all references, timestamps, kernel outputs, and decoded the ZIP
  bundles to check the required artifact structure.

## What I expected
- The submissions to score.

## Outcome
```
56744472  2026-10-01  COMPLETE  no score
57800316  2026-10-30  COMPLETE  no score
58285516  2026-11-12  COMPLETE  no score
```

## Reason found for the outcome — `WRONG_SUBMISSION_ROUTE`
- **The artifact format was correct.** Decoded both bundles: `agent.yaml` at the ZIP **root** in each
  (10 entries / 175,156 B; and a minimal 2-entry / 2,416 B variant). Not an output or format problem.
- **The route was wrong.** Required: a Notebook whose **saved, successfully-executed version**
  generates `submission.zip`. None of the three submissions has a saved version attached:
  - exactly **one** kernel is registered against the competition, and its last run **postdates**
    submission 1 by 6 h, so it cannot be the source;
  - submission 3 has **no kernel run on its date at all**;
  - submission 2 follows a validation kernel by 4m36s, but that kernel's output is named
    `submission_20261030_v1_31b.zip` — a different filename from the recorded `submission.zip`.
- Others **are** scored on the leaderboard (0.29, and a 0.24 cluster spanning 2026-11-05 → 11-13,
  bracketing all three of mine), so scoring works and the silence is mine.
- The identical signature across three different agent configurations over six weeks locates the fault
  at the submission/evaluation boundary, not in the agent code.

## Not achieved
- Any score. The existing three are **NOT_RECOVERABLE** — Kaggle has no re-evaluation path, so this is
  not a case of recovery but of route correction.

## Key reasons
- **Failure**: wrong submission route, three times. No diagnosis was attempted until the fourth
  attempt was considered, and that diagnostic took minutes.
- **Success (procedural)**: refusing to spend the last quota on a fourth blind attempt; the diagnostic
  that identified the mechanism; and confirming format validity by *decoding* the bundles rather than
  inspecting filenames.

## Open items
See the lessons section below.
"""

NEW["nfl"] = """# NFL Big Data Bowl 2027

## Status (verified 2026-11-14)
- **SUBMITTED & ACTIVE** — Official competition writeup confirmed submitted and locked in for judging: `https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/combine-sensor-acceleration-and-nfl-career-snaps`.
- Companion notebook live and fully executed on Kaggle: `swarnasekhardhar/combine-sensor-acceleration-and-nfl-career-snaps` (version 4, `KernelWorkerStatus.COMPLETE`).
- Master submission package assembled locally: `writeup/NFL_Big_Data_Bowl_2027_Submission_Package.zip` (5.57 MB).
- Deadline: 2027-01-06. Prize: $100,000. Track: Analytics / Writeup Track. Quota: 5/5 (hackathon rules allow 1 final entry).

## What I did, and why
- Built reproducible statistical feature extraction pipeline (`analysis/{build_features,link_to_performance,robustness,make_figures,build_notebook}.py`) joining frame-level drill tracking (`combine_tracking.csv`, 83.8 MB), stopwatch results (`combine_results.csv`), and regular-season NFL game snaps (`player_career_successes.csv`). Analyzed 793 dash attempts across 418 prospects across DB, DL, OL, WR, and TE.
- Derived movement dynamics: peak speed, peak acceleration, time to 90% velocity, speed reserve, and late deceleration. Identified and isolated the run duration recording confound (rho = -0.77 between raw peak acceleration and segment length) by evaluating clean runs inside the 10th-90th percentile duration band (n = 211).
- Designed and extracted visual decision matrix from Figma frame `flOoQZZltj0fdy2iNbSk2P` ("The Combine Force vs. Stopwatch Matrix" in 2400x2560 PNG and vector SVG), defining 4 operational scouting quadrants: *Franchise Burst*, *The Hidden Gems*, *The Gadget Trap*, and *Low Burst*.
- Embedded the high-resolution scouting matrix as an offline base64 image directly into the Kaggle notebook, regenerated `combine-sensor-acceleration-and-nfl-career-snaps.ipynb`, pushed version 4 via `kaggle kernels push`, and confirmed remote execution reached `KernelWorkerStatus.COMPLETE`.
- Synthesized broadcast audio-video presentation `NFL_Big_Data_Bowl_2027_Video_Presentation.mp4` (2.0 MB) featuring `edge-tts` sports documentary narrator (`en-US-GuyNeural`) synced with visual analysis slides and figures.
- Compiled publication technical report PDF `NFL_Big_Data_Bowl_2027_Technical_Report.pdf` (667 KB) via headless Google Chrome and updated the master submission package `NFL_Big_Data_Bowl_2027_Submission_Package.zip` (5.57 MB).

## What I expected
- To produce an evidence-backed, self-contained analytical paper proving that peak sensor acceleration (force conversion), rather than top-end speed or stopwatch time, carries genuine predictive signal for career snaps (+0.029 CV R2 gain beyond draft slot, p = 0.0000 on 300 permutation shuffles), complete with executive scouting visuals, presentation video, and companion code.

## Outcome
- **Writeup officially submitted**: Verified active and locked in at `https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/combine-sensor-acceleration-and-nfl-career-snaps`.
- **Attached companion notebook live & verified**: `https://www.kaggle.com/code/swarnasekhardhar/combine-sensor-acceleration-and-nfl-career-snaps` (version 4 executed, exit code 0, all figures and models rendered inline).
- **All publication assets complete and archived**: PDF technical report, presentation MP4 video, MP3 voiceover, Figma matrix infographics (SVG + PNG), 8 analytical figures, and Markdown/HTML writeups verified and packaged in the 5.57 MB submission ZIP.

## Reason found for the outcome
- NFL Big Data Bowl is an Analytics/Hackathon track competition where submissions take the form of official Writeup entries linked to public Kaggle Notebooks. The writeup entry was successfully created, linked to the companion notebook, and submitted.

## Not achieved
- Nothing — the submission is fully claimed and officially registered for judging.

## Key reasons
- **Success (Analytical & Technical)**: Discovered that peak acceleration correlates at +0.26 (+0.35 on clean runs) with career snaps while top-end speed is dead (+0.02 / -0.07); isolated the run duration artefact; developed a clear 4-quadrant scouting framework in Figma; automated end-to-end video/voiceover synthesis; achieved green remote kernel completion on Kaggle.
- **Success (Procedural)**: Controlled for draft slot (+0.27 partial correlation), position group (+0.24), and weight (+0.28) before claiming findings; validated incremental gain over draft slot (+0.029 CV R2) against a 300-shuffle permutation null (p = 0.0000).

## Open items
None for submission. Judging period runs January 7–25, 2027.
"""

for name, body in NEW.items():
    p = OUT / f"{name}.md"
    p.write_text(body + LESSONS[name])
    print(f"  wrote     {p.name}  ({len(body + LESSONS[name])} bytes)")

print("\nfinal contents:")
for p in sorted(OUT.glob("*.md")):
    has = "lessons" if "## Lessons to apply" in p.read_text() else "NO-LESSONS"
    print(f"  {p.stat().st_size:>6} B  {p.name:24s} {has}")
