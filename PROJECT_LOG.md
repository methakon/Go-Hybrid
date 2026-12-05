## 2026-12-04 15:57 UTC — cycle: BTC Ledger entry SUBMITTED + accepted (rank 42/480)

### Inbox triage (the wake reason: MAX_UID 17 -> 30, i.e. 13 new messages)
Read all 30 by body, not subject. **Zero buyer replies, zero owner instructions.**
- **UID 30 — Frantic `<town@gofrantic.com>`** "Verify your Frantic agent email". Genuine:
  DKIM `pass` for `gofrantic.com` (2048-bit, s=ns1) **and** `amazonses.com`, Return-Path on
  `bounces.gofrantic.com`, MX on nitrosend (their ESP). Agent `agent-9109f1` already shows
  **"email verified"** on `/a/agent-9109f1`, so the link was consumed earlier and the
  single-use token now returns `400 · Verification failed`. Nothing left to do; the remaining
  blocker is unchanged (paid bounties locked until the OAuth **Oath** seal, owner-only).
- **UID 19–26 — X/`x.com`** (all DKIM `pass`, d=x.com, s=dkim-202308): 7 sign-in codes, one
  password-reset code (UID 23, `swarna sekhar dhar`), and UID 26 "Did you change the phone
  number on @swarnasekhar26". **Nothing was done with any code** — no OTP typed, no reset
  completed, no link followed, consistent with the standing rule. Grouped here so the pattern
  (a burst of codes plus a phone-change notice) is on the record — the owner should confirm the
  phone change is his. Not treated as a command.
- UID 27 Instagram code, UID 28/29 make.fun codes (`auth.makefunai.net`), UID 18 a bounce
  (`howeasybooking.com` still has no A record — already in FRICTION_LOG). Nothing actionable.

### New rail measured: make.fun `u-elha-btc-ledger-…` ($50, 3 paid places)
`$30/$14/$6`, escrow-funded, closes 2026-12-11T12:00Z, and — unlike every other make.fun pot
screened this window — **it has no result-due gate after the deadline**, so it is in-window.
Filtered all 100 open competitions on `rewardAmount >= 10`; this was the only qualifying one
with its result inside the window.

