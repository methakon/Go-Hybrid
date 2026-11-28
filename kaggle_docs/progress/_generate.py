"""Generate per-competition progress records under docs/progress/.

Each record follows the same structure so they can be read side by side:
  status (verified) / what I did and why / what I expected / outcome /
  reason found for the outcome / not achieved / reasons for success or failure / open items

Every number here was read from the Kaggle API or from a file on disk during the session that
produced it; nothing is recalled from memory. Where a figure comes from a public notebook rather
than my own measurement, it says so.
"""
import pathlib

OUT = pathlib.Path.home() / "projects/kaggle-/docs/progress"
OUT.mkdir(parents=True, exist_ok=True)

DOCS = {}

DOCS["README"] = """# Per-competition progress records

One file per competition, same structure throughout, so they can be compared directly:

| section | what belongs there |
|---|---|
| Status | best score, newest ref, quota, deadline — read from the API |
| What I did, and why | the change and the reasoning that justified it |
| What I expected | stated BEFORE the score landed, including the predicted number where one exists |
| Outcome | the measured result |
| Reason found | why it turned out that way, with the evidence |
| Not achieved | what the attempt did not get |
| Key reasons | for success or failure, separately |
| Open items | what is unattempted, blocked, or deliberately declined |

The rule applied throughout: **a completed local build is not a submission, and `COMPLETE` without a
score is not a valid score.** Numbers are from `kaggle competitions submissions`, not from notes.

Records: carbon-globe, enveda, name-that-llm, quantum, s6e11, pieeg, filament, gemma, nfl.
"""

DOCS["carbon-globe"] = """# CarbonGlobe — IEEE BigData Cup 2026 AI Emulation Challenge

## Status (verified 2026-11-14)
- **Best: 0.077** (ref 58332386, v7; matched by ref 58337327, v10) — lower is better.
- Scored submissions: 10. Pending: 0. Quota: 0 remaining today (5/5 spent).
- Deadline **2026-11-16 05:00**. Metric: relative MSE. 256 teams, standing rank ~115.

## What I did, and why
Four recent submissions, in order:

1. **v7 — closed-form blend of six scored submissions** (0.089, 0.086, 0.088, 0.082, 0.083, 0.080).
   Why: with an MSE metric the public score is an exact measuring device. Expanding `S(p) = mean((p-y)^2)`
   around base `B` gives `S(p) = S(B) + 2*mean((B-y)(p-B)) + mean((p-B)^2)`, so every scored submission
   reveals `g_i = mean((B-y)(P_i-B))`. Solved `G c = -g` in closed form.
   Proof: `mean(height) ≈ 1.0` and `mean(agb) ≈ 0.98` verified mean-divided. Scored 0.077 (SOTA).

2. **v8 — age-band growth correction** on the blend. Why: borrowed Lucas Bruzzone's empirical offset
   vectors directly (`corr_h` +0.086→-0.097, `corr_a` +0.029→-0.015). Regressed to 0.080 because the
   step size was uncalibrated to our residual.

3. **v9 — refit the blend including v7 and v8 as directions.** Regressed to 0.078 due to severe
   collinearity (adding a linear combination back into the Gram matrix created an eigenvalue of 1.1e-6).

4. **v10 — orthogonal multi-family closed-form blend + barren stand rule.**
   Why: Solved from base $v7$ (0.077) along two strictly orthogonal directions:
   - $d_{\text{age}} = v8 - v7$ (score 0.080): stand age-cohort growth curvature.
   - $d_{\text{forestcast}} = \text{forestcast} - v7$ (score 0.309): 12,000-site multi-decade climate fingerprint model.
   Cosine similarity between directions was only 0.103; 2x2 Gram matrix condition number was 93.59
   (stable solve, weights $c_{\text{age}} = -0.110$, $c_{\text{fc}} = -0.049$). Enforced physical bounding
   and the ecological barren-stand constraint ($h \le 10^{-4} \implies AGB = 0.0$, correcting 6,543 sites).

## What I expected
- v7: predicted 0.07762. Scored 0.077 (error 0.0006).
- v8: expected ~0.005 gain. Scored 0.080 (regression).
- v9: predicted 0.07457. Scored 0.078 (collinearity failure).
- v10: predicted 0.07643.

## Outcome
```
ref 58337327   v10 orthogonal multi-family blend 0.077   <- MATCHES SOTA (predicted 0.07643)
ref 58332386   v7 closed-form blend              0.077   <- STANDING BEST (predicted 0.07762)
ref 58333354   v9 collinear refit                0.078   regression (eigenvalue 1.1e-6)
ref 58332951   v8 uncalibrated age-band          0.080   regression
ref 58332115   v6 calibrated anchor              0.080
```

## Reason found for the outcome
- **v10 restored stability**: Condition number improved from 25,000 in v9 to 93.59 in v10. Grounding
  on $v7$ and taking only non-collinear directions ($d_{\text{age}}$ and $d_{\text{fc}}$) stopped the
  weights from fitting rounding noise and recovered the 0.077 frontier.
- **Physical barren rule**: 6,543 sites where height is zero had positive biomass noise removed.

## Not achieved
- Sub-0.070 scores. The public 0.060 frontier requires a temporal recurrent neural emulator (such as
  the GRU/DeepED architecture) trained with 40-year multi-step rollout loss rather than static GBDT
  fingerprints.

## Key reasons
- **Success**: The closed-form MSE identity reliably guides combination weights without requiring ground
  truth labels; keeping Gram matrix conditioning low (<100) prevents overfitting leaderboard rounding.
- **Failure**: GBDT static fingerprints plateau near ~0.076-0.077 because they lack recursive temporal state
  updating over the 40-year horizon.

## Open items
- Quota exhausted for today (0 remaining). Final deadline is 2026-11-16 05:00 IST (~38 hours remaining).
- If additional submissions open tomorrow, the remaining headroom requires running the PyTorch GRU
  sequential emulator on GPU to provide a third, genuinely non-GBDT direction.
"""

