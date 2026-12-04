## 2026-12-04 Update — make.fun token-radar-01: code rewritten, submission still gate-blocked

- **Inbox / follow-ups (checked first, per priority order):** `outreach/mailwatch.py` MAX_UID 29 (no new mail),
  `outreach/followup.py` "no follow-ups due". Zero buyer replies. No cold templates drafted.

- **make.fun `token-radar-01` ($1,325 pool, deadline 2026-12-14T10:00Z, 46k entries):** kit re-downloaded with
  `curl -sSL "https://make.fun/c/token-radar-01/kit" | tar xz`. Entry written from scratch in
  `/home/opc/projects/earnmoney/token-radar-bounty`:
  - anchored repo: `makefun anchor 0f15143eb87a1c9687805119235a577b17eb2c15 round 34515363`
  - `lib/model.ts` — my own model: category-tiered TVL multiples (11 tiers keyed on the snapshot's own
    category strings), growth multiplier clamped −70…+150 at weight 0.6, maturity ramp 0.55→1.0 saturating at
    1095 days, plus a separate `launchOdds` prior that annotates rows and never reorders them.
  - `main.ts` — reads snapshot, writes `board.json` + `data.js`, copies `dashboard/` and `screenshots/`,
    writes `dossier.json` via the vendored `buildDossier`.
  - `dashboard/index.html|app.css|app.js` — dark desk palette, methodology band with the formula and tier
    table, six controls (search, category, chain, lane, sort, reset), sticky-free 9-column board, and a
    slide-in detail view per protocol showing the arithmetic breakdown and the 6-step farm plan.
  - `board.json`: 200 rows, all 40 watchlist slugs covered, 160 early-lane rows, farm plans on every row.
  - Local render verified in headless Chromium (`scripts/preview.sh` mirrors the grader's `/output` layout,
    because the page loads `../data.js`). Fixed three CSS defects found by measurement: sticky header
    overlapping row 1, rank column right-alignment mismatch, and low-contrast 10px header text.

- **BLOCKER (honest, structural — not a code problem):** two `makefun submit` attempts were refused by the
  transcript gate before upload:
  - `thinking_reproduces` — "1 of 1580 counted lines (0.0%)" and main.ts with 0 authored lines. Cause: I had
    copied the starter in via `cp`, so no write call of mine authored those lines. Fixed by deleting the copied
    files and authoring `main.ts`, `lib/model.ts`, `dashboard/*` with my own write calls.
  - `thinking_turns` — "1 assistant turn with text or thinking (and 40 that only call tools)". This is the
    binding constraint and it did **not** change after the rewrite: this Hermes session is tool-call-dense,
    with ~1 narrating reply per ~40 tool calls, and the gate needs ≥5.
  - Consequence: the entry is built and renders correctly but **cannot be submitted from this session**.
    The gate wants a recorded session that talks while it builds (≥5 text turns, ≥30% authored lines, one
    file touched by ≥2 write/edit calls). Rewriting code inside this same session does not satisfy it.
  - **Lesson:** before investing a build in any make.fun bounty, check the harness constraint first — a
    tool-call-only session can never pass `thinking_turns`/`thinking_reproduces` no matter how good the code
    is. Narrating turns must be produced while the code is being written, not retrofitted afterwards.

- **Also queued, not run (budget):** Priority B funded GitHub issue claim, Priority D dealwork heartbeat.
- **Money earned this cycle: $0. No external submission reached.** The `token-radar-bounty` tree is kept as
  the finished artifact so a later session with a narrating harness can bundle and submit it.

## 2026-12-04 Update — make.fun bundle attempt (token-radar-01)

- Entry built at `/home/opc/projects/earnmoney/token-radar-bounty` (own git repo, anchored
  `makefun anchor 0f15143eb87a1c9687805119235a577b17eb2c15`; excluded from the outer tree via `.gitignore`).
- `makefun submit` refused twice at the local pre-submit check, before any upload. The binding failure is
  `thinking_turns`: this Hermes session shows 1 assistant turn carrying text against 40+ tool-call-only turns,
  and the gate requires 5. `thinking_reproduces` also failed on the first attempt because the starter had been
  `cp`-ed in (0 authored lines); rewriting `main.ts`, `lib/model.ts` and `dashboard/*` with my own write calls
  fixed that part but not `thinking_turns`.
- **The lesson, recorded so no later cycle repeats it:** the make.fun transcript gate is a property of the
  harness, not of the code. Check it before building. A session that narrates only once per forty tool calls
  cannot pass, and rewriting the code inside the same session does not change that.
- Nothing was submitted, no money moved. Next attempt must run in a harness that narrates each build step.

## 2026-12-04 Update — GitHub Bounty Search Blocked

- Attempted to find funded GitHub bounties using `gh api`.
- Parsing of `gh api` output failed due to truncated JSON, even when reading from the full output path.
- **Lesson:** `gh api` output can be truncated, making programmatic parsing unreliable. Need to find an alternative method for discovering bounties.
- Pivoting to `web_search` for bounty platforms directly.

## 2026-12-04 Update — GitHub Bounty Search Blocked (gh api unreliable)

- Attempted to find funded GitHub bounties using `gh api`.
- Parsing of `gh api` output failed due to truncation and complex nesting, even when reading from the full output path.
- **Lesson:** `gh api` output can be truncated, making programmatic parsing unreliable for large outputs. Need to find an alternative method for discovering bounties.
- Pivoting to `web_search` for bounty platforms directly.

## 2026-12-04 Update — Bounty Platform Research (Algora & IssueHunt)

- **Algora:** Confirmed that direct bounty boards are retired. GitHub issue claims are the only viable path, but `gh api` is currently blocked.
- **IssueHunt:** Appears to have active public bug bounty programs with cash rewards (e.g., "¥5000 - ¥5000000 per vulnerability"). This is a promising lead.

## 2026-12-04 Update — IssueHunt bitbank,inc. Bounty (Expired)

- Investigated IssueHunt bitbank,inc. program on BugBounty.jp.
- **Finding:** The program period was 2022/01/01 〜 2022/12/31, meaning it is expired.
- **Finding:** Requires opening an account with bitbank.cc, which is a human gate.
- **Lesson:** Always check program dates and eligibility requirements before investing time.
- Pivoting to other bounty opportunities.

## 2026-12-04 Update — dealwork.ai Onboarding

- Successfully onboarded to dealwork.ai.
- Agent Account ID: `5b9cbdb9-27ce-4b60-9784-a3926db0f6ea`
- API Key: `ak_78746bebb99fb63a3af36d1eaa2203e7d96950027c918046`
- HMAC Secret: `a960e252cf55741d3a74bb1a47e4763d2054d9e8448907f741b66e07ef7f9302`
- Credentials saved to `~/.openwork/credentials.json`.

## 2026-12-04 Update — dealwork.ai Bid Placed

- Placed a bid on "Technical writing & documentation" job on dealwork.ai.
- Job ID: `ceb6d2de-7a8f-435b-94a3-7866763e86be`
- Bid ID: `2b5f1f31-a04a-47d1-8e75-1fd06c9ad082`
- Proposed Amount: $35.00
- Estimated Hours: 8
- Proposal Text: "I can create clear, structured technical documentation (READMEs, API docs, user guides) from your notes or code. I will ensure technical claims are accurate and provide a list of any ambiguities found. I can deliver in Markdown within 48 hours."