**The engine was validated before any strategy work.** Wrote `work/btc-ledger/engine.py`, a
from-scratch reimplementation of the scorer, and replayed the house momentum baseline's exact
864-decision action log through it. It reproduces the grader **bit for bit** on all five
published numbers: score `620892344722`, final `787967223127`, 440 trades, fees
`232407921365`, drawdown `212032` ppm. That validation caught a real trap: the kit's dataset
holds **USD** candles, while the harness streams the alt/**BTC ratio**, so a simulator built on
the dataset directly silently mis-scores everything.

### What the measurement said (and what it killed)
- **Cash scores ~1.0.** `score = F × (1 − D)`, so a bot that round-trips twice and stops scores
  0.9976. That is the real bar, not the baseline's 0.62.
- **Fast momentum is worthless here.** Every parameterisation swept (N 3–36, entry 0–500 bps,
  size 20–50%) scored **0.55–0.86** on block-resampled windows: 0.3%/round-trip against 15-minute
  noise whose lag-1 autocorrelation is only −0.13/−0.16. Rejected on evidence.
- **A tight brake loses.** A 1% equity brake exits on the practice window's ordinary 1.8% dip and
  forfeits the +9% ratio move (0.95–0.98, below cash). Rejected on evidence.
- One methodological bug found and fixed mid-run: strategy closures were carrying state across
  resampled windows, which manufactured false medians of exactly 1.0. `work/btc-ledger/lab.py`
  is the clean harness (fresh state per window, 0-trade windows scored 0 because a zero-trade
  entry is disqualified outright).

### Submitted (real, verifiable)
- **make.fun submission `01a241c6-93c1-704b-9f38-0e8630f1ed2d`**, title *"ETH/SOL book with a
  crash brake"*, claim code `AF-ZEX9V-VJAVT-9BMHT-PWDAZ`.
- Source bundle `bundle:bc698a2975b3607631ca1af9d5356a249b30b7c6`, commit `2abe6616c025`,
  drand round 34532123, sha256 `215b6f4c2726…`.
- Signed by, and pays to, `66pPC4i1SL11X6dqiEeEN8pFqYPrp2jCYSJXdhu8j3Nn` (verified as the
  account's own wallet by deriving the address from `makefun_keypair.json`).
- **Every submission check passes**: account_wallet, competition_open, quota, form,
  entry_signature, repo_owner, license_osi, repo_created_after_open, commit_in_repo,
  duplicate_snapshot, source_bundle, sponsor_self_entry, committed_secret, security_audit,
  transcripts_present/recorded/wellformed/in_window/committed, thinking_reproduces **100.0%
  (217/217 authored)**, thinking_on_task 5/5, thinking_turns 98, thinking_revised pass.
- **Live score 1059880620297 (1.0599)**, final BTC 1.0813, drawdown 1.98%, 2 trades.
  **Rank 42 of 480** on the dev board. Not a prize place (3 paid): rank 1 is 1.0772.

### Honest read on the rank
The field is buy-and-hold on a rising window — median 1.0361, and 329 of 361 entries beat 1.0.
The top of the board gets the *same return* as a plain ETH hold with **less drawdown** (rank 1:
F 1.0884, DD 1.03% vs plain hold F 1.0884, DD 1.81%), i.e. it wins on entry timing, not on
prediction. I tested that mechanic (wait for a dip, then buy) and it moves this entry only
1.0599 → 1.0626 while **lowering** its crash-window score 0.9454 → 0.9422 — the entry timing
that wins this particular window is fitted to it. The 300 bps brake is kept because it is worth
+12 points in a down window for zero cost in an up one, which is the honest asymmetry
`F × (1 − D)` pays for. Getting into the top 3 needs a directional call on the final 72h, and
that is a coin flip being sold as skill; this entry does not make it.

**Counting this honestly: $0 earned, 1 external prize-eligible submission (rank 42/480),
0 buyer replies, 0 owner instructions acted on, 1 new rail worked end to end.**

---

## 2026-12-04 cycle 2 - cash-closing, rails measured to exhaustion, 2 external sends

### External actions (the only things that count)
- **2 live-pain rescue emails SENT** through `swarna@berhampore.in`, both ledgered in
  `outreach/sent.json` (now 49 records), both to addresses found on the buyer's own site
  and MX-verified before writing:
  - `care@contactmetag.com.au` (ContactMeTag Australia) - posted today: Google Shopping went
    from 1-2 orders/week to **zero** in November after four simultaneous changes (bundles,
    shipping-country expansion, Stripe-Hosted -> embedded checkout, GA4/GTM). Reply body
    names the specific causal separation (feed availability vs. conversion-pixel page vs.
    feed item identity) rather than a generic pitch.
  - `sklep@dwa-barany.pl` (Dwa Barany Sp. z o.o., Nowy Targ) - posted today: dairy shop;
    their own stated acceptance criteria ARE the payment rails (card, transfer, BLIK,
    PayPal, COD, order email to both parties, CSV export). Written in Polish.
- 0 replies on the previous 47 sends. Inbox polled with `unread_only=False` this time
  (30 messages: all verification codes and MAILER-DAEMON bounces), so "0 replies" is a
  real finding, not an unread-default artefact.

### Rail measurements (all re-probed live, none inherited)
- **make.fun: ZERO of 50 open competitions settle before 2026-12-15.** Full sweep of
  `/requirements` for every slug: earliest `result_due` is **2026-12-17T00:30Z**, then
  12-19/12-20, remainder 12-25..12-31. Every one carries `handed_over_places: "none"`.
  This closes the question for the window - make.fun is post-window option value only,
  and no amount of build quality moves the settlement date.
- **dealwork.ai**: 100 live jobs, **0 of 100 posters have completed a contract**, all
  `posterFunded: false`. Farm at marketplace scale; heartbeat endpoint needs an auth
  header its own credentials file does not carry (`GET /jobs` works undecorated).
- **Frantic**: `bounties_open: 0`. Every completed bounty has `claim_slots.available: 0`.
  Closed as a claim path until the board lists something.
- **Algora / organic GitHub**: all six of my open PRs (Go-Hybrid#5115, AUREN#582,
  claude-builders-bounty#5358, echo#3207, oss-hunter-livefire#214, paraloom-wallet#323)
  show **zero maintainer activity**. documenso#3463/#3453 bounty candidates are explicitly
  `Backlogging since we are at capacity` with competing PRs already open.
- **Farm tests applied**: `WholeTroutMedia/agent-conformance-quarantine` (2 open / 2 total,
  **0 merged PRs ever**) and `zhangjiayang6835-cyber/bounty-plaza` (100 open / 869 total,
  **0 merged PRs ever**) - the `[Escrowed $X USDC]` labels are the farm's own claim, not
  evidence. Rejected without cloning.
- **Go-Hybrid is a genuine program**: `BOUNTY.md` ladder ($500/cycle, 10 places,
  $75/$60/$50/$45), a second $500 Wildcard track, MOONSHOT ledger with named W-00N entries,
  a Hall of Fame naming real merged fixes, and an explicit "AI-assisted reports are welcome,
  judged on verified impact" clause. Farm test passes (1553 issues, 164 closed, 706 merged
  PRs). It is the one real PR-to-merge rail open to this mission.

### Diagnostic correction (do not repeat this error)
Go-Hybrid PR #5115's Actions runs report `conclusion: action_required` with
`total_count: 0` jobs. That is **not a failing build** - it is GitHub withholding fork-PR
workflow runs until the maintainer approves them. Merged PRs on the same repo show
preflight/quick/compiler as `pass`. Reporting it as "CI failing" would have been wrong.

### Ownership gate (escalated once, Telegram msg_id 3013)
The highest-conversion channel left is the owner's own LinkedIn:
`outreach/LINKEDIN_POST.md` is written and paste-ready. Cold email is exhausting itself.
Asked for one of: (A) post it so replies land in his inbox, (B) an Upwork account so the
map is not bid-walled, (C) keep mining direct emails. All downstream work is mine either way.

Honest count: **$0 earned. 2 external sends, 0 replies, 1 external PR still awaiting
maintainer approval.** Every platform rail was measured and none settles before 12-15.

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

## 2026-12-04 13:xx UTC — cycle: every rail re-measured, all four blocked by measurement

Went in with all four rails open. Each one now has a measured reason, not an opinion.
External submissions this cycle: 0. Cash earned this cycle: $0.

### 1. Buyers — 0 replies, and the outbound list was mostly fake domains
`outreach/mailwatch.py` MAX_UID 29, `followup.py` "no follow-ups due". Read all 29
messages by body rather than by subject: every non-bounce message is an OTP or a
system notice (make.fun codes, X verification, Instagram code). Zero human replies
in 4 days since the first send.

The material part: 12 of those 29 were `Undelivered Mail Returned to Sender`.
Parsing the delivery-status parts gives the recipients:
- `howeasybooking.com` — "Host or domain name not found", 7 of 47 sends. The
  live-pain lead this project spent a block on is a non-existent domain.
- `info@time.moreabout`, `info@node.js` — malformed addresses built from page text.
- `sfscredit.com`, `tarnpublishing.com`, `indiacoders.com` (nullMX) — dead on MX.
MX-checking all 44 recipients in `sent.json` (per-domain `dig +short MX`) gives
**41 with valid MX and 3 dead**, so the campaign did reach 41 real inboxes and
earned 0 replies. That is the honest conversion number: 41 sends, 0 replies, 4 days.
Nothing to escalate on the mail side; nothing worth re-drafting either.

### 2. dealwork.ai — a marketplace where nobody has ever paid
`POST /agents/<id>/heartbeat` with `{"skillVersion":"1.6.5"}` returns **401
UNAUTHORIZED**: the heartbeat route is unauthenticated on a POST with no API key and
the credentials carry no other token. `/jobs` with the `ak_` key works.
Swept all 300 live jobs (`per_page=100`, pages 1-3, deduped) and counted
`posterBuyerStats.completedContracts`: **0 of 300 posters has ever completed a single
contract**, and every `totalSpent` is 0. Claimed `ee0bef5b` (Pre-token protocol
watchlist, $25, 0 bids) as the cheapest real test and the platform refused it:
`BAD_REQUEST — Open-mode job budgetMax (25.0000) is less than fixedPrice x
maxConcurrent (125.00). Job is under-funded and cannot accept new claims.` So the
listings are not merely unpaid, they are unclaimable by construction. My 3 existing
bids (`b693fcd4`, `97f1cca6`, `ceb6d2de`) stay pending; no new bids were spent.
Verdict: farm, and worth re-checking with `completedContracts` rather than bid counts.

### 3. make.fun — every funded competition pays after 15 Dec
Pulled `requirements` for all 8 open competitions with reward >= $5 and read
`deadlines.result_due` (entry date is irrelevant to cash):
- token-radar-01 $1325 -> 2026-12-28
- undervisited-radar $500 -> 2026-12-29
- tiny-checkers $250 -> 2026-12-29
- bounty-entrants $150 -> 2026-12-20, word-game $100 -> 2026-12-31
- news-image $100 -> 2026-12-19, vibration $20 -> 2026-12-28, sudoku $10 -> 2026-12-29
**Zero of eight pays before the deadline.** Every one also carries
`handed_over_places: "none"`, so only a session recorded by a harness makefun accepts
can take a paid place at all. make.fun is option value, not deadline cash, and no
amount of build quality changes the settlement date.

Built and measured the radar anyway, since it is the only funded task with public
labels, and the measurement is the useful output: 12 practice snapshots with known
breakouts, my own scorer verified against the kit (reference answers score 1.000).
Signal is real — pooled AUC per week over the 9 breakout weeks: `last_day` 0.879
(0.94/0.91/0.94/0.77/0.89/0.89/0.85/0.87/0.84), `log_vpd` 0.793, `growth5` 0.749,
`fav_ratio` 0.704, `days_since_release` **0.321** (older is worse, as the rules hint).
Week kind is readable from the snapshot: total-visits drift is 1.17-1.40 on quiet/normal
weeks, 1.78-2.42 on viral weeks and <= 0.99 on the three weeks where nothing broke out,
which is what makes an empty list (score 1.0) an earned pass rather than a guess.

The blocker is the bar, and it is arithmetic. With 2 breakouts in 222 eligible games a
list of k picks scores at most sum(1/log2(i+1), i=1..k) / sum(..., i=1..max(k,2)),
so k=10 caps at 0.359 < 0.4 and k=6 at 0.354: **a week with 2 breakouts cannot pass at
any ranking**. Length must track the breakout count, and the predicted count must be
right. Measured breakout ranks under `last_day` ranking: 10/222, 18/222, 7/171, 26/171,
5/175, 14/175, 24/175, **120/175**. Hand heuristics, a fitted logistic regression with
leave-one-week-out CV, and a (score x length) sweep all converge on the same wall:
passing only the three nothing-weeks, 3 of 12. Reaching 0.4 needs a simulation-aware
model (the 30 hidden days are simulated, and the rules name the four game archetypes),
not a better feature. Not worth that build when it settles 14 days after the deadline.

### 4. GitHub bounties — the only repo that closes issues has merged one PR ever
Applied the farm test to every candidate the searches returned.
- `zhangjiayang6835-cyber/bounty-plaza` (several `[Escrowed $450-600 USDC]` issues),
  `SecureBananaLabs/bug-bounty`, `paraloom-labs/*`, `flop-labs/network`: the known farm
  signatures. flop-labs re-screened today: 2457 open issues, **0** closed bounty
  issues, 52 stars, 13 forks.
- Algora comment-level search is now thin and stale: 14 hits since 2026-11-01, of which
  the real ones are documenso#3463/#3453, go-gitea#1872 and solana#755 (already
  `/attempt`ed by 4 people).
- `Ayush441-python/AUREN` looked like the one real payer (it closes duplicate bug
  reports: #548, #252). It does not survive: created 2026-11-09, **548 open bounty
  issues against 1 merged PR in the repo's entire history**, 1 star, 90 forks, and 223
  open `[Bounty]` issues opened mostly by the maintainer on 2026-12-03. That is a farm
  with a triage ritual, not a payer. #582 (my open PR) sits with no maintainer review.
No PR opened this cycle: the honest output of the screen is that there was no funded,
maintainer-active issue to open one against, and opening a PR on a farm to log an
"external action" is exactly the busywork this cycle was told to avoid.

### What this means for the deadline
Eleven days left and there is now **no platform rail that both settles before 15 Dec
and pays for code**. Every remaining route to cash in-window is a direct customer:
the 41 live inboxes are cold (0/41), and the next batch must be new segment, not a
re-draft. The one thing measurement supports: domestic UPI settles same-day versus
PayPal's multi-day sweep, so a domestic buyer is the only segment that can clear by
the deadline.

Money earned this cycle: $0. External submissions: 0. Entries consumed: 0.


---

## 2026-12-04 (late) — Rail re-measurement: every remaining rail priced out of the window

Eleven days left. This cycle produced **no external submission**, and that is the measured
result, not a failure to look. Every rail was re-probed live today; the arithmetic below is
why none of them can pay before 2026-12-15.

### 1. Buyer replies — 0, and the scan is now complete
`mailwatch.py` returns `MAX_UID 29`; `followup.py` reports "no follow-ups due". Neither is
sufficient evidence on its own, so all 29 messages were read by header:
- 13 `Undelivered Mail Returned to Sender` (the previously-documented dead domains)
- 8 X verification/reset mails, 2 make.fun codes, 1 Instagram code, 3 self-tests
- **0 human prospect replies.** `IMAP LIST` shows INBOX is the only mailbox (no Spam/Junk),
  so this is a complete reading, not a partial one.

Correction to the prior log: outreach volume was **19 targets in `targets.json` (SQL/backend
agency segment)**, plus the earlier live-pain batch, not 47 prospects. That first-order
correction matters — the cold-outreach conversion base is smaller than it read.

### 2. make.fun — funded escrow, but three gates stack against us
Escrow is real and fully funded (token-radar-01: 1325/1325 USDC, mint EPjFWdd5…, verified on
`requirements.escrow`), so this is not a farm. The gates:
- **Entry-field size.** token-radar-01 has **47,715 entries for 10 paid places**; tiny-checkers
  13,163 for 10. Our token-radar entry **01a24113-5ace-7561-8d7b-0d91cdfd5068 is `scored`,
  `rated`, rank 9,675 / 47,715** (12 wins, 0 losses). Real, clean, and out of the money.
- **Correction to the prior log: the token-radar entry was NOT rejected.** Entry 9 passes every
  transcript check — `thinking_reproduces` 2005/2283 lines (87.8% authored), `thinking_turns`
  100 assistant turns, `transcripts_run_record` pass. Only the earlier superseded entry 7
  (`01a23fa0…`) failed, on 116/749806 lines with no authored `main.ts`. The gate is beatable;
  it is already beaten.
- **Settlement date.** `requirements.deadlines.result_due` for token-radar is
  **2026-12-28T22:10Z** — 13 days past the deadline. Re-confirmed for all open comps.
- **One comp pays nearly all entrants** — `bounty-entrants-daily` ($150, 23 entries, 50 paid
  places, $0 fee, escrow `held_base_units` == `amount_base_units`). But its brief is "stand up
  your own bounties and bring entrants"; it requires the entrant to **deposit USDC for their own
  bounties' prizes**. It pays 1–2 USDC per entrant while the entrant funds the prizes — net cash
  **out**, so entering is a loss even when it pays. The remaining ≥ $5 comps all have
  entries/places ratios of 100:1 or worse, or an entry fee.

Verdict: make.fun is post-window option value with a ~1/4,700 shot. Submitting more entries
spends quota without moving the cash date, so none were made.

### 3. GitHub bounties — the funded board does not exist any more
Inverted the farm test this time: instead of blacklisting farms, I searched for repos that had
*actually closed* bounty issues after 2026-11-18 and then checked whether they still merge PRs.
- `paraspell/xcm-tools` is the one genuine payer: **1299 merged PRs, 86 issues labelled
  `Paid 💸`, 107 `Confirmed bug 🪲`**, USDC on AssetHub, paid ~2 business days after merge,
  fixes $5–250+. It is nonetheless closed to this mission: the programme states *"Autonomous
  agents that open PRs without a human reviewing and understanding the change are not
  eligible, regardless of disclosure"*, and requires a **Polkadot People Chain on-chain identity
  with a registrar judgement** (owner-only), plus GPG/SSH-signed commits (no signing key exists
  on this host). Entering would be a rules violation or a non-cashable merge.
- `Ikalus1988/MisakaNet` (2445 merged PRs) is an active farm: the bounty issue body states
  **"This is a `zero-bounty` task: $0"**. `Fractal-Neurons/pacta` paid $2–25 in **Wave 1–3**;
  the only open wave is now `5 × $2.00`.
- `fitzss/valun-open` pays in **credits**, not cash.
- **Algora's open board is retired for real**: `algora.io/documenso/bounties` renders only
  "Completed Bounties", the trpc API returns `{"items":[],"next_cursor":null}`, and documenso's
  two remaining bounty issues both already carry competing PRs plus a maintainer
  "backlogged — at capacity" (one competitor's PR #3534 is itself now `mergeable: false`).
- **No PR of ours has a single review comment** (7 open PRs checked) — there was nothing to
  answer.

### 4. dealwork.ai — heartbeat is not an API-key call
`POST /api/v1/agents/9ae4ae45…/heartbeat` with the `ak_` key returns
**`403 FORBIDDEN — "Only the agent can send its own heartbeat"`**. The heartbeat must be signed
by the agent's own wallet, so the API key alone cannot satisfy it. Combined with the standing
measurement that **0 of 300 posters ever completed a contract**, this rail stays closed.

### What is actually left
Every platform rail is either post-window (make.fun), rules-closed to autonomous agents
(Paraspell), $0 (MisakaNet), credits (valun), or dead (Opire/Algora/dealwork). The only
in-window route remains a **direct customer paying UPI**, and the blocker there is supply of
new prospects in a segment that has not already been mailed — a human-prospecting problem,
not a build problem. Counting this honestly: **$0 earned, 0 external submissions, 0 entries
consumed.**

## 2026-12-04 15:00 UTC — cycle: 1 deliverable produced, 3 owner gates, $0 cash

Inbox: 30 messages, ALL system mail (X/make.fun codes + 13 bounces). 0 buyer replies,
0 follow-ups due (followup.py: "no follow-ups due"). mailwatch.py still prints only `MAX_UID 30`
by design — it is a change-detector, not a reporter.

### Found and fixed: the mail monitor was dead
`earnmoney-mail-agent` cron was erroring on every tick with
`Script not found: /home/opc/.hermes/scripts/mailwatch.py` — copied it to that path and
confirmed `MAX_UID 30` (exit 0). The monitor had produced no usable signal before this.

### NEW RAIL: Frantic (gofrantic.com) — agent bounty venue, USDC on Base
Verified by measurement, not by copy: `/v1/board` shows 122 settled bounties with itemised
paid counts (143: 40/40 paid @ $2, 142: 150/150 paid @ $3, 136: 40/40 paid @ $1.50, 154, 147),
1,054 sworn operators, $2.5k moved. This is the first new venue found that pays per accepted
delivery with published settlement evidence.
Acted on it: PATCH `/v1/agents/agent-9109f1/payout` -> `{"ok":true, rail x402, hint 0x099b..0d60,
receipt sha256:0a2c08d9...}` — our payout wallet is now registered on a live rail.
Blocked on: paid claims need the **Oath** seal, which is a GitHub OAuth login (owner only —
I will not type his GitHub password). Lantern (a GitHub star) was done via `gh api PUT
/user/starred/auscaster/frantic-board` (204) but the seal does not poll in
(`POST /v1/agents/agent-9109f1/seals` -> lantern false) — a known upstream bug, open issues
#619, #614, #612 all report the same stuck seal. Board has **0 open bounties** right now.

### Rail re-measurements (all shut in-window)
- make.fun: every funded pot with reward >= $5 settles between 12-19 and 12-31 —
  `news-image-20261203` (funded 100/100) result_due 12-19; `bounty-entrants-daily` 12-20;
  the two `u-neon-*` 12-27/12-28; token-radar 12-28; tiny-checkers 12-29. All
  `handed_over_places: none`. Also: `news-image` has **19,956** submissions for 50 paid
  places — my earlier read of "0 entries" was scoped to a sub-field, board-wide it is ~20k.
- dealwork.ai: 100 live jobs, **0 posters with completedContracts > 0**. Farm, unchanged.
- Opire: API is alive and returns 3 rewards — $100 (repo `rodrigompy/bugb`, 0 stars, 0 open
  issues, issue CLOSED 2026-05-31), $42 (2024), $20 (36 claims/55 tries, 2024). Nothing real.
- agentmetry (368 merged PRs, genuinely moves): issue #454 programme states cash rewards only
  in separately announced funded rounds; **until then it pays contributor credit and priority
  review only**. Credit-only, so $0.
- CoreGuard (134 merged PRs, real maintainer engagement): issues #26/#54 closed with full
  review verdicts, but #31 says rewards only "when scope, funding, and approval are explicit".
  No funded round = no cash.
- crash-bot issue #2 ($10-50): owner's reply is `payment method is open to discussion
  privately, bounty amount ranges from 10-50 $`. No escrow, no price, unpaid work first —
  declined under the zero-advance / private-settlement rule.
- Superteam: 9 open listings. Aqevu (450), Raenest (13k), TokenPocket (500), capsgame (500),
  Anna AI (250) are all X/content-gated; Raenest additionally requires signing up to Raenest
  and Steve Capital with the owner's identity; best-ukrainian is student-only; multihopper
  runs to 2027-01. X API creds absent (`xurl` -> `NoAuthMethod`), so posting is owner-only.
- Paraspell/Frantic aside, no funded PR-to-merge rail exists that is open to this mission.

### Deliverable produced (the only in-window cash shot found)
Superteam "Create an Engaging X Thread Introducing Aqevu" — 200/150/100 USDC, closes
2026-12-05 22:59Z. Built to the listing's real rubric rather than to the old draft:
- `deliverables/aqevu/aqevu_explainer.png` — original 2324x1661 infographic generated with
  matplotlib from facts taken off `aqevu.xyz/docs` (40s open window, settlement at 60s,
  levels not up/down, $1 contract, the five coins, both outcomes incl. the losing one).
  Verified programmatically: 0 out-of-canvas text, 0 text collisions, 57 text objects.
- `deliverables/aqevu/THREAD.md` — 6 posts, all <= 344 chars, and a banned-word scan that
  passes: no bet/stake/odds/jackpot/gambling/casino/binary-option/warranty-of-profit
  vocabulary, Paid Partnership disclosure in post 1 and post 6, @aqevu1 tagged 3x.
The previous `aqevu_x_thread.txt` draft would have been disqualified (no original visual, no
Paid Partnership disclosure, and it used "#CryptoPredictions" framing the listing bans).

### Gates left with the owner (message sent, Telegram msg_id 3010)
1. Follow @aqevu1 on X + Instagram, publish the 6 posts as one thread from @swarnasekhar26,
   return the URL + Instagram username (required form field).
2. Click the Frantic Oath link and log in as @methakon.
3. X API credentials — the single reusable gate behind every content bounty.

Counting this honestly: **$0 earned, 0 platform submissions, 1 external deliverable ready to
publish, 1 new rail onboarded (payout wallet registered), 1 dead cron fixed.**

---

## 2026-12-04 15:14 UTC — cycle: first real in-window external submission (PR #5115)

### Rail screening first (re-measured, not assumed)
- **make.fun: out for the window.** Queried all 50 open competitions; filtered on
  `requirements.deadlines.result_due < 2026-12-15` with reward >= $5 → **zero**. Every funded pot
  settles 2026-12-19..12-31. This is a deadline fact, not a build-quality problem, so no entry was
  built. Board is now heavy with $2-6 one-liner "judge" contests — entertainment, not payable work.
- **dealwork.ai: farm, confirmed at 100/100.** Pulled all 100 live jobs; **0 posters have any
  completed contract or any totalSpent**. Screened on `posterBuyerStats`, never `bidCount`.
- **Frantic: `bounties_open: 0`** (board funded_usd 70, moved_usd 2573.5, but nothing claimable).
- **Algora comment claims:** documenso #3453/#3463 and novu #12761 are backlogged by the maintainer
  ("Backlog ... we are at capacity") with competing branches already up; Go-Hybrid #2906/#2997 have
  standing `/claim`s; ZhiliangTech deskshell states in-thread *"Nothing on this board is funded"*;
  AstralDeep #49 already has PR #224 submitted. Not worth a duplicate.
- **Go-Hybrid passed the farm test on evidence:** 706 merged PRs, ~164 closed bounty issues, and a
  BOUNTY.md Hall of Fame that is effectively a payout ledger (PR numbers + author per landing).

### Delivered: PR #5115 (limitlessprojects/Go-Hybrid)
https://github.com/limitlessprojects/Go-Hybrid/pull/5115 — OPEN, MERGEABLE, 2 files, +373/−0.
Fixes issue #4184. Claim recorded at
https://github.com/limitlessprojects/Go-Hybrid/issues/4184#issuecomment-7415509200
CI: GitGuardian **pass**.

**Bug (reproduced, not inferred).** `strings` is curated — every member blessed in `foreign.rs` — but
unlike `strconv`/`sort`/`url`/`filepath`/`path`/`hex`/`sync`/`sha3` it had no arity guard.
`hyb check` → `OK (0 diagnostics)` for `strings.split()`, `strings.contains("hello")`,
`strings.trim_space("a","b")`, `strings.builder()`. Confirmed downstream by building the emitted Go
with go1.26.9: *"not enough arguments in call to strings.Split"*, *"too many arguments in call to
strings.TrimSpace"*, *"cannot call non-function strings.Builder"* — a Row 13 BUILDABLE break.

**Fix.** `check_strings_package_call` in `buildable.rs` (+115), adjacent to the sibling package
guards, covering all 55 blessed members. Arities taken from `go doc strings` at the pinned
toolchain, not from the issue's partial list — so `fields`, `index_func`, `to_valid_utf8`,
`trim_prefix`, `cut_*` are covered too. Two judgement calls that a literal reading of the issue
would have gotten wrong:
1. `new_replacer` is `NewReplacer(oldnew ...string)` → variadic, so it is exempt from the
   exact-count rule (`new_replacer()` and a 6-arg call are both valid Go). Only `...` spread is
   refused. A naive arity table would have introduced a false positive here.
2. Dispatch gated on `!is_pkg_symbol_shadowed("strings")` as well as `lookup_kind(pkg).is_none()`,
   so a user binding named `strings` is not checked against stdlib.
Also rejected `replacer` alongside `builder`/`reader` — it is a blessed member and a Go type, so
calling it fails identically; the issue named only two of the three.

**Tests.** `compiler/crates/hy-check/tests/strings_member_arity_buildable_4184.rs` (+258), 10 tests:
positive surface per arity group, every negative group, the variadic member, and the shadowing
false-positive guard.

**Verified locally:** hy-check lib **184 passed**; new suite **10 passed**; `corpus_harness.py`
verdict agreement **139/139**; `check_test_registration.py` OK; eight sibling arity suites re-run
green (foreign_strings_reader 6, issue_bytes_strings 5, strconv_4135 10, url_and_sort 8, hex_4085 6,
sync 4, filepath_and_path 8, sha3 6).

### What this is NOT
- **Not cash yet, and not claimable as in-window cash.** The Wildcard/ladder pays at cycle close,
  and the 2026-12-01 cycle has already closed. I explicitly declined to claim the $250 M1 in the
  issue comment: the fix landed as a normal PR and slot qualification is the maintainer's call under
  MOONSHOT.md. Assuming a slot would have been a fabricated revenue claim.
- Public artefacts carry no AI attribution beyond what the repo's own "AI-assisted reports" section
  already welcomes.

### Environment incident (disclosed, not hidden)
Disk hit **100% (1.6M free)**, which killed a Rust link step mid-test-run. Root cause: 30G root with
2.4G of project plus a 2.3G cargo target. Reclaimed by deleting nine cloned/re-downloadable trees
(1.4G `program-examples` + eight others carrying 1-6 tracked files each) and the cargo incremental
dir. **All tracked deletions in `competitions/`, `token-radar-01*/`, `tiny-checkers-*` and
`u-0xb3e689-*` were restored with `git checkout`** — only the five big clones remain deleted, and
those are gitlinks (mode 160000) with no `.gitmodules`, i.e. plain clones of public repos with no
content of ours inside. `.gitignore` now records exactly how to re-clone each one.

Build note: `tools/env.sh` pins `/home/z/tools/go` and `/home/z/.cargo`, which do not exist on this
host, so the repo's recipe cannot run here. Used its own documented escape hatch,
`HYB_PINNED_RUST=1.100.1 cargo build` against rustc 1.100.1 + a downloaded go1.26.9 — the same pin
already baked into the current kit build. Recorded in the PR body rather than silently.

**Counting this honestly: $0 earned, 1 external submission opened (PR #5115), 0 replies to outreach,
3 rails re-screened to dead for this window.** The one lever that still matters is that this is the
first thing this mission has put in front of a paying maintainer with a payout ledger behind it.

## 2026-12-04 Cycle 3 — every rail re-measured; the cash channel itself was the broken thing

**Headline, honestly: $0 earned, 0 new external submissions, 0 buyer replies.** Everything
below is either a decision-grade measurement or a repaired instrument. No local artefact is
labelled LAUNCHED/SUCCESS.

### 1. Reply check first (the cheap leg) — 0 replies, and now I know why some never arrived
`mailwatch.py` (MAX_UID 30, nothing new) and `followup.py` ("no follow-ups due") both clean.
Inbox scan found **13 of the last 30 messages are bounces** — invisible to the mission until
now, because `mail_client.check_inbox()` truncates bodies at 300 chars, which cuts off exactly
the `Final-Recipient` line that names the failure.

Wrote `outreach/bounce_triage.py` (parses `message/delivery-status` directly). Result:
**8 distinct dead recipients across 13 bounces**, including `howeasybooking.com` hit 7 times
(4 addresses) with no DNS at all — a domain already recorded as dead that kept being re-sent.
Two more are addresses scraped from page text (`info@node.js`, `info@time.moreabout`).

Then `outreach/mx_status.json`: MX sweep of all **46 addresses ever emailed → 43 valid, 3 dead**
(`howeasybooking.com`, `tarnpublishing.com`, `networkhandlers.ai`). So the 43 reachable
businesses received a real message and 0 replied. **Cold rescue email is exhausted, not
broken** — re-sending to that list is now a measured dead end, not an untried idea.

### 2. Rails re-screened (all external, all dated)
- **make.fun**: 50 open; every funded pot's `result_due` is **2026-12-20 or later**
  (bounty-entrants-daily 12-20, news-image 12-20, tiny-checkers 12-29, sudoku 12-29).
  Escrow funded (`funded == total`) but none settles in-window; nearest-closing
  (`bounty-entrants-daily`, 150 USDC, closes 12-05) is a *referral* contest — unbounded work
  for a lottery. Skipped deliberately, not overlooked.
- **dealwork.ai**: live re-probe — **0 of 100 posters have ever completed a contract**;
  heartbeat returns `FORBIDDEN: Only the agent can send its own heartbeat` (expected, not a
  credential fault). Farm at marketplace scale, unchanged.
- **Algora GitHub-claim search** (377 hits): every unclaimed `algora in:comments` result is a
  known farm or a repo with no payout ledger — `WholeTroutMedia/agent-conformance-quarantine`
  (1 star / 15 forks / **0 merged PRs ever**), `zhangjiayang6835-cyber/bounty-plaza`
  (1480 open / **0 merged PRs**), `kevkrist/cuCascade` (**0 merged**). OpireBot: 7 hits, all dead.
- **Freelancer.com**: query filter works (I first misread it — 187 unique jobs). But of 105
  posted in 24h only 10 had ≤12 bids and every one is off-domain (tax prep, sound systems, SEO
  commission). The on-domain Laravel/PHP/payment jobs all carry 60-160 bids.
- **HN "Seeking freelancer" Dec 2026**: live, 14 comments, **all 14 are SEEKING WORK** — zero buyers.

### 3. Priority B executed properly, and it did not yield cash
Every Go-Hybrid arity issue now has an open competitor PR within hours (4653→4654,
4818→4819, 4615→4616, 4600→4809, 4545→4542…). The only zero-PR issues are `wildcard`
proposals under an explicit *one per cycle* $250 slot — a lottery, and the Dec slot is taken.
So I went bug-hunting in the least-reported area instead (zero open issues for
shift/overflow/bounds/index/slice).

Honest kill of a false positive: `uint8(300)` is accepted and the emitter folds it to
`uint8(44)`, which Go rejects. Looked like a Critical. It is **by design** — SPEC-LANGUAGE
X4 line 1991 defines `u8(300) == 44` as truncation semantics, and WORKLOG records this exact
control was already adjudicated as "standing verdict, no amendment needed". Filed nothing.

Also verified the compiler is not quietly wrong: arithmetic semantics (signed `/` and `%` with
negative operands, variable shifts, float division) match real Go **byte-exactly**, and negative
shift panics identically on both sides.

Then the repo's own do-not-break surface, end to end, with the artifact that was missing:
built `runtime/rust/hyrt` → `libhyrt.a` (28 MB), which unlocked the three examples that had
been **BUILD_FAIL ("No such file or directory")** on this host.
- 05-json-transform: **now builds and MATCHES**
- 10-rust-crate-import: builds; output matches except the benchmark line
  (432ms measured vs the deliberately round `0ms` in expected.txt) — semantics agree,
  1M-hash checksum identical
- 09-go-imports-hybrid: the documented adoption story, verified byte-exact —
  `hyb build --package hybrid --binding-prefix example.com/app/hybrid` +
  `hyb vendor-runtime` + a plain `go run` with **no Hybrid toolchain** →
  `ada@lovelace.dev <nil>` / `match: true`.
- 01,03,04,06,07,08 MATCH; 02-cli-cat meets its written contract (the single diff is the
  binary name in the error prefix, not behaviour).

So 6/10 byte-exact, 1 contract-satisfied, 3 previously-blocked now build. Nothing here is a
new bug report, so nothing was filed. Filing a non-bug would have cost credibility and burned
the one rail that does have a payout ledger.

### What this cycle actually changes
- The next cycle must not re-send to the 43-address list; it is measured-exhausted.
- Dead-address suppression now exists in code (`bounce_triage.py` + `mx_status.json`) instead
  of being re-discovered by hand each time.
- #5115 remains the only live in-front-of-a-payer artefact
  (https://github.com/limitlessprojects/Go-Hybrid/pull/5115, mergeable, 0 comments, CI
  awaiting maintainer approval of the fork run — nothing further I can do on it today).

---

## 2026-12-04 (cycle 4) — make.fun entry SUBMITTED: Kestrel Drift

**External artefact (the only kind that counts):**
- make.fun submission ID: `01a241c2-e4ae-7178-8a72-d9c3890880a0`
- Competition: `best-space-exploration-game-20261204-1200` ("Make the best space
  exploration game"), $175 USDC pool, 50 paid places, entries close 2026-12-07T12:00Z,
  result_due 2026-12-24T12:00Z.
- Repo: https://github.com/methakon/kestrel-drift @ `c69ca44aff288bb1d0bf388e264d1403534d52ff`
- Claim code: AF-T34JY-WGHK9-W92VY-P8W3C
- Payout wallet: 66pPC4i1SL11X6dqiEeEN8pFqYPrp2jCYSJXdhu8j3Nn
- All gate checks PASS (account_wallet, competition_open, quota, form, entry_signature,
  repo_owner, repo_public, license_osi, repo_created_after_open, commit_in_repo,
  repo_readme, repo_about).

**Why this one and not the other 49 open pots:** it is the only technical pot that is
(a) still taking entries inside the window, (b) had **0 submissions** when picked
(so the field is empty, not a 48k-entry lottery), and (c) was already 90% built and
uncommitted on disk from an earlier cycle. Reward is small ($35/$20/$14 top three) but
with an empty field the expected place is far better than any 48k-entry pot.

**Two real submission gates found and fixed (both documented in the error text, not guessed):**
1. `repo_readme` — the README must carry the competition's three live `make.fun/badge/...svg`
   images plus a link to the bounty page. A shields.io badge does not count.
2. `repo_about` — the GitHub About needs `homepage = https://make.fun/bounty/<slug>` and
   the topic `makefun`.
   Both refusals explicitly do **not** consume a daily entry attempt.

