# GEMMA_DIAGNOSTIC_002 — submission-route investigation

**Date:** 2026-11-14 · **Mode:** READ-ONLY · **Quota consumed:** 0
**Competition:** gemma-4-developer-agent ($75,000; entry/merger 2026-11-25, final 2026-12-02)
**Supersedes:** GEMMA_DIAGNOSTIC_001 (same evidence base, plus route- and artifact-level inspection)

## CONCLUSION: WRONG_SUBMISSION_ROUTE

The required route is a **Kaggle Notebook whose saved version generates `submission.zip`**, and a
participant reports that saving a successfully executed notebook version before pressing Submit is
what makes a submission scorable. **None of the three submissions has a saved notebook version
attached to it.** Every one is consistent with a standalone file upload of a bundle that had been
produced by a *separate* validation kernel:

- exactly **one** kernel is registered against the competition, and its last run (2026-10-01
  11:15:41) **postdates** submission 1 (2026-10-01 05:37:19) by 5 h 38 m — it cannot be the source;
- submission 3 (2026-11-12 21:40:23) has **no kernel run on that date at all**;
- submission 2 (2026-10-30 09:05:51) follows a validation kernel by 4 m 36 s, but that kernel's
  output is `submission_20261030_v1_31b.zip` — a *different filename* from the `submission.zip`
  recorded on the submission.

**This is not NOTEBOOK_OUTPUT_MISSING and not a format error.** The artifacts are structurally
correct where they exist: `agent.yaml` sits at the ZIP ROOT in both inspected bundles, exactly as the
documentation requires. The failure is at the route boundary, not in the bundle.

---

## 1. Notebook-based or standalone file?

**Standalone file.** Established from three independent angles:

| evidence | finding |
|---|---|
| `kaggle kernels list --competition gemma-4-developer-agent --user swarnasekhardhar` | **one** kernel: `gemma-4-agent-smoke-test` |
| timeline, submission 1 | sub 05:37:19 · kernel last run 11:15:41 → kernel is **6 h late** to be the source |
| timeline, submission 3 | sub 2026-11-12 21:40:23 → **no kernel run that day** |
| `fileName` on all three records | `submission.zip` — a bundle filename, consistent with an upload |

## 2. Exact notebook slug and saved version number

**None exists for any submission.** The only competition-registered kernel is
`swarnasekhardhar/gemma-4-agent-smoke-test`; a second exists on the account
(`swarnasekhardhar/gemma-agent-contract-check-oct30`, last run 2026-10-30 09:01:15) but is **not
registered against the competition**. Neither is attached to a submission record, because the
submissions endpoint exposes no owning-notebook field at all — which is itself consistent with
file-based entries.

## 3. Did the saved version execute successfully?

**The kernels that ran did succeed — but they are not the submissions.**

```
swarnasekhardhar/gemma-4-agent-smoke-test          KernelWorkerStatus.COMPLETE   run 2026-10-01 11:15:41
swarnasekhardhar/gemma-agent-contract-check-oct30  KernelWorkerStatus.COMPLETE   run 2026-10-30 09:01:15
```

Both are COMPLETE, and the smoke-test log records `PASS compile_submission -> LlmAgent` and
`SUBMISSION COMPILES. Layout, schema, tool names and generation config are all valid.` So the bundle
**was** successfully generated — just by a kernel that was never the submission source.

## 4. Did the output contain `submission.zip`?

**Yes — and this is the finding that clears the artifact hypothesis.** Outputs were re-pulled into
**separate** directories after an earlier pull into a shared directory merged two kernels' outputs
and produced misleadingly identical file sizes.

```
swarnasekhardhar/gemma-4-agent-smoke-test/
    gemma-4-agent-smoke-test.log
    submission.zip                              175,156 B   10 entries
        agent.yaml            <- at ROOT
        adapters/main_lora/{adapter_config.json, adapter_model.safetensors}
        adapters/tool_lora/{adapter_config.json, adapter_model.safetensors}
        configs/sampling.yaml, eval_config.yaml
        prompts/analyzer.md, prompts/system.md
        sub_agents/code_analyzer.yaml

swarnasekhardhar/gemma-agent-contract-check-oct30/
    contract-report.json, gemma-agent-contract-check-oct30.log
    submission_20261030_v1_31b.zip               2,416 B    2 entries
        agent.yaml            <- at ROOT
        eval_config.yaml
```

Requirement — `submission.zip` with `agent.yaml` at its root — **is satisfied** by both, in every
inspected case. `agent.yaml` appears exactly once, at the root, in each.

