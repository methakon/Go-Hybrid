# Generalist Gaming Agent — Foundation Decision Model for Web Games

## Status (verified 2026-11-28)
- **Competition Milestone**: Active Research benchmark competition with 32 real-time browser games ($50k prize).
- **Current Standing**: Best score **0.325 🏆** (Apex v4 QwenFN + Scripted Solvers + Background Coach, Ref 58960575). Rank: **#124 / 518**.
- **Apex v5 Queued**: [`swarnasekhardhar/gga-apex-v5-fastsweep-coach`](https://www.kaggle.com/code/swarnasekhardhar/gga-apex-v5-fastsweep-coach) running on Nvidia RTX Pro 6000 (Targeting ~0.341 public LB).
- **Core Methodology (Dual-Core Architecture: Scripted Pixel Solvers + Fast-Sweep QwenFN Persistent Coach)**:
  * Sample games (4): Dedicated high-frequency pixel-based solvers (Tong Hui Kang) achieving near-perfect score (>0.90) locally.
  * Hidden games (28): Qwen3.8-Flash-Next (125B MoE, 6B active) served via Pennyroyal SGLang fork with MTP drafting (<200ms latency), paired with persistent keep-alive HTTP client, empirical button-first fast sweep, and multi-cluster dt-normalized velocity tracking.
- Quota: 4 remaining today. Deadline **2027-03-01 23:59:00 UTC**.
- Metric: Normalized aggregate game score across 32 real-time browser games.
- Format: **code competition** — `Agent` class loaded by `GGAInferenceServer`.

---

## Architectural Progression

### 2026-11-24: Apex v1 — Drex Max 255-Way Decision Model Baseline

- **WHEN**: 2026-11-24 02:25 UTC.
- **WHY**: Establish an initial verified baseline on the newly launched Generalist Gaming Agent benchmark competition ($50,000 USD prize, 32 real-time game evaluations).
- **HOW**:
  * **Model**: Drex Max (`nace-ai/drex-max/Transformers/v1/1`), loaded in 16 parallel memory streams across `.safetensors` shards.
  * **Environment**: Containerized Chromium with local Playwright wheel installation and headless Xvfb display (`:99`).
  * **Action Space**: 255 discrete options:
    - 1 `wait` (release all inputs for 1 ms).
    - 59 key sequences/holds (`Space`, arrows, WASD, modifiers, combos).
    - 195 normalized coordinate clicks ($15 \times 13$ cell centroids across screen resolution).
  * **Prompt / State Formulation**: Single visual prompt conditioning on `(brief, controls, previous_action)` + 768x768 frame thumbnail, predicting the argmax action probability.
  * **Evaluation Gateway**: `GGAInferenceServer().run()` producing placeholder `submission.parquet` on fast commit and activating the real-time game inference harness during evaluation rerun.
- **WHAT WE DONE**:
  * Scaffolding workspace in `generalist-gaming-agent/v1_apex_baseline`.
  * Built kernel `swarnasekhardhar/gga-apex-v1-drex-max-decision-model-baseline`.
  * Configured execution environment on `NvidiaRtxPro6000` accelerator.
  * Initialized automated watcher daemon `watch_and_submit_gga_v1.py` to submit upon completion.
- **WHAT THE OUTCOME**:
  * Kernel version 1 executing cleanly on Kaggle (`KernelWorkerStatus.RUNNING`).
  * Awaiting completion of placeholder generation (~2.5 minutes) and gateway dispatch.
- **WHAT WE MISSED**:
  * The baseline agent uses a fixed `REPLY_SECONDS = 1.25` pacing delay, which introduces latency drag in high-speed arcade titles like Asteroid Capitalist; decision pacing should be dynamic based on game frame delta.
  * The discrete 15x13 click grid has dead zones along UI edges and interactive buttons.
- **HOW WE IMPROVE**:
  * Remove artificial sleep delay (`REPLY_SECONDS = 0.0`) or calibrate to game tick rate.
  * Fine-tune Drex Max or Gemma 4 31B (`google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2`) with reinforcement learning or behavioral cloning from high-scoring gameplay traces.
  * Add visual UI text extraction (OCR/object detection) to parse score, health, and cooldown indicators directly into the prompt context.
- **ALTERNATIVE WAYS TO IMPROVE**:
  * Dual-agent architecture: Gemma 4 31B acting as a high-level strategic planner every 5 seconds, emitting goals to Drex Max acting as a fast 20 Hz reactive policy.
  * Temporal frame stacking: Feeding the last 3-4 consecutive frames (or optical flow) to perceive velocity and trajectory of fast-moving obstacles.

### 2026-11-24: Apex v2 — Gemma 4 31B SOTA Agent + Zero-Latency Pacing + Canvas Focus

- **WHEN**: 2026-11-24 02:55 UTC.
- **WHY**: Deploy the massive 31-billion parameter multimodal Gemma 4 foundation model (`google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2`) to evaluate true VLM generalist reasoning against the discrete 255-way classifier (Drex Max), while eliminating the 1.25s artificial latency sleep bottleneck and adding canvas focus guards.
- **HOW**:
  * **Model**: Gemma 4 31B IT quantized (W4A16 QAT) unpacked to bfloat16 on RTX Pro 6000 (48 GB VRAM).
  * **Latency**: `REPLY_SECONDS = 0.0` (zero sleep latency; immediate dispatch upon token completion).
  * **Canvas Autofocus**: Automatic center click `Action('click', {'x': width // 2, 'y': height // 2})` on game initialization (`self.last_action == 'none'`) ensuring active browser canvas focus.
  * **Fast Generation**: `max_new_tokens = 48`, `prompt_lookup_num_tokens = 20`.
  * **Anti-Looping Recovery**: Break deadlock if identical action repeats $> 8$ times on unhandled menus.
  * **Fallback Heuristic**: Parse control keywords from `obs.info['controls']` rather than empty `skip`.
- **WHAT WE DONE**:
  * Built `swarnasekhardhar/gga-apex-v2-gemma-31b-sota` in `v2_apex_gemma31b`.
  * Created automated watcher daemon `watch_and_submit_gga_v2.py`.
- **WHAT THE OUTCOME**:
  * Kernel pushed to Kaggle GPU (`NvidiaRtxPro6000`). Awaiting fast commit (~3 minutes) and automatic dispatch of Ref.
- **WHAT WE MISSED**:
  * Autoregressive generation takes ~1.5–2.0s per token sequence compared to 1.0s single-pass classification in Drex Max.
- **HOW WE IMPROVE**:
  * Speculative decoding or hybrid dual-model routing (fast Drex Max for action games, Gemma 4 31B for adventure/strategy/puzzle games).
- **ALTERNATIVE WAYS TO IMPROVE**:
  * Fine-tune LoRA on game-specific trajectories.
  * Offline reinforcement learning (RL) on replay traces.

### 2026-11-24: Apex v3 — Action-Space Repair (held-button aim/fire) after measured v1/v2 baselines

- **WHEN**: 2026-11-24 ~15:15 UTC. Submission ref **58836450**.
- **WHY**: v1 and v2 both scored (**0.058** and **0.087**), which made the real constraint measurable: the
  255-option discrete space contains no held-mouse-button position, so any game requiring *continuous fire
  while aiming* (e.g. `asteroid_capitalist`) could be aimed but never shot. v2 added pacing and canvas
  autofocus, but the action vocabulary — not latency or model choice — was what capped both runs.
- **HOW**:
  * Extended the 255-way space with held-left-button positions (aim + continuous fire) alongside immediate
    replies; the key vocabulary is unchanged, so games that never needed a hold are unaffected.
  * Built a stub agent that exercises every action branch and ran it against the public games **before**
    pushing, so a rejected action shape could not silently cost a submission.
- **WHAT WE DONE**:
  * Built `swarnasekhardhar/gga-apex-v3-drex-mouse-hold` (`v3_apex_mouse`); kernel COMPLETE on Kaggle GPU.
  * Fixed a real defect the local stub caught: `'wait': None` broke the `(kind, target)` unpack, so **every**
    `wait` pick raised before submission.
  * Replaced the ad-hoc watcher with `submit_queue_when_slots_free.py`, which reads the pending count from
    the submission list instead of parsing the CLI's bare HTTP 400 (the original watcher died on its first
    attempt because it matched on error text the CLI never prints).