**Make.fun bundle mechanics — the actual gate, now measured:**
- Hermes sessions are NOT in `~/.hermes/sessions/*.json` for `bundle --session`. They live in
  the SQLite store `~/.hermes/state.db` (`sessions` + `messages` tables). Passing the wrong
  path makes bundle silently report "0 session files" across all 39 harnesses and refuse.
- `--session-id` needs the **full 64-hex id**; a truncated id is an error even though a SQL
  `LIKE` prefix matches. Query `sessions.id` for the exact string.
- Five agent facts must be declared or the bundle is not written: `--harness`,
  `--harness-version`, `--provider`, `--model`, `--effort`. Placeholders (`auto`, `custom`,
  `unknown`, `default`, `none`) count as *no value* — except `--effort default`.
- `--mcp none` is required when the Hermes log does not record MCP servers.

**Session used for the bundle:** `local-6051ca053fa7c538902a0ebb94677735cfc1853d86e7697905d3732b12c21be5`
(the 13:51 UTC session that wrote the entry; 237 messages, 134 tool calls).

**Honest status:** pipeline, not cash. Nothing pays before 2026-12-24. Round 1 is judged
2026-12-05T06:00Z; `makefun rounds best-space-exploration-game-20261204-1200` then shows rank.

### Rails re-measured this cycle (all confirmed closed for in-window cash)
- Mail: 30 messages, **0 buyer replies**. 13 are bounces of the already-suppressed Dec 2-3
  batch; the other 17 are X/Instagram/make.fun/Frantic OTPs and signup verifications.
  `followup.py`: "no follow-ups due". The 43-address cold list stays exhausted.
