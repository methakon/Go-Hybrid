# GEMMA_DIAGNOSTIC_001 — why three COMPLETE Gemma submissions produced no scores

**Date:** 2026-11-14 · **Mode:** READ-ONLY · **Quota consumed:** 0
**Competition:** gemma-4-developer-agent ($75,000, deadline 2026-12-02, entry/merger 2026-11-25)

**Conclusion: INCONCLUSIVE.** Root cause not established. The existing three submissions are
definitively **NOT_RECOVERABLE**. The failure signature is identical across all three.

---

## 1. Corrections to the premise

The instruction described **four** COMPLETE submissions. There are **three**. Kaggle's own limit
endpoint reports `Lifetime submissions: 3`, and the submissions endpoint returns three rows. This
matters because a fourth entry was being treated as evidence of an unexplained pattern; in fact the
count was wrong in my own notes as well as the brief.

## 2. The submissions (all fields, as Kaggle returns them)

| ref | date | fileName | status | publicScore | privateScore |
|---|---|---|---|---|---|
| 56744472 | 2026-10-01 05:37:19 | submission.zip | COMPLETE | *(empty)* | *(empty)* |
| 57800316 | 2026-10-30 09:05:51 | submission.zip | COMPLETE | *(empty)* | *(empty)* |
| 58285516 | 2026-11-12 21:40:23 | submission.zip | COMPLETE | *(empty)* | *(empty)* |

**`COMPLETE` here is not a score.** Both score fields are empty, not zero. Empty is materially
different from `0.00`: a zero would mean the evaluation ran and resolved no issues; empty means no
evaluation result was recorded at all.

Quota: **3 of 3 lifetime used, 1 remaining today**, none consumed by this diagnostic.

## 3. Confirmed findings

**The leaderboard works, and it works around my dates.** This is the finding that rules out a whole
class of explanations:

```
Yurnero                     0.29   2026-10-29
Yike Xu                     0.24   2026-11-12
MUHAMMED IDRIS BIN YACOOB   0.24   2026-11-07
tammam alasha               0.24   2026-11-13
Pinar Aksoy                 0.24   2026-11-13
...large cluster at 0.24
```

Other teams are scored on dates bracketing all three of my submissions (2026-10-01 → 2026-11-12).
Scoring is not stalled, queued or broken. **The zero-score outcome is specific to my submissions.**

**Two Gemma kernels exist, and they bracket submissions 1 and 2:**

```
swarnasekhardhar/gemma-4-agent-smoke-test        last run 2026-10-01 11:15:41   COMPLETE
swarnasekhardhar/gemma-agent-contract-check-oct30 last run 2026-10-30 09:01:15   COMPLETE
```

No kernel corresponds to submission 3 (2026-11-12).

**The competition ships an official validation harness, and it passed locally:**

```
adk-submission 0.2.13   wheel sha256 f156f0bd84580ccb9334726d114d7a5481f16d3a6e2887cc4d276ced0ef8d99d
smoke test:  "PASS compile_submission -> LlmAgent"
             "SUBMISSION COMPILES. Layout, schema, tool names and generation config are all valid."
contract:    6/6 negative controls fired correctly — SubmissionValidationError, ToolNotFoundError,
             ValueError, PathTraversalError ("!include path escapes submission directory")
```

The contract-check exceptions are **expected controls**, not production failures. Read carelessly,
that log looks like the bug; it isn't.

**The competition is structured as a code competition** — its data mounts at
`/kaggle/input/competitions/gemma-4-developer-agent/` with a `sample_submission` directory.
Notably, `kaggle competitions list -c gemma-4-developer-agent` returns **no row**: unlike every other
competition I work on, this one is absent from the CLI's listable set.

**Local artefacts are paper-track material.** `~/projects/kaggle-/gemma-4-developer-agent-paper/`
contains writeup packages, and the separate paper track's deadline was **2026-11-12 — the same date
as submission 3**.

## 4. Hypotheses (explicitly separated from findings)

| id | confidence | statement | assessment |
|---|---|---|---|
| H1 | **leading** | Submissions were made through a route the evaluator does not score. A file upload is accepted (COMPLETE) but never evaluated, giving empty rather than zero. | Consistent with all three sharing `fileName=submission.zip`. Against: a file submission to a code competition is normally rejected outright, yet these were accepted. The competition's submission-route spec was not reachable via the CLI, so this remains untested. |
| H2 | plausible | The bundle's structure did not match the evaluator's expected entrypoint, so evaluation could not start. | Local compile validation does not prove the evaluator's runner accepts the bundle. Two archives of very different size exist (175,156 B and 2,416 B). Untested. |
| H3 | weak | Submission 3 is a paper-track artefact sent to the main track. | Date coincidence only. Its description is an agent-bundle description, and it cannot explain submissions 1–2, which predate the paper deadline by weeks. |
| H4 | **rejected** | Evaluation is merely queued. | Six weeks passed between submissions 1 and 3 while other teams were scored on dates bracketing all three. Queueing cannot explain this. |

## 5. Shared failure signature

**Yes — identical across all three.** `fileName=submission.zip`, `status=COMPLETE`, both score
fields empty. Three different agent configurations (declarative ADK agent; 31B single-agent
baseline; contract-verified 31B retry) over six weeks produced the *same* signature, and at least one
of them passed the official harness locally.

That points the failure at the **submission/evaluation boundary**, not at the agent code. If the
agents themselves were broken, the signature would vary — a crashed agent, a timeout, and a schema
error would look different.

## 6. Recoverability

- **Existing submissions: NOT_RECOVERABLE.** Kaggle provides no re-evaluation path. 56744472,
  57800316 and 58285516 cannot be re-scored, re-run or amended. The only route to a scored entry is
  a new submission.
- **A future submission's fix is locally testable.** The official `adk-submission 0.2.13` harness is
  available and already reproduced here (smoke test PASS, contract check 6/6). A corrected submission
  can be validated end-to-end **off-quota** before any quota is spent.

## 7. The one check that would settle it

Establish the competition's **required submission route** — notebook-under-harness versus uploaded
bundle — from its own rules or submission-format specification. That single fact separates H1 from
H2 and moves this from INCONCLUSIVE to a definite cause. It was not obtainable read-only through the
available tooling.

**Recommendation: do not spend the remaining 1 daily quota until that check is answered.** The
entry/merger deadline is 2026-11-25 (11 days) and the final deadline 2026-12-02 (18 days), so there
is time to answer it first — and a fifth blind submission with the same signature would prove
nothing.

## 8. Scope discipline

No submission created or attempted · no existing submission modified or resubmitted · no Gemma
training or inference run · no change to any Name That LLM v17 file · 0 quota consumed.
