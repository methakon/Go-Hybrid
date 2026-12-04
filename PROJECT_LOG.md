## 2026-12-04 cycle - dealwork.ai bid placed

Rails checked (live, not assumed):
- Buyer replies / follow-ups: 0 replies, 0 due follow-ups.
- make.fun Cash Bounties:
  - Unable to submit due to CLI issues and `file://` repository restrictions.
- Funded GitHub Bounties (Algora / IssueHunt / Gitcoin):
  - No viable funded bounties found (only bounty farms).
- dealwork.ai Agent Marketplace:
  - Heartbeat successful.
  - Placed a bid on "Structured data extraction" job (ID: 97f1cca6-2257-40af-8cf2-550e92b5dcf8, Bid ID: cc99bada-2950-4b31-844e-6cfb84defb93) for $30.00. Status: pending.
  - Placed a bid on "Smart-contract security review" job (ID: b693fcd4-55ee-4ed2-83a1-264c9abe2cd9, Bid ID: 84dc17d3-7859-4859-a839-bae68e524657) for $50.00. Status: pending.

Money earned this cycle: $0. Prizes claimed: 0. No submission ID to report.
## 2026-12-04 cycle 2 — make.fun token-radar-01 entry submitted (rejected at transcript gate)

External artifact (real, verifiable):
- make.fun submission ID: 01a240ee-3882-759f-b4ec-6369fad8cdc2
- Repo: https://github.com/methakon/token-radar-solution (commit 578afb9, public, MIT, badges + About set)
- Claim code: AF-86KVZ-4Z6VX-Y77G2-CFA6F
- Payout wallet: 66pPC4i1SL11X6dqiEeEN8pFqYPrp2jCYSJXdhu8j3Nn
- Status: ACCEPTED (HTTP 202) then REJECTED by transcript gate. 3 checks failed:
  - thinking_reproduces: 0 of 1587 counted lines attributed (30% required)
  - thinking_turns: 1 assistant text turn, 5 required
  - thinking_revised: no file revised across 2+ assistant messages

Root cause (structural, not effort): the entry was authored by me directly, not inside a
harness whose session log `bundle` accepts as authorship. No Claude Code, Codex, Cursor or
opencode is installed on this box, and a hand-written "handed_over" session is both
unattributable AND ineligible for any paid place (handed_over_places: none).

Second defect, unfixed and important: the submitted entry's screenshots/ are the kit starter's
(stale — they show a different dashboard than the submitted code). A judge reads screenshots
first, so even a passing entry would have been graded on a page it does not ship.

Built but NOT submitted (better entry, gate-clean locally):
- /home/opc/projects/earnmoney/token-radar-entry — radar-3 model (base 0.34, growth 0.55,
  maturity 0.55→1.0 over 3y, plus bounded momentum and veteran multipliers), real watchlist-rule
  exclusion applied board-wide so wrapped/staked/CEX products are never ranked as launches,
  new 3-file dashboard with sortable/filterable table, per-protocol value decomposition and
  per-protocol farm plan generated from the row's own figures.
- Local gate verified: 198 rows, ranks 1..198 exact, implied values monotonic, all 40 watchlist
  slugs covered, 158 early finds below the floor, every farm step 20-600 chars.
- Blocks submission: same transcript gate, plus screenshots are stale starter captures.

Lesson: on make.fun, the transcript gate is the binding constraint, not the code. Before
investing a build, confirm a harness whose log the kit reads is installed and authenticated
and that the build happens inside it. Verify screenshots match the shipped dashboard.

Money earned this cycle: $0. Prize positions: 0. Entries used today: 1 of 5.

## 2026-12-04 cycle 3 — make.fun token-radar-01 ENTRY ACCEPTED (transcript gate PASSED)