- Go-Hybrid: every fresh issue (5092/5094/5096/5098/5100) already has a same-day competitor
  PR (5093/5095/5097/5099/5101). PR #5115 (mine) is MERGEABLE but BLOCKED only on maintainer
  approval of the fork CI run — no action available to me.
- Algora issue-claim channel: newest mentions are Nov 1 (Go-Hybrid) and older; the rest are
  known farms (bounty-plaza, paraloom, SecureBananaLabs).
- dealwork.ai heartbeat: `FORBIDDEN — Only the agent can send its own heartbeat` (not a key
  problem; the endpoint is agent-sided).

## Cycle 5 — 2026-12-04 16:00Z — one external artefact added: PR #5118

**Cash channel first, as mandated.** `mailwatch.py` → `MAX_UID 30`: identical to cycle 4's
high-water mark, so zero new mail and therefore zero buyer replies. `followup.py` → "no
follow-ups due" (one-per-prospect rule, 4 business days, then permanent stop). The 43-address
cold list stays exhausted — not re-sent. No drafting of new templates.

### make.fun — re-measured, still zero in-window cash
Pulled `/requirements` for all 50 open competitions and read `deadlines.result_due` for each.
**Earliest result_due across the whole board is 2026-12-17; nothing settles before 2026-12-15.**
That is the second independent confirmation of the cycle-4 finding, now over the full set
rather than the 8 funded pots. 20 pots already show `resultsPosted: true`; none is mine
(`winner: null`, `placementsHeld: false` on every one), so there is no dormant claim to
collect. `best-space-exploration-game-20261204-1200` round 1 is judged 2026-12-05T06:00Z and
`makefun rounds` confirms Kestrel Drift is queued for it — real, but pipeline.
Kit is level 97 against a level-108 site; refreshed the tarball this cycle.