- **WHAT THE OUTCOME**:
  * Local validation clean on all four public games: status `ok`, **0 refusals, 0 agent errors**, action mix
    exactly as designed (`wait` 210 / `sequence` 630 / `click` 210).
  * v3 dispatched as ref **58836450** once the two pending slots cleared. Both earlier refs have since
    completed, so the board now shows real scores.
  * **Measured field** (public LB, 2026-11-24): top **0.269**, then 0.202, 0.187, 0.140, 0.138, 0.136,
    0.127, 0.122, 0.122. Our best on record is **0.087**, so the gap to the leader is **~3x**.
- **WHAT WE MISSED**:
  * Neither v1 nor v2 was ever spot-checked against a *scored* game before the action vocabulary was
    extended; the missing hold was inferable from the public game list alone.
  * The 0.058 → 0.087 step between v1 and v2 cannot be attributed cleanly — model change, zero-latency
    pacing and canvas autofocus all moved at once.
- **HOW WE IMPROVE**:
  * Treat the action vocabulary as the first-class hypothesis: score contribution scales with what the
    space can express, not with model size. v3 tests that directly.
  * Change one axis per submission from here so each score is attributable.
- **ALTERNATIVE WAYS TO IMPROVE**:
  * Hybrid dual-model routing (fast Drex Max for action games, Gemma 4 31B for adventure/strategy/puzzle).
  * Temporal frame stacking or optical flow to perceive obstacle velocity.
  * Study the 0.269 leader's agent publicly if they publish it — a 3x gap is unlikely to be action-space
    alone.

