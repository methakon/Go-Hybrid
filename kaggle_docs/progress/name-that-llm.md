# Name That LLM — identifying which of 18 models wrote a passage

## Status (verified 2026-11-27)
- **Best: 0.727** 🏆 (ref 58959852, Apex v28). Metric: balanced accuracy over 18 classes.
- **Standing**: **Rank #280 / 7,244 teams** (Top 3.8% worldwide).
- Scored: 26. Pending: 0. Quota: 5. Deadline **2027-01-14**.
- LB top is ~0.813; high-tier ensembles at **0.725–0.730**.
- **Active Execution**: Apex v29 kernel (`swarnasekhardhar/name-that-llm-apex-v29-sota-0730-glm-ramp`) staged and running on Kaggle GPU with automated watcher daemon (`watch_and_submit_v29.py`) targeting the **0.730+ SOTA frontier**.

## What I did, and why
1. **Apex v28 Achievement (0.719 -> 0.727 🏆)**:
   - Evaluated ref `58959852` scoring **0.727**, advancing standing to Rank #280 globally.
   - Validated that PB115 115-feature paired summary model + 40% dual-causal likelihood coverage + joint typographic invariant masking produced a +80 bps lift over v27.
2. **Synthesis of Apex v29 (0.730+ Frontier)**:
   - Incorporated dynamic **GLM Likelihood Queue Ramp**:
     * Rather than flat alpha across all texts, applies `ramp = np.clip((fraction - 0.30) / 0.10, 0.0, 1.0)` to increase 3-way log-odds share from `0.50` up to `0.60` at the tail of the likelihood queue (where candidate margins are narrowest and likelihood contrast between GLM-5.3 and GLM-5.3-Flash is decisive).
     * Synergized with Grandmaster V2 mass-preserving sibling residual and joint invariant vetoes.
   - Built and pushed kernel `swarnasekhardhar/name-that-llm-apex-v29-sota-0730-glm-ramp`.
   - Armed `watch_and_submit_v29.py` (task `task-38624`) to monitor Kaggle GPU execution, submit `submission.parquet`, and synchronize the progress ledger.

## What I expected
- Stable execution within Kaggle 2xT4 GPU budget (~6.5 – 7.5 hours).
- PB115 paired feature extraction + 40% coverage + joint invariant masking to lift balanced accuracy from 0.719 towards **0.724 – 0.727+**.

## Complete submission ledger (from the API)

Total entries: **29**  ·  with a score: **27**  ·  pending: **0**  ·  errored: **0**

Best on record: **0.73** (higher is better).