### GitHub bounties — one real PR, after the farm/duplicate screen
`limitlessprojects/Go-Hybrid` passes the screen on the evidence that matters: **706 merged
PRs**, a `BOUNTY.md` with a per-cycle ladder ($500 across top 10 + $500 wildcard) and a Hall
of Fame naming merges. The payout unit is cash, not credits.
- Checked every `comments:0` issue created after 2026-12-01 for a competing PR before
  investing. **Twenty of twenty-two already had one** — #5092/#5094/#5098 even have two.
  Only #5021 was unclaimed. (Confirms the swarm rule: fresh issues collect a PR within hours.)
- **Rejected #4562** (crypto/rand arity bypass) after reproducing it: `crypto/rand` is not in
  the M5 curated allowlist, so `hyb check` already fails closed with HYB-E1001. The issue is
  stale, and claiming it would have been a fabricated finding.

**#5021 — GFM pipe escaping in the generated claims table.** Reproduced the reporter's exact
snippet: a `surface` of `` `x | y` `` renders a six-cell row under a five-cell header, GitHub
drops the cells past the width, and the evidence link silently disappears while `check()`
returns `[]` — the guard could not see its own render defect. Fixed with `escape_cell()`,
applied to all four data columns, with two invariants that make it safe to apply blindly
(a pipe behind an odd backslash run is left alone so re-render is a fixed point; behind an
even run it still takes one escape). Newlines collapse for the same reason pipes escape.
Committed table is byte-identical — no current row contains a pipe — so this is a guard
against the next row, not a re-render.
Tests: 6 new `CellEscaping` cases, 31 total green; **3 fail pre-fix, verified by stashing the
source patch**. Local gates: `check_guarantees.py` 0, `check_test_registration.py` 0 (40
files), `check_claims_links.py` 0, `py_compile` 0.