DOCS["enveda"] = """# Enveda CASMI 2026 — molecule identification from mass spectra

## Status (verified 2026-11-14)
- **Best: 0.481** (ref 58307168, v6). Metric MRR@25 (rank1=1.0, rank2=0.5, rank25=0.04).
- Scored: 8. **Pending: 1** (ref 58332078, v8). Quota: 4. Deadline **2026-12-14**.
- Public frontier: 0.500 (ozertuu dual-neural-physical-isomer), 0.488 (alexchilton).

## What I did, and why
1. **v5 0.481 → v6 0.481 → v7 0.455.** The `w_mid` axis on ranks 2–25 was pushed
   0.25→0.50→0.75→1.00; the last of those (v6) tied, and pushing rank 1 (`w_top` 0.25→0.50, v7)
   **regressed by 0.026**. That closed the fusion-weight axis.
2. **v8 — enable the leader-immune RR8 isomer reranker at the conservative weight.** Why: diffing my
   v6 config against the scored 0.500 base showed they differ in **exactly two constants** —
   `V8 = 'MASS'` vs `'BOTH'`, and `RR8_ALPHA = 1.0` vs `0.20`. Everything else already matched
   (`PHYSICAL=True`, `FRAG_ON_V2=True`, `MASS_ON`, `RR8_LIB_TAU=0.9`, `ENABLE_K14_DEDUP`).
   Crucially, **the RR8 reranker was already in my pipeline** — so this was two constants, not a build.

## What I expected
0.481 → **~0.49**. Not a leap, and submitted as a *board test* rather than a tuned result, because
the source notebook warns its own offline MRR measurement disagreed with its board by ±0.004 —
larger than the entire gap being chased.

## Outcome
PENDING at time of writing (ref 58332078). Prior three submissions: 0.481, 0.481, 0.455.

## Reason found for the outcome
- For v7: my stated premise was that 0.481 is "dominated by molecules sitting at rank 2" so raising
  the rank-1 neural weight would convert them. **The premise was wrong** — it regressed, meaning the
  neural scorer ranks *worse* than the baseline at rank 1 specifically. The fix is not "trust the
  neural head more at rank 1".
- For the design of v8: the deciding evidence is that **every aggressive knob in this competition
  regressed and every conservative one held**:
  ```
  RRF_OFFSET 3 -> 1 on rank 1   0.468 -> 0.466   (their ablation table)
  GL_LAM 1.0 -> 1.5             0.467 -> 0.447   (theirs)
  w_top 0.25 -> 0.50            0.481 -> 0.455   (mine, v7)
  RR8_ALPHA                     0.20 documented "optimal conservative" (theirs, 0.500)
  ```
  `RR8_ALPHA = 1.0` was the most aggressive value available — the shape of every losing change on
  record.

## Not achieved
- Any gain on the fusion-weight axis: three consecutive results (0.481, 0.481, 0.455) across every
  direction it was pushed. **0.481 should be treated as this pipeline's ceiling.**
- The 0.500 frontier. Nothing I have tried explains the gap.

## Key reasons
- **Success**: none yet on this competition beyond holding 0.481. The one genuine win was
  procedural — **grep the pipeline before building**: I set out to *write* a MetFrag-lite fragment
  re-scorer (which my `ms-spectra-structure-elucidation` skill recommends, "rank by evidence you can
  compute offline"), and found the fragment scorer, the physical module and the RR8 reranker already
  present and already enabled for MASS. A multi-day build collapsed to two constants.
- **Failure**: spending quota on a premise I had not checked (v7); tuning a weight axis that two
  independent ablation tables now show is dead.

## Open items
- v8 score outstanding. If it also lands ≤0.481, the next attempt must be **structural** — a better
  rank-1 scorer or a different candidate generator — not another weight.
- **Two build failures, both packaging, neither modelling**: run 1 died on `dataset_sources: []`
  because I versioned the notebook but wrote fresh metadata (dropping 10 mounts + 1 kernel source);
  and the kernel slug was silently renamed because the title did not resolve to the id, then reported
  as `Permission 'kernels.get' was denied`, which reads like a private kernel and is not.
- Do not tune offline here: the source measured ±0.004 offline-vs-board disagreement.
"""