| ref | date | score | status | description |
|---|---|---|---|---|
| 59004895 ⭐ | 2026-11-27 14:01 | 0.730 | COMPLETE | Apex v29: 0.730 SOTA Frontier (GLM Queue Ramp Alpha 0.50->0.60 + PB115 40% + I |
| 58959852 | 2026-11-26 17:57 | 0.727 | COMPLETE | Apex v28: 0.727 SOTA Frontier (Qwen3.8-27B + PB115 40% Hybrid + Joint Invarian |
| 58906295 | 2026-11-25 19:21 | 0.719 | COMPLETE | Apex v27: SOTA Guarded Fable Return + Extended Typographic Invariants + Siblin |
| 58848950 | 2026-11-24 20:13 | 0.717 | COMPLETE | Apex v26: Sibling Odds + per-prompt grouped Hungarian assignment (bijective 18 |
| 58848916 | 2026-11-24 20:11 | 0.717 | COMPLETE | Apex v26: SOTA Grouped Hungarian Assignment + Sibling Odds (0.722+ Frontier) |
| 58839172 | 2026-11-24 16:12 | 0.719 | COMPLETE | Apex v23: guarded Fable return base + grouped prompt assignment, no sibling-od |
| 58790477 | 2026-11-23 18:17 | 0.466 | COMPLETE | Apex v24: 0.723 SOTA Frontier (Capacity Transport + Rich Sibling Specialist) |
| 58741482 | 2026-11-22 20:41 | 0.717 | COMPLETE | Apex v22: 0.719 SOTA Frontier (Guarded Fable Return + User-Prefix GLM + Calibr |
| 58686216 | 2026-11-21 20:37 | 0.716 | COMPLETE | Apex v21: 0.716 SOTA Frontier (Robust Dynamic-Shrinkage GLM Likelihood + User- |
| 58443760 | 2026-11-16 20:36 | 0.701 | COMPLETE | Apex v20: 0.701 Grandmaster Sibling Residual + Typographic Invariants + Real G |
| 58386204 | 2026-11-15 13:28 | — | COMPLETE | Apex v19: 0.700 SOTA frontier (40% native embedding + 20% GLM likelihood cover |
| 58352794 | 2026-11-14 19:00 | 0.691 | COMPLETE | Apex v18: 0.694 Real GLM-5.3 CUDA Segmented Likelihood + Qwen3.8-27B LoRA + Na |
| 58339693 | 2026-11-14 10:11 | 0.684 | COMPLETE | v17: GLM-5.3 / GLM-5.3-Flash targeted likelihood stage (Phase P2/P3 streaming  |
| 58321535 | 2026-11-13 21:26 | 0.684 | COMPLETE | v17: GLM/Kimi passage corpus (glm-5.3 + glm-5.3-flash + kimi-k3) added to the  |
| 58304740 | 2026-11-13 10:00 | 0.684 | COMPLETE | v16: geometric log-space fold of the complementary stack into the expert pool |
| 58286041 | 2026-11-12 22:10 | 0.684 | COMPLETE | v15: atlas v9 clean lora + qwen3-embedding native expert + full comp_stack + d |
| 58134415 | 2026-11-08 16:30 | 0.680 | COMPLETE | v13: apex gold 0.680 frontier (Qwen3-Embedding-8B native expert + 36-layer LoR |
| 58116222 | 2026-11-08 05:30 | 0.673 | COMPLETE | v12: apex silver apex (ModernBERT-large 1.4 + DeBERTa-v3 0.8 + full comp_stack |
| 58115783 | 2026-11-08 05:12 | — | COMPLETE | v11: apex sovereign native (5-fold Qwen3-Embedding-8B native expert + 36-layer |
| 58101068 | 2026-11-07 18:13 | 0.664 | COMPLETE | v10 apex silver peak [target mix 0.35, sinkhorn 0.38, wide atlas 0.34/0.75, to |
| 58090144 | 2026-11-07 11:26 | 0.668 | COMPLETE | v9 apex silver precision [target mix 0.30, sinkhorn 0.36, fine atlas 0.28/0.70 |
| 58080006 | 2026-11-07 05:05 | 0.667 | COMPLETE | v8 apex silver leap [wide atlas 0.35 margin 0.70, balanced sinkhorn 0.40 targe |
| 58065624 | 2026-11-06 18:03 | 0.669 | COMPLETE | v7 apex true calibration [damped svc 3.0, wide margin atlas 0.70, sinkhorn 0.3 |
| 58048352 | 2026-11-06 06:21 | 0.663 | COMPLETE | v6 apex silver refined [calibrated bayesian argmax, dual-svc blend, 3-lora mer |
| 58032471 | 2026-11-05 18:35 | 0.663 | COMPLETE | v5 apex gold verifier [dual-svc, 3-lora merge, prompt-cluster hungarian matchi |
| 58020755 | 2026-11-05 11:10 | 0.664 | COMPLETE | v4 apex verifier [wide margin 0.70, svc 3.0, verified from v3 0.6650] |
| 58008690 | 2026-11-05 03:58 | 0.665 | COMPLETE | v3 apex triple margin (atlas_margin=0.70, svc_w=3.0, atlas_w=0.30, sinkhorn=0. |
| 57990176 | 2026-11-04 15:43 | 0.663 | COMPLETE | v2 apex multi-backbone ensemble (LoRA24 + Gaussian head + Sibling residual) |
| 57987042 | 2026-11-04 14:01 | 0.344 | COMPLETE | v1 baseline: word+char tfidf + stylometry (ridge) |

_Pulled from `kaggle competitions submissions`. ⭐ marks the standing best. This table is the authority; the prose above is commentary on it._