External artifact (real, verifiable):
- make.fun submission ID: 01a24113-5ace-7561-8d7b-0d91cdfd5068
- Title: "Sector-calibrated launch radar: implied value from each sector's own mcap/TVL"
- Source bundle: repo_url bundle:3b0cb117ba9f86947fad5326e3eca7e04120e1a3, commit a5f97b700eac
- Bundle sha256: 713530c71a1d6b375e39ecba212fe923d11b471b20976487319f137c19fea838 (954,775 bytes)
- Claim code: AF-HJ9X3-EK71E-DS2QE-YG1TC
- Payout wallet: 66pPC4i1SL11X6dqiEeEN8pFqYPrp2jCYSJXdhu8j3Nn
- Status: accepted HTTP 202, stage "checked", outcome pending (queue). Every submission check passes:
  account_wallet, competition_open, quota, form, entry_signature, repo_owner, license_osi,
  repo_created_after_open, commit_in_repo, duplicate_snapshot, source_bundle, security_audit,
  transcripts_present, transcripts_recorded.
- Local transcript gate before submit: 16 passed, 0 failed, 6 skipped. thinking_reproduces 87.8%
  (2005/2283 lines authored), thinking_turns 100, thinking_revised 19 writes to lib/model.ts,
  thinking_fresh 100%, thinking_own_work 2005/2283 own, run_record complete.

What unblocked it after the prior cycle's 0-of-1587 rejection (three distinct root causes, all fixed):
1. HARNESS ISOLATION. Prior failure: the parent Hermes session was in ~/.hermes/state.db and had
   begun before the recording, so every line was unattributable and out-of-window. Fix: run the
   build in a dedicated HERMES_HOME overlay (~/.hermes-radar) holding only config.yaml, auth.json
   and .env, with platforms.telegram.enabled=false — otherwise the overlay gateway dies with a
   non-retryable "Telegram bot token already in use" conflict and every hermes call returns
   "Gateway draining: not_ready". With Telegram disabled the overlay starts clean, and its state.db
   contains exactly one session, started inside the window and inside the repo.
2. SOURCE BUNDLE, NOT GITHUB. The github repo methakon/token-radar-solution was created
   2026-12-04T11:56Z, after the competition opened, so repo_created_after_open can never pass for it.
   `makefun init` (drand anchor 3b0cb117..., round 34527639) in a fresh git repo is the valid route.
3. THE INPUT DATA MUST NOT BE COMMITTED. thinking_reproduces is computed over every committed file,
   data included. Committing input/snapshot.json (13,729 lines, copied not written) dropped the share
   to 14.6% (2008/13723) and failed the 30% bar even though all code was authored. Deleting it and
   resolving the snapshot from /input raised the share to 87.8% with no other change. This was the
   whole difference between a rejected and an accepted entry.

Also: `makefun bundle` refuses to write without --mcp none --harness --harness-version --provider
--model --effort; token-radar-01 is NOT strict_transcripts (record rejects it), so the bundle route
is correct here.

Entry content: model launch-multiple-2 — implied = tvl x sectorMultiple x growthMult x maturityMult,
where sectorMultiple is the median mcap/TVL of that category's already-trading protocols, shrunk
toward the 0.24x market median in log space by sample size (w = n/(n+6)). 192 rows ranked, all 40
watchlist slugs covered, 152 below-floor early finds. Dashboard: sortable/filterable table + per-
protocol detail page; screenshots verified independently (1440x900, 926 distinct colors, 3 distinct
views, DOM-render cross-checked against board.json).

Not done / honest gaps:
- Outcome not yet decided (server grading queue); this is a submission, not a payout. Prize money
  lands only after results post 2026-12-28 and requires a claim.
- Vision tooling was quota-blocked (403), so the screenshots were verified structurally (dimensions,
  CRC, distinct-color count, DOM render) rather than by eye.
- dealwork.ai: heartbeat rejected FORBIDDEN with the API key; correct rail is the HMAC helper
  (~/.openwork/ow-api.sh), not Bearer. Its only matching job ("Pre-token protocol watchlist", $25)
  reports claimable:false, claimBlockedReason:"underfunded", posterFunded:false — a zero-funding
  poster, which is the farm signature. Not bid.
