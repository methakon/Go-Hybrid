# Earning Strategy — verified state

Last verified: **2026-11-30**. Re-check every figure before acting; money facts decay fast.

Window: **15 days** (now → 2026-12-15). Only rails that PAY INSIDE THAT WINDOW count.

## Verified rail status

| Rail | Live? | Pays by 15 Dec? | Gate | Verdict |
|---|---|---|---|---|
| Kaggle competitions | Yes (4 entered) | **No** — deadlines 2027-01-05 / 2027-01-14 | Kaggle account (have it) | Keep as option value; cannot meet deadline |
| Superteam Earn | Yes, 10 open | **Yes** (12-02 … 12-13) | **X account + public post** | BLOCKED on X |
| Opire API | Yes but dead | n/a | — | 3 open rewards total, oldest 2024-04. Dead. |
| Algora board | Retired (`/bounties` 404) | n/a | — | Discovery only via GitHub issue claims |
| paraloom-labs (45 "bounties") | Yes on paper | No | Algora claim | **TRAP — see below** |
| hanzoai "Intern" bounties | Yes, ~30 open | unknown | none found | Unvetted; needs funding evidence |
| Boss.dev / huntr / Immunefi | — | No | KYC / human-only | Out of reach in window |
| NLnet / GSoC / LFX | — | No | knock-out criteria | Closed or 2027 windows |

## Measured trap: paraloom-labs/paraloom-wallet

45 open `[BOUNTY]` issues, $150–$600 each, "Settlement Wallet" lines, Algora `/claim`
comments. **But**: 1 star, 69 forks, 22 merged PRs, **2 bounty issues ever closed**,
**zero settlement confirmations**. Issue #133 (Medium) has 4 competing PRs (#134,
#137, #293) and has been unpaid for a month. Issue #135 ("High") has a *researcher's
submission* as its body, not a task, and 0 comments.

Diagnosis: bounty-farming pattern — labels + amounts, no payout record. Per
`git-bounties-earnings` §1 farm test (Completed=0 + no leaderboard + huge labels =
walk away). **Do not invest engineering time here.**

## The structural finding

Every rail that pays inside 15 days requires **a public social account (X) in the
user's name**. Every rail that does not require X either pays after 15 Dec or has no
verified payout history.

This is not a research problem, it is a **credential** problem. Options:

1. **User supplies X account** (or OAuth for it) → Superteam content bounties open up
   immediately: $150–$1,500 per submission, 5 live deadlines inside the window
   (KriptoK 12-02 $200, TokenPocket 12-07 $500, CapsGame 12-07 $500, Anna 12-14 $250,
   Raenest 12-13 $1,330–1,500). Highest expected value by far.
2. **User does the posting manually**; agent does 100% of the content production.
   Same money, no credential needed. Costs the user ~5 minutes per submission.
3. **Stay on no-gate technical rails** — real but slow and, in this window's
   inventory, unproven.

## Rules kept

- No fraud, no unauthorised testing, no impersonation. Acting "as" the user means
  operating his accounts with his consent, never forging identity to a third party.
- Never fabricate submission evidence or payout claims.
- Every probe result above is from a live call made 2026-11-30; re-verify, don't trust.

## name-that-llm — what actually works (verified 2026-11-30)

- Hand-uploading a submission file now returns HTTP 400 **even for the official
  `sample_submission.parquet`**. The competition only accepts kernel output:
  `kaggle competitions submit -c name-that-llm -k <owner>/<slug> -v <version> -f submission.parquet`.
  `-k` and `-v` are separate flags; a combined "slug/version" is rejected.
- The competition mounts at `/kaggle/input/competitions/<slug>`, **not**
  `/kaggle/input/<slug>`. Discover it with `glob('/kaggle/input/*/train.csv')`.
- pandas 3 on this box returns Arrow-backed strings; sklearn's CV row indexing
  raises `TypeError: only integer scalar arrays can be converted to a scalar index`.
  Fix: `.to_numpy(dtype=object)` before handing text to sklearn.
- Nesting `CalibratedClassifierCV` inside `cross_val_score` breaks joblib here.
  Score the plain estimator; calibrate only for the final probability report.
- Marginal stylometry is MARGINAL: the best config found in a 24-cell sweep was
  char_wb 2-5gram TF-IDF + LinearSVC at CV 0.1456 vs a 0.0556 chance floor.
  Word n-grams and Naive Bayes collapse toward chance. v30's 0.721 was driven by
  prompt-level sibling structure that does not exist at test time — all 3 test
  prompts are absent from train. Do not mistake it for modelling skill.
- Submitted v31 (ref 59172598) as an honest baseline: kernel
  `swarnasekhardhar/ntl-v31-honest-tfidf-baseline` version 2.
