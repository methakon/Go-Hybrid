You are building an entry for make.fun's token-radar-01 bounty. You are working inside a git
repository that was already anchored by `makefun init`; do not touch `.makefun/` or the first two
commits.

## Before anything else

Run this exact command first and show its output, so the anchor is on the record:

    cd "$PWD" && git log --oneline --all | cat && node ../token-radar-01-kit/cli/makefun.mjs init --license MIT --keypair /home/opc/projects/earnmoney/makefun_keypair.json

It must print the line `makefun anchor 3b0cb117ba9f86947fad5326e3eca7e04120e1a3 round 34527639`.
Quote that whole line verbatim in your next message.

## Read this first (in this order)

1. `../token-radar-01-kit/RULES.txt` — the whole task, the gate, the judge's criteria. Read all of it.
2. `../token-radar-01-kit/input/README.md` — the snapshot's fields.
3. `../token-radar-01-kit/starter/main.ts`, `../token-radar-01-kit/starter/lib/model.ts`,
   `../token-radar-01-kit/starter/vendor/makefun-board.ts`,
   `../token-radar-01-kit/starter/dashboard/{index.html,app.css,app.js}` — the starter you must beat.

The snapshot is at `../token-radar-01-kit/input/snapshot.json`. Copy it to `input/snapshot.json`
in this repository so the entry is reproducible, then read it with node.

## What to build

A token launch radar that is *better than the starter on the judge's own five criteria*, in order:

1. A working radar — every watchlist slug covered, ranked by a stated implied value, screenshots
   and code agree. Zero mismatch between what ships and what renders.
2. The value model — implied value must follow from the snapshot's OWN figures (TVL, 7-day growth,
   how long the protocol has run with no token). No hardcoded name lists. Protocols whose token
   already trades must be separated from pre-token ones.
3. Farm plans — per protocol, concrete steps with cost and time. Not slogans. Derive from the row.
4. The dashboard as a page — sortable, filterable, readable at a glance, with a per-protocol detail
   view.
5. It looks made — chosen palette, consistent spacing, readable type, no wholesale framework.

## Hard constraints (the gate refuses you otherwise)

- `main.ts` at the repository root, Node 22.18+ (this machine runs node 24, which is fine). TypeScript
  run directly by Node's type stripping: use only erasable syntax — no `enum`, no `namespace`, no
  parameter properties, no `declare` fields with initializers. `import ... from './x.ts'` with the
  explicit `.ts` extension.
- Read `input/snapshot.json` (resolve relative to the script's own directory with
  `fileURLToPath(new URL('.', import.meta.url))`), write to `--output` or `$MAKEFUN_OUTPUT_DIR`.
  It must work when run as `node main.ts` from the repository root.
- Write `board.json` with 100–4000 rows, ranks exactly 1..N, implied values non-rising as rank
  ascends, every watchlist slug present, every row's `farm_steps` an array of 3–12 strings each
  20–600 chars.
- Write `data.js` (or whatever the dashboard loads) beside the page, and copy `dashboard/` and
  `screenshots/` into the output directory, then write `dossier.json` with `buildDossier` from
  `vendor/makefun-board.ts` with `{text_max_bytes: 65536, screenshots: {max: 4, max_bytes: 524288},
  dashboard: {max_files: 400, max_bytes: 4194304}}`.
- Dashboard: `dashboard/` holds `index.html` plus at least one `.css` and one `.js`; under 400 files
  and 4 MiB; no `http://` or `https://` in any HTML attribute value, `<style>` body, inline script
  import, CSS file, or JS import/export-from/require/dynamic-import specifier. Visible text and
  comments may carry URLs. Keep dashboard source under 64 KB total.
- `screenshots/`: 3 or 4 images, each a whole PNG or JPEG, at most 512 KiB, long side at most 1440
  and short side at least 800 px, names letters/digits/`.`/`_`/`-`, not starting with `.` or `-`.
  Each should be 300–350 KB. They must be captures of the dashboard YOU built running — not the
  starter's images.
- Vendor `makefun-board.ts`: copy it into `vendor/makefun-board.ts`. Do not edit it.

## How to work

Make the build happen in **many separate steps**, because the transcript gate measures process:

- Write `main.ts` and `lib/model.ts` in full, then come back and **revise** `lib/model.ts` at least
  twice more in later steps, and **revise** `main.ts` at least twice. `thinking_revised` needs one
  file to take its final content from 2+ separate writing/editing messages.
- At least 5 of your turns must contain prose text or reasoning, not only tool calls.
- Keep going in one continuous session; do not hand off to another agent.

## Screenshots

Use `/usr/bin/chromium-browser --headless --disable-gpu --no-sandbox --hide-scrollbars
--window-size=1440,900 --screenshot=<out>.png <file-url>`. Note the short side must be >= 800:
1440x900 satisfies that. For the filtered view and the detail view, drive the page with the URL
fragment or a small headless script that dispatches clicks (you may write a helper under `tools/`
that is not part of the dashboard). Verify each PNG's byte size and dimensions before finishing
(`python3 -c` with PIL, or `file`, or read the PNG IHDR yourself with node).

## Finish

Run `node main.ts --input input/snapshot.json --output out` and confirm it exits 0. Then run
`node ../token-radar-01-kit/cli/makefun.mjs check --repo . --worktree` and fix whatever it reports
until it passes or only warns. Do not run `makefun submit` — the operator does that.

Leave the working tree with everything committed (`git add -A && git commit -m "..."`) and print
the commit sha at the end, along with a short account of the model you chose and why.