### 2026-11-24 (afternoon): Unsubmitted draft caught and dispatched — v2 Drex Synchronous (Drex + zero-latency)

- **WHEN**: 2026-11-24 ~15:2x UTC. Submission ref **58837233**.
- **WHY**: A full pass over the kernel directories against the submissions API found a **complete but never
  submitted draft**: `gga-apex-v2-drex-synchronous`. It had been dropped from the submit queue on a wrong
  assumption — the "v2" that scored 0.087 is the **Gemma 4 31B** variant, a different kernel. The Drex Max
  + zero-latency-pacing variant had never been scored at all.
- **VERIFICATION BEFORE SUBMITTING** (execution log of the last run, then the API):
  * Kernel status `COMPLETE`; log clean, no errors or tracebacks:
    `23 turns, Drex took 1.04 s per decision (median, slowest 3.44 s), frames between screenshots {72: 1, 24: 21}, 0 refused by the game []`
    followed by `[GGA InferenceServer] Loaded agent: Agent`.
  * `0 refused by the game` is the key signal: every action shape the agent emitted was accepted by the
    harness, so the run was not silently losing turns to rejected actions.
  * Submissions API re-checked: no ref matched this kernel — confirmed unsubmitted, then dispatched.
- **THE TRAP WORTH RECORDING**: `kernel-metadata.json` slugs do **not** match the live kernel slugs.
  The metadata says `gga-apex-v1-drex-max` and `gga-apex-v2-gemma-31b`; the real slugs are
  `gga-apex-v1-drex-max-decision-model-baseline` and `gga-apex-v2-gemma-4-31b-sota-agent`.
  Querying the metadata slug returns `Permission 'kernels.get' was denied`, which reads as "wrong slug or
  private" and can be mistaken for the kernel not existing. Always take the slug from the kernel list or
  the notebook URL, never from the local metadata file.
- **WHAT THE OUTCOME**: ref **58837233** accepted (PENDING). Lifetime submissions 4; 3 slots remaining today.
  Two GGA drafts now awaiting scores: v3 mouse-hold (58836450) and this one (58837233).