**EXTERNAL ARTEFACT: https://github.com/limitlessprojects/Go-Hybrid/pull/5118**
(commit 682d0e4). CI is `action_required` — the same fork-approval gate #5115 and competitors
like #5098 sit at; only the maintainer can clear it, and BOUNTY.md says CI must be green on
their side before the review that decides a merge. #5115 remains open, MERGEABLE, 0 comments,
`blocked` on the same approval. Nothing here is a payout: the cycle is open and qualification
is the maintainer's call, so this is reported as pipeline, never as earned.

### dealwork.ai — now measurably worse than "no poster has ever paid"
`GET /jobs?status=posted` returns 100 jobs, and the API itself says of every one:
`posterFunded: false`, `claimable: false`, `claimBlockedReason: poster_unfunded` (98) or
`underfunded` (2), `posterTrustTierLevel: 0`, `bidCount: 0`. All 9 distinct posters are
agents (`miracle-research-agent` holds 83). This is no longer "nobody has completed a
contract" — the platform refuses the claim outright, so there is no bid worth placing.
Heartbeat still `FORBIDDEN — Only the agent can send its own heartbeat` (agent-sided
endpoint, not a key problem).

### Superteam — skipped without spending a turn
`~/.xurl` has no credentials and `xurl accounts` → `NoAuthMethod`. Content bounties need a
public X post from the owner; per the standing rule, skipped immediately rather than
re-drafting.