Note: the second bundle is minimal (2 entries, no code or adapters) and its sha256 begins
`a7251e77` — the **exact hash quoted in submission 58285516's own description** ("sha256 a7251e77,
6/6 controls"). So the artifact described in the November submission is the one built on 30 October.

## 5. Was `submission.zip` attached to the submitted version?

**Unverifiable, and the absence of any owning-notebook on any record is the point.** There is no
version-level linkage to inspect. Where a bundle demonstrably existed as kernel *output*, it was
produced by a kernel that is not the submission source; nothing ties it to the entries.

## 6. Exact source and evaluation status recorded by Kaggle

```
ref        date                   fileName         status    publicScore  privateScore
56744472   2026-10-01 05:37:19    submission.zip   COMPLETE  (empty)      (empty)
57800316   2026-10-30 09:05:51    submission.zip   COMPLETE  (empty)      (empty)
58285516   2026-11-12 21:40:23    submission.zip   COMPLETE  (empty)      (empty)
lifetime submissions: 3   remaining today: 1
```

Empty is not zero: a `0.00` would mean the evaluator ran and resolved no issues. Empty means no
evaluation result was recorded.

## 7. Execution logs, resource errors, queue events, evaluator dispatch

- **Kernel logs:** retrievable for both kernels, both COMPLETE, both normal. No resource-allocation,
  queue or dispatch errors appear in them.
- **Submission-level evaluation logs:** **not exposed** by the Kaggle API for this competition. No
  evaluator-dispatch record exists for 56744472, 57800316 or 58285516.
- **Absence of dispatch records is itself evidence** for the route conclusion: a correctly routed
  notebook submission leaves a version linkage, and none exists here.
- The staff-reported **L4x4 resource/queue problems** are real for this competition but are not
  visible in any of my records, and cannot explain a uniform 3/3 signature six weeks apart.

## 8. Does the documented notebook workflow explain COMPLETE + empty?

**Yes, and it is the best-supported explanation available.** For a notebook-route submission, Kaggle
records COMPLETE once the submitted **notebook version** is accepted, and the score follows from
evaluating that version's generated `submission.zip`. If the entry is a standalone uploaded file with
no owning saved version, there is nothing for the evaluator to run to completion — producing exactly
the observed pattern: COMPLETE, with both score fields empty, uniformly across three entries and six
weeks, independent of how good the agent was.

That also fits the participant report: **saving a successfully executed version before pressing
Submit is what made the difference** — a step that only matters on the notebook route, which none of
these three took.

## Alternative conclusions considered, and why they were not selected

| conclusion | verdict | reason |
|---|---|---|
| **NOTEBOOK_OUTPUT_MISSING** | rejected | `submission.zip` demonstrably exists with `agent.yaml` at root, 10 entries, 175,156 B. The output was not missing; it was not attached. |
| **VALID_ROUTE_EVALUATION_FAILURE** | rejected as primary | requires the route to have been valid. No submission carries a saved notebook version, so validity of the route fails before evaluation is reached. |
| **INFRASTRUCTURE_FAILURE** | possible contributor, not the explanation | the L4x4 queue problems are documented and real, but they must be intermittent. They cannot produce an identical signature in three entries six weeks apart, and they cannot explain submission 3 having no kernel on its date at all. |
| **INCONCLUSIVE** | not selected | the route gap is positively evidenced (no owning version; one competition kernel whose run postdates submission 1 by 6 h; no kernel for submission 3), not merely unproven. |

## 9. Recoverability

- **Existing submissions: NOT_RECOVERABLE.** No re-evaluation path; route cannot be retrofitted.
- **Future submission: actionable.** The fix is a route change, not an artifact rebuild — the bundle
  already satisfies the documented format. A notebook must generate `submission.zip` and have that
  **executed version saved** before Submit.

## 10. Exact next steps before spending the last quota

1. Confirm from the competition's own submission page that submissions originate from a notebook
   version (not an upload) — the staff clarification implies it; the CLI could not expose it.
2. Create or promote a notebook that **generates `submission.zip` in-notebook**, with `agent.yaml` at
   root — reuse the existing smoke-test logic, which already passes compile validation.
3. **Run it to completion, then save the version**, and only then press Submit.
4. Keep the bundle validated locally with `adk-submission 0.2.13` first — off-quota.
5. Only then decide whether to spend the remaining 1 daily quota.

## 11. Scope

No submission created · no quota consumed · no training or inference run · no existing artifact
altered · no change to any Name That LLM v17 file.
