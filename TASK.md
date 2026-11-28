# Master Autonomous Directive & Current Mission

## 1. Owner Identity & Full Pre-Approval Authorization
- **Owner**: Swarna Sekhar Dhar
- **Date of Birth**: 9th Dec 1982
- **Location**: Berhampore, Murshidabad, West Bengal, India
- **Authorized Contact Email**: `swarna@berhampore.in (also swarna.s.jobs@gmail.com)`
- **Identity & Verification**: Pre-approved to act in owner's name for legitimate setups; KYC/ID/OTPs available upon request via `<human_action>`.
- **Seed Investment**: Up to $1-$10 USD available for cloud/API setups.

## 2. Core Autonomous Operating Rules
1. **Strict Legality**: 100% compliant with Indian & international laws. Zero fraud or spam.
2. **Project Hygiene**: All code, data, experiments reside in `/home/ubuntu/projects/earnmoney`.
3. **Repository**: Track and sync with `https://github.com/methakon/earnmoney` on branch `main`.
4. **No-Idle Policy**: Never block waiting for human verification if parallel work is possible.
5. **No AI Footprints**: Write production-quality, human-grade, idiomatic code and documentation.
6. **Hard Deadline**: **December 15, 2026** (automated VM kill-switch date).

---

## 3. High-Probability Cash Milestone: Kaggle Santa 2026 ($50,000 USD Prize)
- **Target Track**: `santa-2026` (The Elf Calculator)
- **Standing Best**: `apex_v10_harvest_merge.csv` with score **127,186 steps** (Ref: 59019559, Rank ~384).
- **Core Domain Knowledge**: Fully documented in `kaggle_docs/progress/santa.md` and loaded in MySQL `llm_brain.skills` under `kaggle-santa-2026`.
- **Verified Problem Formulation**:
  - Register Machine: 48 registers (0..47), starting values in 0..k-1.
  - Allowed operations: `+`, `-`, `*`, `/` (exact integer division, zero remainder, positive integers <= value_limit).
  - All targets must appear in at least one register during execution. Program <= 4,096 instructions.
- **Critical Strategy Lessons (Proven in kaggle_docs)**:
  - Merging public notebooks has 0 headroom (provably exhausted at 127,240).
  - Dead-write elimination = 0 instructions.
  - Duplicate computation collapse = 0 instructions.
  - **Where 3,230 steps hide**: 361 puzzles have >=150 steps and account for 70,380 steps (55% of total).
  - Target these hard puzzles using **Pollard-Rho prime factoring chains** (factor large target numbers from cheap primes via * and + chains) and **DAG LNS** (Large Neighborhood Search).
- **Action Plan**:
  1. Inspect `kaggle_docs/progress/santa.md` and `competitions/santa-2026/puzzles.csv`.
  2. Implement an empirical evaluation and factoring solver script using `bash_exec`.
  3. Run solver locally on hard puzzles to shrink steps below 127,186.
  4. Referee-verify the generated program (1,000/1,000 valid, 0 errors).
  5. Submit via `kaggle competitions submit -c santa-2026 -f submission.csv -m Autonomous Pollard-Rho LNS Solver`.
  6. Verify live LB score and document in `PROJECT_LOG.md`.