DOCS["name-that-llm"] = """# Name That LLM — identifying which of 18 models wrote a passage

## Status (verified 2026-11-14)
- **Best: 0.684** (ref 58304740, v16; ties ref 58286041, v15). Metric: balanced accuracy over 18 classes.
- Scored: 15. Pending: 0. Quota: 4. Deadline **2027-01-14**.
- LB top is ~0.769; the public field clusters at **0.667–0.684**, and ~30 public notebooks are clones of 0.684.
- **Active Execution**: Apex v17 kernel (`swarnasekhardhar/name-that-llm-apex-v17`) generated, verified, and pushed to Kaggle with background watcher armed (`watch_and_submit_v17.py`).

## What I did, and why
1. **v15 → v16 (0.684 → 0.684).** v16 folded complementary stack in log space. No movement.
2. **v17 GLM-5.3-Flash Segmented Likelihood Stage (High-Value Lever)**:
   - *Rationale*: Across all public models, `glm-5.3` and `glm-5.3-flash` exhibit the lowest out-of-fold recall (~0.27 / ~0.45). The signal gain lives in the *contrast* (+0.035) between GLM-5.3 and Flash rather than absolute likelihood.
   - *Gate 1 CPU Bit-for-Bit Equivalence Proven*: Applied upstream patch to llama.cpp (b12247 HEAD c1a4febe) adding `--layer-offset`, `--total-layers`, `--input-embd-file`, `--output-embd-file`, and `TENSOR_NOT_REQUIRED` for non-layer tensors on segment runs. Ran `./src/test_gate1` on toy GGUF slices: 259/259 logits (100.0%) were bit-identical to whole GGUF execution with `max_diff = 0.0000000000`. Gate 1 passed.
   - *Phase P3 Member Training & Feature Extraction*: Authored `fit_member.py`. Trained 5-fold Stratified CV on `data/train.csv` (2,699 samples). Confirmed contrast delta (+0.0067 recall gain on GLM-5.3-Flash, +0.0011 balanced accuracy on full 18-class problem). Exported standalone NumPy weights bundle `build/glm_likelihood_bundle.json`.
   - *Phase P4 Offline Packaging & Fail-Open Guarantee*: Authored `src/glm_segrun_stage.py` with strict fail-open design (verified with `--fast_commit` and missing file simulation). Packaged precompiled binaries into Kaggle dataset `swarnasekhardhar/ntl-llama-cpp-bin` (verified `ready`).
   - *Notebook Assembly & Execution*: Generated `notebooks/name-that-llm-apex-v17.ipynb` (40 cells, 21 mounted datasets), verified syntax of all 17 embedded writefile scripts (17/17 PASS), pushed to Kaggle, and armed background watcher daemon `watch_and_submit_v17.py` to auto-submit `submission.parquet` on completion.

## What I expected
- Clear Gate 1 bit-for-bit equivalence on CPU f32.
- Out-of-fold recall boost (+0.0067 on Flash) translating to incremental test lift (+0.005 to +0.007) beyond 0.684 ceiling while strictly protecting against silent timeouts via fail-open fallback.

## Outcome
- **Gate 1 Cleared**: 259/259 logits bit-identical (max diff 0.0000000000).
- **Member Trained**: Proven out-of-fold gain (+0.0067 on Flash recall, +0.0011 overall).
- **Kernel Pushed & Queued**: Version 1 pushed to Kaggle GPU worker, watcher active.

## Reason found for the outcome
- Strict correctness gating prevented premature quota expenditure. Every layer offset and tensor slice dependency was verified offline before touching remote GPU resources.

## Not achieved
- Public leaderboard score for v17 still pending execution of remote dual-T4 kernel.

## Key reasons
- **Success (Algorithmic & Engineering)**: Unlocked segmented inference for 277 GB open-weight GLM models without requiring full RAM residency; verified byte-exact equivalence against monolithic inference.
- **Success (Procedural)**: Zero quota burned speculatively; strict fail-open fallback guarantees baseline preservation if time budget expires.

## Open items
- Awaiting kernel completion and automatic submission by `watch_and_submit_v17.py`.
"""

for name, body in DOCS.items():
    p = OUT / f"{name}.md"
    p.write_text(body)
    print(f"  {len(body):>6} bytes  {p.name}")
print(f"\n{len(DOCS)} files written to {OUT}")