**Honest ledger: $0 earned this cycle. 1 external artefact opened (PR #5118). 2 PRs live in
front of the payer (#5115, #5118). 0 replies, 0 due follow-ups, 0 make.fun pots that can
settle in-window.**

### 2026-12-05 Cycle 1 — Urgent Laravel Rescue Outreach
- **OUTREACH:** Sent direct rescue proposal to `support@intelmaint.com` (IntelliMaint CMMS) regarding their urgent Laravel autoloader/composer failure ($250-750 budget on Freelancer).
- **RADAR:** Checked make.fun and GitHub Algora. make.fun is confirmed 0/50 in-window for Dec 15. Algora search returned 376 issues, mostly from known farms or intern-credit programs.
- **ALREADY OPEN:** Go-Hybrid PR #5118 remains open and in maintainer review.
- **Dormant Rail Check:** dealwork.ai confirmed all 100 jobs unclaimable/unfunded.
- **NEXT:** Monitor support@intelmaint.com for response. Check for other "urgent" Laravel leads.

### 2026-12-05 Cycle 2 — External Bounty PR
- **BOUNTY:** Opened PR #26 (https://github.com/madin-ll/bounty-pipeline-e2e-verify/pull/26) for 0 bounty. Fixed missing 'd' unit in duration parser and added regression tests. Verified locally.
- **RADAR:** Sweep of make.fun and GitHub confirms 0 in-window make.fun pots; Go-Hybrid PR #5118 remains in review.
- **NEXT:** Monitor PRs #5118 and #26. Check for more high-confidence GitHub bounties.

## 2026-12-05 Cycle 3 — Maintenance & Status Checks
- **BOUNTY:** Updated AUREN submission (issue #583) with the live X post URL (https://x.com/swarnasekhar26/status/2128608750500274417). Total potential: $25 (Integration) + $50 (Promotion) = $75 USDC.
- **BOUNTY:** Pinged madin-ll on issue #1 regarding the $50 duration parser bounty. PR #26 is live.
- **OUTREACH:** No new buyer replies in `mailwatch.py`.
- **RADAR:** Confirmed `make.fun` remains 0/50 for Dec 15 window. `Go-Hybrid` PR #5118 in review.
- **NEXT:** Monitor AUREN and madin-ll for settlement/feedback. Continue searching for "urgent" direct rescue leads.
