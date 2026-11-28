# Review: completed-status competitions and whether anything remained to submit

Date: 2026-11-13 (03:00–04:00 IST). Scope: every entered competition whose latest
submission status was `COMPLETE`. Question asked: for each, is there an unsubmitted
candidate that can beat the score already on the leaderboard?

Method: the local record was read first (`docs/AUTONOMOUS_OPERATIONS_LEDGER.md` plus each
competition's `PLAN.md`, `SUBMISSION_LOG.md`, run logs), then every claim was re-checked
against live Kaggle — `competitions submissions --csv` for scored refs, `submission-limits`
for quota, `kernels list --mine --sort-by dateRun` for kernel activity, and `kernels output`
for what a run actually produced. A local artefact counts as a candidate only if it
post-dates the last scored ref and differs from it.

## 1. Live state of each completed-status competition

| Competition | Last scored ref | Score | Newest local artefact | Unsubmitted candidate? |
| :--- | :--- | :--- | :--- | :--- |
| playground-series-s6e11 | 58281450 (11-12 18:18) | 0.95354 | 11-09 19:38 log | no — artefacts predate the ref |
| google-verifiable-quantum-circuit-compilation | 58281043 (11-12 18:01) | 24.30299 (best 25.14772, ref 58134106) | 11-08 17:52 `output/apex_v10/submission.zip` | no |
| name-that-llm | 58134415 (11-08 16:30) | 0.680 | kernel v15 run 11-12 18:08, never dispatched | **yes — v15** |
| enveda-CASMI26 | 58140933 (11-08 21:06) | 0.481 | kernel v5 run 11-09 18:04, ended in ERROR | **yes, after repair — v5** |
| filament-segmentation-2026 | 58139927 (11-08 20:09) | 0.38 (best 0.39, ref 58137559) | 11-08 19:23 `output/apex_v4.../submission.csv` | no — at ceiling, see §3 |
| vr-calibration-free-emg-challenge-pieeg | 58141841 (11-08 22:01) | 0.64032 | kernel v3 run 11-12 18:12, no export | **yes, after repair — v3** |
| ieee-bigdata-cup-2026 (CarbonGlobe) | 58142212 (11-08 22:21) | 0.088 (best 0.086) | 11-08 22:21 `output/apex_v1_2.../submission.csv` | no — v3 kernel ERRORED |

Six of seven had nothing newer than what was already scored. The newer versions existed,
but they had been built and dispatched from inside kernels, so no local file remained.

## 2. Stranded candidates found in kernel outputs

A run that completes is not a run that was submitted. Comparing each kernel's
`lastRunTime` against its competition's last submission date exposed three gaps:

1. **name-that-llm v15** (`name-that-llm-apex-v15-sota-0-684`, ran 11-12 18:08, COMPLETE,
   never dispatched). One committed version only. Output is a 3-row fast-commit parquet,
   which is expected: the kernel is dual-mode and the scoring rerun re-executes the full
   pipeline. **Dispatched: ref 58286041, PENDING.**
2. **enveda v5** (`enveda-casmi-v5-mass-prior`, ran 11-09 18:04, ERROR). The error was
   `ValueError: No kernel name found in notebook and no override provided` against a
   241-byte notebook: the kernel's latest version was a deactivation stub, not the
   pipeline. The stored notebooks are valid and carry kernelspec, so the repair is to
   re-push the real notebook. **Re-pushed as version 3 → COMPLETE, 400-row
   `molecule_id,smiles` output → dispatched: ref 58286191, PENDING.**
3. **pieEG v3** (`vr-emg-apex-v3-multiscale-quad`, ran 11-12 18:12, COMPLETE). The run
   decoded every evaluation action — the log ends `Successfully decoded all 348 evaluation
   actions (Total Anchored: 4)` — but the output contains only `v4_probs.npz`, `aura_cache/`
   and the log. The generated notebook has **no `to_csv` call anywhere**, so the kernel
   could never write a submission. **Repaired by appending an export cell that writes
   `submission.csv` in the sample's `action_id` order and asserts row count, non-null
   gestures and file existence; pushed as version 2 → RUNNING.**

`name-that-llm-apex-v14-atlas` also ran after its competition's last submission, but its
latest version executed a deactivation stub (the log ends `OFF`), so it holds no candidate.

## 3. Where no improvement is available

**filament-segmentation-2026.** The archived assets allow zero-GPU re-filtering
(`output/apex_v5_calibrated/solar_test_prob_maps_u8.npz`, 180 x 2048 x 2048, plus
`data/unet_weights/oof_keep_rule_grid.csv`, 33,880 rules). The v5 run log closes the
question: the grid has already been searched, and the rule that maximises the
calibration-adjusted score is `0.3946` (t_lo 0.35, t_hi 0.995, area 0, mean 0.85) — the same
rule family already scored. Displayed scores truncate to two decimals, so `0.3946` shows as
`0.39`; crossing to `0.40` needs `>= 0.3950`, which no rule in the grid reaches. The
OOF-optimal rule (0.4523) maps to the same displayed score. Nothing here is submittable for
a better result.

**quantum circuit compilation.** The peak is v9 (`58134106`) at `25.14772`. Later versions
were dispatched and moved the wrong way: v10 `25.14770`, v11 `23.93021`, v13 `24.30299`.
The v13 regression is explained in its own receipt — the `invsqrt` component was swapped to
`6c6a734d` (22.126x) from the `1c5b1ee2` conditional-uncompute build that produced the
peak, and the predicted frontier was recorded as a local geometric mean (24.277) below the
standing best. No unsubmitted artefact exists: the v12 kernel's output is empty, and the
newest local zip is v10, already scored. Re-submitting a component combination that has
already been measured cannot improve on `25.14772`.

**playground-series-s6e11.** The forensic audit already in the project explains the plateau:
v13-v16 and v20-v23 are arithmetic re-weightings of the same three base runs, which share a
`0.99850` rank correlation, on a split with about 1,000 positives — too little independent
variance for a fifth-decimal move, and external test-only signals add label noise. The best
scored entry (0.95354) is also the newest run, so there is nothing left to send.

**CarbonGlobe (IEEE BigData Cup).** The v3 kernel ERRORED (the `IndexError` recorded in
`carbonglobe/PLAN.md`), so no candidate was produced. The remaining fix is a re-push, and the
competition carries no cash award (Kudos), so it is not a priority.

## 4. Actions dispatched this session

| Competition | Ref | Mechanism | Message |
| :--- | :--- | :--- | :--- |
| name-that-llm | 58286041 | kernel version 1 | v15: atlas v9 clean lora + qwen3-embedding native expert + full comp_stack + dual-svc 36-layer readout |
| enveda-CASMI26 | 58286191 | kernel version 3 | v5: mass prior refit + lotus botanical enrichment (V8=MASS, w_mid=0.75) |
| pieEG | pending run | kernel version 2 → file upload | export cell added to the v3 pipeline |

Quota consumed: name-that-llm 1 of 5, enveda 1 of 5, pieEG 0 of 5 (the run is still going).

### Closing note: pushing a kernel is not a submission

A `kernels push` creates a version and consumes no submission slot; only
`competitions submit` does. Two kernels were re-pushed purely to repair them, which is
why the per-competition quota figures did not move for those:

- `enveda-casmi-v5-mass-prior` → version 3 (repaired; then submitted as ref 58286191).
- `carbonglobe-apex-v3-multi-seed-damping` → version 5 (see below).
- `vr-emg-apex-v3-multiscale-quad` → version 2 (export added; upload handled once the run ends).

## 5. Open items

- Score both PENDING refs and compare against the standing best (name-that-llm 0.680,
  enveda 0.481). A lower score is itself the diagnostic: for name-that-llm the audit history
  shows regressions came from disabling the complementary stack or over-flattening the prior,
  and for enveda from re-enabling the same-formula isomer reranker on out-of-distribution
  stereoisomers.
- pieEG: pull `submission.csv` when the run completes, verify 348 rows and the
  `action_id,gesture` header against `sample_submission.csv`, then upload.
- CarbonGlobe v3: **not recoverable from local assets.** The stored
  `carbonglobe-apex-v3-multi-seed-damping.ipynb` is truncated: it builds the quintet model
  portfolio and then ends mid-inference at a 296-character fragment that accumulates into a
  `d` array which no earlier cell ever initialises. The prediction-assembly cell, the
  `{scenario}_{site}_{age}` id map and the inverse transform are all absent, so the notebook
  cannot produce a `id,height,agb` file. Completing it would mean rewriting the whole
  inference tail with no validation signal, on a competition that pays no cash; the standing
  entry remains v2 at 0.088 (ref 58142212). The re-push (version 5) is therefore expected to
  end in ERROR and costs nothing.
- Both the older ERRORED v3 runs (CarbonGlobe, enveda v5) traced to the same cause: the
  kernel's *latest version* was a deactivation stub, whose run fails with
  `No kernel name found in notebook and no override provided`. That message reads like a
  missing `kernelspec`, and the stored notebooks were valid all along — the repair is to
  re-push the real notebook, not to edit metadata.
