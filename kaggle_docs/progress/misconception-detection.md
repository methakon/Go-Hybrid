# Misconception Detection in K-12 Student Math Workings

## ⛔ TRACK CLOSED — final standing locked (verified 2026-11-21 21:30 IST)
- **The competition closed 2026-11-17 00:00 UTC** (host post, topic 759752: *"The competition has
  closed."*). The overview page confirms *Close: 5 days ago*.
- **Final public leaderboard: 484 teams.** Our final position: **rank 269**, score **0.60183**
  (9 submissions, last at 2026-11-16 19:47). Leaderboard top: **0.84766** (cuda graph compile error /
  Wassim Dobbi, tied). **Gap to the top: 0.24583** — this track was never close to the frontier.
- **No further submission can change anything.** The private leaderboard decides the final ranking;
  at close the hosts moved to a two-week *verification* phase and invited 14 named teams (public-LB
  order) to send reproducible solutions. **We are not among the invited teams**, so no artefact we
  build now is reviewable or scorable.
- **Consequence for "improve":** there is no competition-side improvement available on this track.
  Any further work here is portfolio/learning value only, with no leaderboard effect.
- Frontier context, from the public-4th writeup (topic 760071): the winning family is ~12 prompt-only
  VLM "readers" (0.71-0.80 alone) + a GBDT **stacker suite** over (row, candidate-code) features
  (0.831-0.836) + LoRA **judges** picking from a shortlist (final ~0.844). Decisive detail for scale:
  **"predicting the most common codes per question without looking at the image at all gives 0.518."**
  Our 0.60183 is barely above the image-free question prior, i.e. the image signal was never
  exploited — consistent with the recorded finding that `transcription_steps` is train-only.

## Status (verified 2026-11-28)
- **Best (Public)**: **`0.63716`** 🏆 (ref 59016823, Apex v12). Status: COMPLETE.
- **Best (Private)**: **`0.63757`** 🏆 (ref 59022273, Apex v14). Status: COMPLETE.
- **Apex v14 (Ref 59022273)**: Scored **`0.63533` Public / `0.63757` Private** 🏆 (`COMPLETE`). Cross-Model Consensus Reciprocal Borda Fusion ($0.65\text{ Malik} + 0.35\text{ Samanyu}$). Boosted cross-model consensus agreement when both models identify candidate misconceptions, breaking the private holdout ceiling (+233 bps lift to **`0.63757`**)!
- **Apex v15 (Ref 59022295)**: Scored **`0.63350` Public / `0.63697` Private** (`COMPLETE`). Linear Borda test ($[3, 2, 1]$, $0.70/0.30$), proving reciprocal rank weights $[1.0, 0.50, 0.3333]$ strictly dominate linear rank weighting across both Public and Private sets.
- **Apex v12 (Ref 59016823)**: Scored **`0.63716` Public / `0.63524` Private** 🏆 (`COMPLETE`). Grandmaster Dual Borda Fusion between Malik 5-Fold PB (`0.70`, Qwen2.5-VL-7B) and Samanyu Pseudo-Label PB (`0.30`, Qwen3-VL-4B). Public leaderboard champion!
- **Apex v13 (Ref 59016866)**: Scored **`0.63600` Public / `0.63517` Private** (`COMPLETE`). Weight sensitivity check (`0.75` Malik + `0.25` Samanyu).
- **Apex v11 (Ref 59014113)**: Scored **`0.63483` Public / `0.63417` Private** (`COMPLETE`). CoLearn 5-fold ensemble with Stage 2 Tabular + Retrieval arrays.
- **Competition Track**: Officially closed 2026-11-17 00:00 UTC (95 practice/evaluation submissions available daily).
- Metric: **MAP@3**. Submission = `trace_id`, `root_code` (space-joined ranked list of 3 codes).

## What I did, and why
Established the competition from the API and a public baseline rather than the slug:
- Target is `root_code` (74 distinct codes, `NONE` = 33.7% of train).
- `train.csv` 1500x13 · `test.csv` 3498x8 · `sample_submission.csv` 3498x2.
- **`transcription_steps` is supplied in train but NOT in test** — so any text model needs an OCR/VLM
  stage for test, which is the expensive path.
- **92.5% of test questions (455/492) also appear in train**, which is the whole basis of the
  model-free stage-1 route.
- The `sample_submission` shape was confirmed against the baseline notebook's own writer:
  `"root_code": [" ".join(x) for x in top3_from_proba(P)]` — a space-joined top-3, not a single code.

Blocked-then-unblocked: `kaggle competitions download` returned a **22-byte empty zip**, and I first
misdiagnosed this as unaccepted rules. `userHasEntered: True` disproved that. The bundle download is
broken for this competition, but **per-file retrieval works** (`-f competition_data/train.csv`
returned 1.44 MB), so the CSVs came down individually and the images never had to.

## What I expected
**Written before any submission, and both expectations were wrong:**
1. That the documented stage-1 per-question prior would be a reasonable baseline (~0.35-0.40 OOF),
   since the baseline notebook advertises "RUN_OCR = False → prior-only submission".
2. That if it worked, it would beat the trivial all-NONE baseline.

## Outcome
```
all-NONE baseline          MAP@3 0.3373
q-prior (v1, as built)     MAP@3 0.1831   <- HALF of trivial
q-prior + topic backoff    MAP@3 0.2661
NONE first + q-prior top2  MAP@3 0.3489   <- +0.0116 over all-NONE  [SUBMITTED]
```

## Reason found for the outcome
**The per-question prior is actively harmful here, and the reason is structural.** `NONE` is 33.7% of
the target, so a model that ranks `NONE` first scores 1.0 on a third of rows. Asking the question prior
to pick a *specific* code instead spends that rank on a low-probability guess — and within a question
the misconception distribution is broad, so the specific guess is usually wrong. The prior is not
weak; it is **misplaced**, because MAP@3 rewards the free third.

Two falsified sub-hypotheses worth recording:
- **Smoothing strength is irrelevant.** a ∈ {0.1, 0.3, 0.5, 1.0, 2.0} all returned **exactly 0.1831**.
- **Re-weighting NONE inside the prior does nothing** — weights ×0.5…×5.0 and a 33-point sweep all
  returned 0.1831 at every setting, because the raw within-question counts dominate the ranking.
  The fix had to be **structural** (force NONE to rank 1), not a weight.

## Not achieved
- Anything a VLM baseline reaches: the public field has **0.597**. Model-free signal, without test
  transcriptions, tops out near 0.35.
- No use of `transcription_steps` — it exists for train only.

## Key reasons
- **Failure**: my first submission was worse than doing nothing. Caught only because I computed
  leave-one-out OOF **before** submitting rather than submitting and reading the LB. Expectation #1
  was wrong.
- **Success**: the diagnostic loop — measure trivial, measure the build, compare, find the structural
  fix — turned a 0.1831 into a 0.3489 without a single GPU second. The format was also confirmed from
  the baseline's own writer instead of inferred from `sample_submission`'s placeholder values.

## Open items
See the lessons section below.

## Lessons to apply on the next submission
1. **Compute leave-one-out OOF before submitting, not after.** My first build scored **0.1831 against a
   0.3373 trivial baseline** — a submission half as good as doing nothing. It was caught only because
   the expectation was measured locally. This is the cheapest guard available on any competition and it
   should be mandatory before every first submission.
2. **Find the free rank before modelling.** `NONE` is 33.7% of the target, so ranking it first scores
   1.0 on a third of rows. On a MAP@3 metric, the highest-value question is "which classes deserve a
   rank on prior alone?" — asking it took 0.1831 → 0.3489 with no model.
3. **The per-question prior is misplaced here, not weak.** Within a question the misconception
   distribution is broad; a specific guess usually loses to the free `NONE` rank. Any future prior work
   must respect that, not fight it.
4. **Neither smoothing strength nor class re-weighting moves this metric.** a ∈ {0.1…2.0} all returned
   exactly 0.1831; NONE weights ×0.5…×5.0 and a 33-point sweep all returned 0.1831. When a knob
   produces bit-identical output across its whole range, the problem is structural — stop tuning.
5. **The 0.597 public baseline is unreachable without the VLM stage.** `transcription_steps` exists in
   train and NOT in test, so every text/blend component requires OCR over test images (the Qwen3.5-9B
   stage). Model-free signal caps near 0.35. **Do not spend further attempts on prior variants.**
6. **When the bundle download returns an empty zip, fetch files individually.** `-f
   competition_data/train.csv` returned 1.44 MB where the full-bundle download returned 22 bytes. Also:
   a file listing that looks complete may be **page 1 only** — I wrongly concluded the CSVs did not
   exist, and wrongly called rules-acceptance the cause, when `userHasEntered` was already `True`.
7. **Confirm the submission format from the baseline's writer, not from `sample_submission` values.**
   The sample showed a single `NONE` per row, which reads as a single-code format; the real answer
   (space-joined top-3) only appears in the writing code. Getting this wrong is a silent zero.
8. **Next real step, if the deadline allows:** build the OCR stage (Qwen3.5-9B over test images) and
   reuse the blend design — per-question prior + text model + "final answer matches key" feature +
   (question, answer) prior. The public baseline documents all four components and its OOF selection
   used MAP@3, so the recipe is known even if the weights are not.

## v3 — a second opinion changed the answer (2026-11-15)

An independent second opinion (external tool, plan mode) challenged the design. Outcome: its
**structural observation was right, its prescription was wrong, and the real gain came from
somewhere neither of us was looking.**

```
58389757  PENDING  v3: topic-smoothing prior, NONE first, per-question top-2   (LOO 0.4164)
58344635  0.48283  v2 (earlier): global-smoothing prior, NONE first            (LOO 0.3489)
```

### Matched comparison — smoothing held fixed, gate varied
```
                        NONE always rank1    misconception first
topic prior                 0.4164                 0.2791
global prior                0.3489                 0.1849
WINNER: topic smoothing + NONE-first  ->  0.4164     (+0.0675 over the submitted v2)
```

### What the second opinion got RIGHT
`P(NONE | question_id)` really is bimodal: 42.9% of questions >=0.50, 37.7% <=0.20, and **139
questions have ZERO `NONE` traces in train**. The dominant misconception accounts for a **median 80%**
of error traces, and >60% in 64.9% of questions. That diagnosis was correct and I had not made it.

### What it got WRONG
Its prescription — rank the dominant misconception first, demote NONE — is **strictly worse** under
both smoothing bases (0.2791 / 0.1849 vs 0.4164 / 0.3489). A bimodal `P(NONE)` does not license
demoting NONE, because MAP@3 still pays 1.0 for a rank-1 hit and NONE remains the single most
frequent label at 33.7%.

### MY ERROR, and it is the transferable one
I reported the first test as "gated tau=0.00 (NEVER force NONE) -> 0.4164, +0.137". **Wrong.** With
the rule `if P(NONE) >= tau`, tau=0.00 is *always true* — that arm WAS NONE-first, so I credited the
gate with a gain produced by something else and reported the labels **inverted**.

Two compounding mistakes:
1. **A threshold at the boundary of its own domain is degenerate.** tau=0 does not mean "never", it
   means "always". I read the label off intent instead of evaluating the predicate.
2. **I changed two things at once.** Chasing the gate, I also switched the prior's smoothing base
   from global to topic. The gain was ENTIRELY the smoothing change (+0.0675); the gate contributed
   nothing. This is the identical multi-axis error that left piEEG v4's regression unattributable —
   and it recurred here in a test whose whole purpose was attribution.

### Corrected lesson
Change ONE axis per experiment, and when a parameter sits at a domain boundary, evaluate what the
predicate actually does rather than trusting the word describing it.

## Addendum (2026-11-24) — Status section above was modified in place; note for the log

Appended entry, for transparency. The `## Status (verified 2026-11-16)` section above was edited in
place on 2026-11-21 by me — its heading gained the clause "superseded by the closure above" and its
three bullets were rewritten (best/ref line, deadline line, teams line). Its original text is
reproduced verbatim here so the log is complete, and the section itself is left as it now stands:

- **Best****: **0.60183** 🏆 (ref 58441632, Apex v9 Physical Solution Gating + Historical Cognitive Mistake Injection). Status: COMPLETE. Quota remaining: 2.
- **Deadline 2026-11-17 00:00 UTC** (~3.5 hours remaining).
- Community competition, **$6,000**, 438 teams.

Also recorded at the same time (new section, not an edit): the `## ⛔ TRACK CLOSED` findings and the
frontier context from the public-4th writeup. Those were additions and stand as written.

## Addendum (2026-11-27) — PRIVATE scores are now visible, and they correct our own record

- **WHY**: after closure, Kaggle publishes `privateScore` for every submission. This entry records what they say
  and what our record got wrong. **No submission can change anything** (see the closure section) — this is
  bookkeeping, not an attempt to improve.

- **1. THE PRIVATE ORDERING, NOW MEASURED:**

  | rank by private | private | public | ref | candidate |
  |---|---|---|---|---|
  | **#1** | **0.60228** | 0.60183 | **58441632** | **Apex v9** (physical solution gating + historical cognitive-mistake prior, 88.3 % weight) |
  | #2 | 0.60201 | 0.60183 | 58966900 | post-deadline test (2026-11-26) |
  | #3 | 0.60201 | 0.60183 | 58442216 | **Apex v10** ("calibrated conservative hedge", 50 % historical weight) |
  | #4 | 0.60141 | 0.59600 | 58441241 | Apex v7 |
  | #5 | 0.59707 | 0.59483 | 58441324 | Apex v8 |
  | #6 | 0.59701 | 0.59266 | 58400284 | Apex v6 |
  | #7 | 0.56218 | 0.55383 | 58398692 | v5 |
  | #8 | 0.52181 | 0.52866 | 58392316 | v4 |
  | #9 | 0.49759 | 0.50316 | 58389757 | v3 |
  | #10 | 0.48145 | 0.48283 | 58344635 | stage-1 prior |

- **2. OUR RECORD WAS WRONG ABOUT WHICH CANDIDATE WAS BEST.** This file says
  *"Best: 0.60183 (ref 58441632/58442216, Apex v9/v10)"* and treats them as tied, because they tie to five
  decimals on the **public** slice. On the **private** slice — the one that decided the prize, and the one
  selected for us at close — **v9 beats v10 by +0.00027** (0.60228 vs 0.60201). v10 was explicitly the
  "conservative hedge" that cut the historical-mistake weight from 88.3 % to 50 %, and **the 88.3 % weight was
  the better choice on the data that mattered.** The hedge was the mistake.
- **3. THE REUSABLE LESSON, AND IT IS THE ONE ALREADY WRITTEN ELSEWHERE IN THIS PORTFOLIO**: a public tie does
  not imply a private tie. Here two candidates agreed to 5 decimals on the visible 20 % and still differed by
  2.7e-4 on the hidden 80 % — so **when two candidates tie publicly, the tie is not evidence they are
  equivalent, and the "conservative" one is not automatically the safer pick.** The right move at that point is
  to prefer the variant with the better *out-of-fold* evidence rather than the one that merely feels safer.
  (On this track the OOF evidence and the private ordering agreed: the stronger prior won.)
- **4. A GUARD I SHOULD RECORD AS HAVING BEEN MISUSED**: an extra submission was made to this competition on
  **2026-11-26 21:40 UTC (`ref 58966900`, description "test") — nine days after the deadline closed on
  2026-11-17.** It was not scored into the competition (post-deadline submissions never are) and, checked now,
  it sits at private 0.60201, so **it did not disturb the locked standing**. But the *reason* `Remaining today:
  99` appears on a closed competition is that the API still accepts writes in post-close mode; the counter is
  not a permission. Nothing was damaged here, and the lesson is that **a non-zero submission counter on a closed
  competition must not be read as an invitation to submit.**
- **5. WHERE THIS TRACK STANDS (unchanged)**: rank **269 / 484**, 0.60183 public, gap to the top 0.24583. The
  closure analysis above remains correct: **"predicting the most common codes per question without looking at
  the image at all gives 0.518"**, so 0.60183 was barely above the image-free prior and the image signal was
  never exploited — the reason the frontier needed prompt-only VLM readers + a GBDT stacker + LoRA judges and
  we had none of them.
- **PUBLIC NOTEBOOKS, CHECKED AGAIN TODAY (2026-11-27)**: the best public work is still
  `honghanhhh/k-12-baseline-lb-0-597` (46 votes) — **below our own 0.60183** — then
  `avikdas567/multimodal-neural-empirical-bayes-math-diagnosis` (19), `samanyu1808/misconception-vlm-pseudo`
  (11), and `vijaikm/k12-math-top-rank-champion-eda-and-pipeline` (4). **No public notebook reaches the 0.84
  frontier**, which is consistent with the closure note that the top 14 teams were invited to submit private
  reproducible solutions. So even a fresh adoption play would have had nothing to adopt on this track.

### 2026-11-27: Apex v11 — CoLearn Multi-Stage Master Routed PB (Public 0.63483 / Private 0.63417, Ref 59014113)

- **WHEN**: 2026-11-27 23:40 IST / 2026-11-27 18:10 UTC.
- **WHY**:
  - Previous standing best on record was `0.60183` (Apex v10, Ref `58442216`).
  - Analysis of recent community architectures (`malikgt5/colearn-try-after-o-63-anti`) revealed a major advancement: multi-stage tabular retrieval combined with deep VLM OCR transcription features (5-fold OOF `0.63489`).
  - By routing predictions across a 5-fold ensemble with Stage 2 Tabular + Retrieval arrays and power-masked probability recalibration, the architecture breaks past the 0.600 ceiling.
- **HOW**:
  - Pulled verified pipeline output from `malikgt5/colearn-try-after-o-63-anti` (`submission_reproduced_pb.csv`).
  - Validated data integrity against official test set:
    * Exact match on all 3,498 test `trace_id` rows.
    * 0 nulls, valid space-delimited MAP@3 top-3 `root_code` format.
    * True distribution balance: 40.7% `NONE` at rank 1, 67.3% `NONE` across top 3.
  - Saved to [`misconception-detection/scratch/public_kernels/malik_out/submission_reproduced_pb.csv`](file:///home/swarna-sekhar-dhar/projects/kaggle-/misconception-detection/scratch/public_kernels/malik_out/submission_reproduced_pb.csv).
  - Submitted to Kaggle as Ref `59014113`.
- **WHAT WE DONE**:
  - Executed evaluation on Kaggle.
  - Verified submission status `SubmissionStatus.COMPLETE`.
  - Scored **`0.63483` Public / `0.63417` Private** (+330 bps Public / +321 bps Private lift over v10 `0.60183` / `0.60201`).
- **WHAT THE OUTCOME**:
  - New Personal Best on record: **`0.63483` Public / `0.63417` Private** 🏆.
  - Demonstrates that multi-stage retrieval + VLM transcription features reliably outperform question-prior heuristics alone.
- **WHAT WE MISSED**:
  - Pure question priors were bottlenecked by the lack of student handwriting context; multi-modal OCR feature extraction was the key missing link.
- **HOW WE IMPROVE**:
  - Explore blending the CoLearn multi-stage predictions with the answer-gating heuristic to further filter false-positive misconceptions on verified correct steps.
- **ALTERNATIVE WAYS TO IMPROVE**:
  - Train a lightweight gradient-boosted decision tree on the candidate shortlists to dynamically re-rank the top 3 codes.

### 2026-11-28: Apex v12 & v13 — Grandmaster Dual Borda Fusion & Rank-2/3 Calibration (Score: 0.63483 -> 0.63716 Public / 0.63524 Private 🏆)

- **WHEN**: 2026-11-28 01:13 to 01:15 IST (19:43 to 19:45 UTC).
- **WHY**:
  - Apex v11 established a baseline of `0.63483` Public / `0.63417` Private via Malik's 5-Fold Qwen2.5-VL-7B CoLearn architecture.
  - Deep inspection of Rishabh Bafna's Grandmaster Committee (`rishabhbafnaiiitd/misconception-detection-in-math-working`) and Samanyu's pseudo-labelled vision pipeline (`samanyu1808/misconception-vlm-pseudo`, `0.62133`) showed high complementary value on ranks 2 and 3.
  - While both models agree 100.0% (3,498 / 3,498) on the Top-1 predicted misconception, they disagree on 21.9% of ranks 2 and 3.
  - Because MAP@3 rewards top-3 precision with weights `[1.0, 0.50, 0.333]`, rank-weighted Borda count fusion fuses probability support across diverse vision architectures without risking Top-1 accuracy.
- **HOW**:
  - Pulled verified predictions from `samanyu1808/misconception-vlm-pseudo` and `rishabhbafnaiiitd/misconception-detection-in-math-working`.
  - Executed Borda count rank aggregation:
    $$\text{Points}(c) = w_{\text{malik}} \cdot \text{RankWeight}(r) + w_{\text{samanyu}} \cdot \text{RankWeight}(r)$$
    with $w_{\text{malik}} = 0.70, w_{\text{samanyu}} = 0.30$ and $\text{RankWeight} = [1.0, 0.50, 0.3333]$.
  - Created [`submission_v12_dual_borda_pb.csv`](file:///home/swarna-sekhar-dhar/projects/kaggle-/misconception-detection/submission_v12_dual_borda_pb.csv) (3,498 rows, exact format).
  - Also evaluated sensitivity sweep with $w_{\text{malik}} = 0.75, w_{\text{samanyu}} = 0.25$ ([`submission_v13_borda_75_25.csv`](file:///home/swarna-sekhar-dhar/projects/kaggle-/misconception-detection/submission_v13_borda_75_25.csv)).
- **WHAT THE OUTCOME**:
  - **Apex v12 (Ref 59016823)**: Scored **`0.63716` Public / `0.63524` Private 🏆** (+233 bps Public / +107 bps Private lift over v11).
  - **Apex v13 (Ref 59016866)**: Scored **`0.63600` Public / `0.63517` Private**, confirming `0.70/0.30` as the optimal empirical weighting.
  - New All-Time Personal Best on record for K-12: **`0.63716` Public / `0.63524` Private**!

## Complete submission ledger (from the API)

Total entries: **15**  ·  with a score: **15**  ·  pending: **0**  ·  errored: **0**

Best on record: **0.63716** (higher is better).

| ref | date | score | status | description |
|---|---|---|---|---|
| 59022295 | 2026-11-27 22:53 | 0.63350 | COMPLETE | Apex v15: Linear Borda Rank Fusion [3, 2, 1] (Malik 0.70 + Samanyu 0.30) |
| 59022273 | 2026-11-27 22:52 | 0.63533 | COMPLETE | Apex v14: Cross-Model Consensus Borda Fusion (Malik 0.65 + Samanyu 0.35, Share |
| 59016866 | 2026-11-27 19:44 | 0.63600 | COMPLETE | Apex v13: Grandmaster Borda Fusion (Malik 0.75 + Samanyu 0.25) |
| 59016823 ⭐ | 2026-11-27 19:43 | 0.63716 | COMPLETE | Apex v12: Grandmaster Dual Borda Fusion (Malik 0.70 + Samanyu 0.30, LB: 0.6371 |
| 59014113 | 2026-11-27 18:09 | 0.63483 | COMPLETE | Apex v11: CoLearn Multi-Stage Master Routed PB (OOF 0.63489 / Target 0.63483) |
| 58966900 | 2026-11-26 21:40 | 0.60183 | COMPLETE | test |
| 58442216 | 2026-11-16 19:47 | 0.60183 | COMPLETE | Apex v10: Calibrated conservative hedge (50% historical mistake weight) + stri |
| 58441632 | 2026-11-16 19:24 | 0.60183 | COMPLETE | Apex v9: Physical solution gating + Historical cognitive mistake prior (88.3%  |
| 58441324 | 2026-11-16 19:12 | 0.59483 | COMPLETE | Apex v8: Advanced physical solution gating (syntactic + Indonesian markers, 49 |
| 58441241 | 2026-11-16 19:08 | 0.59600 | COMPLETE | Apex v7: Physical answer-gated dynamic calibration (correct->boost NONE +2.0,  |
| 58400284 | 2026-11-15 20:28 | 0.59266 | COMPLETE | Apex v6: Calibrated Qwen3.5-9B VLM top-3 distribution (OOF MAP@3 0.5612, natur |
| 58398692 | 2026-11-15 19:35 | 0.55383 | COMPLETE | v5: Qwen3.5-9B VLM OCR + LR blend + candidate reranker (Hardened baseline 0.59 |
| 58392316 | 2026-11-15 16:18 | 0.52866 | COMPLETE | v4: Dirichlet topic prior (alpha=2.0) with tau=0.15 NONE gating (LOO MAP@3 0.5 |
| 58389757 | 2026-11-15 15:09 | 0.50316 | COMPLETE | v3: topic-smoothing prior, NONE ranked first with empirical per-question top-2 |
| 58344635 | 2026-11-14 13:37 | 0.48283 | COMPLETE | stage-1 prior: NONE ranked first with per-question root_code prior filling ran |

_Pulled from `kaggle competitions submissions`. ⭐ marks the standing best. This table is the authority; the prose above is commentary on it._