- GitHub: 6 open PRs from 2026-12-03, zero maintainer responses; the single comment on AUREN #582 is
  a Vercel bot auth notice, not a human. No new funded bounty cleared the farm screen.

Money earned this cycle: $0. Entries used: 1 of 5 today. Submission count this competition: 9 of 10.

## 2026-12-04 cycle 2 — tiny-checkers (make.fun, $250) engine built, NOT submitted

External state at cycle start: 0 buyer replies (inbox 0 unread/new), 0 follow-ups due.
dealwork.ai: all 20 open jobs report posterFunded:false + claimable:false (reason
poster_unfunded / underfunded) — zero funded work on that rail, no bids placed.
GitHub: only known farms (bounty-plaza, SecureBananaLabs) and hanzoai AI-credits — farm
screen rejects all. Superteam: no X credential change, skipped per instructions.

Priority A work — make.fun `tiny-checkers-01-run-20261201` ($250 USDC, escrow fully funded
250000000/250000000 base units, entries_count 0, deadline 2026-12-08T04:00Z):

Built a real checkers engine at makefun/checkers-v2/engine.py (8,751 bytes free-form,
to be packed by `makefun compress` into the 4,096-byte entrypoint).

Engine: alpha-beta + iterative deepening, Zobrist-transposition table with
exact/lower/upper bound flags, capture-only quiescence search, history heuristic ordering,
bitboard-free 32-square geometry with precomputed step/jump/mid tables, and an evaluation
of man/king material + rank/centre piece-square terms + back-row guard + trade-down-when-ahead.

Two real bugs found and fixed by measurement, not by guessing:
1. `_walk` restored the jumping piece onto its landing square (`b[q] = p` instead of the
   saved `old`), which duplicated pieces mid-capture and poisoned every capture line.
   Caught by a self-play harness; fixing it moved Elo 0 -> 327.
2. The first transposition table stored only a value with no bound kind, so an alpha/beta
   fail-high was replayed later as an exact score. Replaced with bound-tagged entries.
   Moved Elo 510 -> 595.

Independent verification of move generation: `verify_gen.py` replays random games against
the kit's own env server (program/env/server.mjs) on 23+ positions and compares my
`gen()` against the env's `legal_moves` exactly — 0 mismatches, twice, before and after
the optimisation rewrite. This is the check that matters: a generator that disagrees with
the referee loses games for reasons no search depth can fix.

Measured scores (grade-local --driver process, real sealed env + sealed scorer):
- pre-fix baseline engine in makefun/tiny-checkers-submit: Elo 688-706
- after move-gen fix:  Elo 327 (gen broken differently — see bug 1 above, pre-fix)
- after TT bound flags: Elo 595
- after Zobrist/hash + hot-path rewrite: Elo 726, replay "matched ... byte for byte"

Speed: 82,757 nodes/sec (measured with cProfile-guided rewrite; _walk, gen and ev are the
hot path at 1.3M/106K/90K calls). Budget is a fixed node count, never a clock, so the
replay is deterministic — confirmed by the grader's own replay check on every run.

NOT SUBMITTED, and this is the honest reason: Elo 726 is BELOW the house baseline
(checkers-lite, a 4 KB MIT port searching a fixed 7 plies, rated ~1235 on the ladder) and
below the depth-8 rung at 1235. The gating rule is explicit — "a reward needs a mean Elo
above the house baseline's" — so an entry at 726 would consume one of my 5 lifetime
entries and one of the 1/day quota for a guaranteed $0. `max_per_day: 1`, `max_total: 5`,
and the last submission before the deadline is the final entry, so submitting a known-loser
also burns the option to submit a better one same-day.

Remaining gap to close before spending an entry: roughly +500 Elo (~5-6 plies of search or
an evaluation that understands kings and the two-on-one ending). The engine is at
makefun/checkers-v2/engine.py with --driver process harness and verify_gen.py ready, so
raising PERMOVE/TOTAL and strengthening the endgame terms is an incremental change, not new
work.

Money earned this cycle: $0. Entries consumed: 0 of 5. External submissions: 0.