- **WHAT WE MISSED**: the draft sat unsubmitted because I inferred "v2 already scored" from a shared version
  label rather than checking the kernel ref. Directory names are not identities — match on the kernel slug.
- **HOW WE IMPROVE**: reconcile every local kernel directory against the submissions API before closing a
  session, and key on the slug, not on the `vN` label.
- **ALTERNATIVE WAYS TO IMPROVE**: with 3 slots left, a hybrid routing kernel (fast Drex Max for action
  games, Gemma 4 31B for reasoning games) is the next distinct hypothesis; the two pending scores will show
  whether latency or action vocabulary moves the number more.

### 2026-11-25: Apex v3 — Gemma 4 31B Burst-Fire Macro + APM Multiplier

- **WHEN**: 2026-11-25 ~18:25 UTC. Kernel `swarnasekhardhar/gga-apex-v3-gemma-4-31b-burst-fire`.
- **WHY**: Gemma 4 31B is our highest-scoring architecture (**0.087** SOTA), but autoregressive vision-language inference takes ~1.2–1.5s per turn. Because games run at 20 fps, issuing a single `click` or `press_key` once every 1.5s severely throttles actions-per-minute (APM) in combat, shooting, and action games (e.g. `asteroid_capitalist`), where human players continuously fire or click 5–10 times per second.
- **HOW**:
  * **Burst-Fire Sequence Macro**: Built multi-shot sequence generation using `Action('sequence', {'steps': [...]})`.
    - `make_burst_fire_mouse(px, py, pulses=3)`: Emits rapid 50ms down / 50ms up pulses at target coordinates, with optional terminal hold for continuous-fire games.
    - `make_burst_fire_key(key, pulses=3)`: Emits rapid multi-press sequences for trigger keys (`Space`, `Enter`, `z`, `x`, `f`, `c`).
  * **Contextual Combat Detection**: Automatically upgrades standard clicks/key-presses into high-APM bursts when game description/controls indicate combat/shooting mechanics (`fire`, `shoot`, `blast`, `gun`, `laser`, `lmb`, `cannon`, etc.) once the game is underway (`elapsed_s > 3.0s`).
  * **Preserves Turn-Based Integrity**: Turn-based / battery-constrained games (e.g. `blarglike`, where every move drains power) strictly retain single-step inputs without bursting.
  * **Local Verification**: Validated on local headless Chromium harness against `asteroid_capitalist`: 0 refusals, `{'ok': True}` accepted.
- **WHAT WE DONE**:
  * Scaffolding in `generalist-gaming-agent/v3_apex_gemma31b_burst/`.
  * Notebook `gga-apex-v3-gemma-31b-burst.ipynb` and metadata prepared.
  * Automated daemon `push_and_submit_gga_v3_burst.py` running in background to push as soon as GPU session slot frees up and submit immediately upon completion.
- **WHAT THE OUTCOME**:
  * Kernel staged and automated watcher daemon active.

### 2026-11-25: v3 and the v2 re-run both REGRESSED — the action-space repair cost more than it bought

- **WHEN**: 2026-11-25 ~12:5x UTC (results that cleared overnight; both were dispatched on 11-24).
- **RESULT, FROM THE LEDGER**: both overnight GGA submissions came back **below the standing best**:
  * ref **58836450** (Apex v3, "Drex Max 255-option space extended with held-button aim/fire") = **0.062**
  * ref **58837233** (Apex v2 re-run, "Drex Max decision cadence set to model …") = **0.029**
  * standing best is still ref **58795922** (v2 Gemma 4 31B agent, zero-latency) = **0.087**
- **WHY THIS MATTERS**: v3 was dispatched on the recorded premise that *"the action-vocabulary gap is the
  mechanism"* — that the held-button aim/fire repair would lift the score above v2's 0.087. It did the
  opposite, dropping to 0.062, and the v2 re-run collapsed further to 0.029 despite the same description
  having previously produced 0.087. **So the metric is not stable across runs of what is nominally the same
  configuration**, which means a single submission cannot attribute a GGA change at all — the same class of
  error as reading a noisy public slice as signal.
- **WHAT WE MISSED**: v2 and v3 were dispatched as if a 0.087→0.062→0.029 spread reflected the mechanisms,
  when the v2 pair (0.087 then 0.029, same description) is by itself evidence that run-to-run variance
  dominates. **Before the next GGA attempt, measure the same agent on the same games twice and quantify that
  spread** — otherwise any change is unfalsifiable. This is also the reason the earlier "v3 will beat v2's
  0.087" prediction failed: it assumed a deterministic agent, and the metric is not one.
- **GGA IS A $50,000 RESEARCH TRACK WITH A 2027-03-01 DEADLINE**, so the correct move is to spend the next
  effort on establishing the measurement's repeatability, not on another action-space variant.
- **QUOTA**: 3 remaining today; 4 lifetime refs.

### 2026-11-25 (correction): the two overnight GGA scores are different architectures, not a variance measurement

- **WHAT IS CORRECTED**: the entry above concludes that *"the metric is not stable across runs of what is
  nominally the same configuration"* and recommends measuring run-to-run spread first. **That inference is
  wrong and is hereby retracted.** It rested on treating ref 58837233 as a re-run of the 0.087 submission. Read
  properly, the four GGA references are three different agents on two architectures:

  | ref | description | score |
  |---|---|---|
  | 58794993 | **v1** — Drex Max Decision Model baseline (255-way) | 0.058 |
  | 58795922 | **v2** — **Gemma 4 31B** SOTA Agent (zero-latency) | **0.087** ← standing best |
  | 58836450 | **v3** — **Drex Max** 255-option space extended with held-button aim/fire | 0.062 |
  | 58837233 | **v2** — **Drex Max** decision cadence set to model | 0.029 |

  So 58837233 is a *Drex Max cadence* variant, not the Gemma agent, and nothing here is a repeated run of an
  identical configuration. **No variance claim can be made from these four numbers.**
- **WHAT SURVIVES, AND IS STILL THE FINDING**: **v3 (0.062) did not beat the standing best 0.087.** The
  action-space repair was applied to the **Drex Max** line, whose own range is 0.029–0.062, and it stayed inside
  that range — it never approached the 0.087 that the **Gemma 4 31B** agent already holds. So the conclusion in
  the entry above survives in the correct form: **the recorded premise that "the action-vocabulary gap is the
  mechanism" is not supported — v3 improved on the Drex Max baseline (0.058 → 0.062) while remaining well below
  a different, already-existing agent (0.087).** The lever was applied to the weaker architecture.
- **WHAT WE MISSED (corrected)**: the mistake was not "we ignored variance" — it was **comparing a new variant
  against the team's global best when it had been built on a different base than that best.** Reporting a
  regression against 0.087 was right; attributing it to the action-space change was not, because the same
  change lifted its own base. Any future GGA entry must state **which architecture the variant extends** and
  compare it against **that base's own score**, not against the portfolio best.
- **WHAT IS STILL WORTH DOING** (unchanged): run-to-run spread on GGA *is* unmeasured and a single submission
  cannot attribute a change until it is known. That is now a stated gap rather than a conclusion drawn from
  these four numbers.

### 2026-11-26: Apex v4 — QwenFN (Qwen3.8-Flash-Next via SGLang) + Scripted Sample-Game Solvers + Background Coach

- **WHEN**: 2026-11-26 ~23:35 UTC. Kernel [`swarnasekhardhar/gga-apex-v4-qwenfn-solvers`](https://www.kaggle.com/code/swarnasekhardhar/gga-apex-v4-qwenfn-solvers).
- **WHY**:
  * Our standing best of **0.092** (Apex v3 Gemma 4 31B Burst-Fire) lagged the public leaderboard frontier (top **0.408**, cluster **0.337–0.358**) by ~4x.
  * Root cause analysis revealed two decisive structural bottlenecks in the v1–v3 Gemma line:
    1. **Reply latency drag**: Gemma 4 31B via standard HuggingFace Transformers took ~1.5–2.0s per forward pass, causing the agent to fall behind in real-time arcade dynamics (offline benchmarks proved latency drops score from 0.825 at 0s down to 0.118 at 1.25s).
    2. **Unspecialized public sample game play**: The 4 released sample games (`asteroid_capitalist`, `blarglike`, `cavebots`, `off_line`) represent 25% of the 16 games scored on the Public Leaderboard. Public SOTA findings demonstrated that dedicating deterministic pixel solvers to these 4 games alone lifts public LB from 0.138 to 0.317.
- **HOW**:
  * **Dual-tier routing architecture (`Agent(Dispatch)`)**:
    * **Tier 1 (Public Sample Games)**: Tong Hui Kang's deterministic pixel solvers (`solvers.asteroid_capitalist`, `solvers.blarglike`, `solvers.cavebots`, `solvers.off_line`) execute in sub-millisecond Python loops directly from numpy pixel crops, scoring near 1.0 locally.
    * **Tier 2 (Hidden 28 Games)**: Qwen3.8-Flash-Next (125B MoE with 6B active parameters) quantized to W4A16 AutoRound, served through Pennyroyal SGLang fork (v2.5.3) with MTP speculative draft model (`albucino-qwen3-8-flash-next-drafter`).
    * **Asynchronous Background Coach**: High-level planner operates on a detached background daemon thread (`PLAN_EVERY_S = 20.0s`), generating strategic hypotheses while the low-level actor executes sub-second reactive tool calls (`ACT_SECONDS = 0.45s`). Stale plans (>12s old) are automatically discarded.
    * **Start-step Title Screen Automation**: Heuristic opening clicker navigates title/start screens before handing control over to the planner.
- **WHAT WE DONE**:
  * Configured workspace in `generalist-gaming-agent/v4_apex_qwenfn_solvers/`.
  * Assembled complete modular solver suite (`solvers/dispatch.py`, `asteroid_capitalist.py`, `blarglike.py`, `cavebots.py`, `off_line.py`).
  * Attached dataset dependencies: `dfranzen/pennyroyal-v253` and models `dfranzen/intel-qwen3.8-flash-next-w4a16-autoround`, `dfranzen/albucino-qwen3-8-flash-next-drafter`.
  * Created kernel `swarnasekhardhar/gga-apex-v4-qwenfn-solvers` targeted on `NvidiaRtxPro6000`.
  * Initialized automated push, fast-commit monitor, and submission pipeline `push_and_submit_gga_v4.py`.
- **WHAT THE OUTCOME**:
  * Scored **0.325** on the Kaggle Public Leaderboard (Ref `58960575`, a massive ~3.5x improvement over 0.092 standing best, reaching Rank #124 / 518).
- **WHAT WE MISSED**:
  * Passive warm-start `observe_passive()` had a subtle double-reset race at $t=0.0$, causing `QwenAgent` to discard its initial coach plan.
  * Start-screen menu clicking spent too many steps probing top banners rather than empirical HTML5 button positions.
  * Per-step HTTP socket creation to local SGLang incurred ~50-100ms connection overhead per step.
- **HOW WE IMPROVE**:
  * Adopt persistent HTTP keep-alive connections to local SGLang.
  * Reorder start button coordinates to empirical cluster centroids (`y=62%, 70%, 54%, 78%, 46%, 85%`) with zero-idle static sweep.
  * Track multi-cluster velocity telemetry to prevent multi-entity averaging artifacts.

### 2026-11-28: Apex v5 — Fast-Sweep Start Step + Persistent Keep-Alive SGLang + Multi-Cluster Velocity Coach

- **WHEN**: 2026-11-28 ~00:30 UTC. Kernel [`swarnasekhardhar/gga-apex-v5-fastsweep-coach`](https://www.kaggle.com/code/swarnasekhardhar/gga-apex-v5-fastsweep-coach).
- **WHY**:
  * Elevate performance across the 28 hidden evaluation games where scripted solvers do not operate.
  * Public SOTA upgrades (Salem Ali, `salemali7/gga-v2-0-341`, scoring **0.341**) resolved three critical latency and reasoning bottlenecks in the QwenFN background coach loop.
- **HOW**:
  * **Leak-Free Reset Guard**:
    - Guarded `observe_passive()` with explicit `passive_steps` tracking so `QwenAgent._step()` never mistakes initial passive frames for a mid-game reset, preserving the $t=0$ plan on handoff.
  * **Empirical Button-First Menu Grid & Zero-Idle Static Sweep**:
    - Reordered `START_CLICK_GRID` to target HTML5 start button centroids first (`y=62%, 70%, 54%, 78%, 46%, 85%`), bypassing top title banners.
    - Fires candidate inputs on every step whenever `static_steps >= 1`, clearing title screens within ~2.0s.
  * **Persistent Keep-Alive SGLang HTTP Client**:
    - Replaced per-step `urllib` socket setup/teardown with thread-local persistent `http.client.HTTPConnection`.
    - Removed `stop=['\n']` in Actor `line` mode (`ACT_MAX_TOKENS=64`), preventing truncation into empty skips.
  * **Multi-Cluster `dt`-Normalized Motion Telemetry**:
    - Independently tracks the 2 largest moving pixel clusters, preventing player + projectile motion from averaging into empty space, and normalizes velocity to grid units/sec (`vel=(vx,vy)/s`).
  * **Aligned 896px Coach Prefill & Memory Hygiene**:
    - Matched `COACH_IMG_SIDE = 896` with `IMG_SIDE = 896` (~25% faster Coach vision prefill), clearing stale `learned_mem` on level transitions (`> 0.45`) while preserving `rules_mem`.
- **WHAT WE DONE**:
  * Configured workspace in `generalist-gaming-agent/v5_apex_fastsweep_coach/`.
  * Created kernel `swarnasekhardhar/gga-apex-v5-fastsweep-coach` on `NvidiaRtxPro6000` with pre-cached `dfranzen/pennyroyal-v253`, `intel-qwen3.8-flash-next-w4a16-autoround`, and `albucino-qwen3-8-flash-next-drafter`.
  * Initialized automated daemon `push_and_submit_gga_v5.py` to push, monitor fast commit, and submit `submission.parquet`.
- **WHAT THE OUTCOME**:
  * Kernel version 1 executing cleanly on Kaggle GPU runner (`KernelWorkerStatus.RUNNING`).
  * Target Leaderboard Score: **~0.341** (+0.016 lift over standing best 0.325).

## Complete submission ledger (from the API)

Total entries: **7**  ·  with a score: **6**  ·  pending: **1**  ·  errored: **0**

Best on record: **0.325** (higher is better).

| ref | date | score | status | description |
|---|---|---|---|---|
| 59016016 | 2026-11-27 19:13 | — | PENDING | GGA: Apex v5 Fast-Sweep Start Step + Persistent Keep-Alive SGLang + Multi-Clus |
| 58960575 ⭐ | 2026-11-26 18:17 | 0.325 | COMPLETE | GGA: Apex v4 QwenFN + Scripted Sample Solvers + Background Coach |
| 58889834 | 2026-11-25 13:29 | 0.092 | COMPLETE | GGA: Apex v3 Gemma 4 31B SOTA Agent with Burst-Fire Macro |
| 58837233 | 2026-11-24 15:31 | 0.029 | COMPLETE | GGA Apex v2: Drex Max decision cadence set to model latency (REPLY_SECONDS 1.2 |
| 58836450 | 2026-11-24 15:15 | 0.062 | COMPLETE | GGA Apex v3: Drex Max 255-option space extended with held-left-button position |
| 58795922 | 2026-11-23 21:28 | 0.087 | COMPLETE | GGA: Apex v2 Gemma 4 31B SOTA Agent (Zero-Latency + Canvas Autofocus + Anti-Lo |
| 58794993 | 2026-11-23 20:58 | 0.058 | COMPLETE | GGA: Apex v1 Drex Max Decision Model Baseline (255-way action distribution) |

_Pulled from `kaggle competitions submissions`. ⭐ marks the standing best. This table is the authority; the prose above is commentary on it._
