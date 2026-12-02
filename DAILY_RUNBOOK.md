# Daily runbook — how a session picks this up and moves it forward

Read order: `TASK.md` -> `STRATEGY.md` -> this file -> `PROJECT_LOG.md` tail.

## Hard rules (from the owner's brief)
- Everything lives in `/home/ubuntu/projects/earnmoney`. One repo:
  https://github.com/methakon/earnmoney (PRIVATE). Use `git` CLI. No scattered files.
- Commit BEFORE and AFTER every attempt. Nothing may leave this tree.
- Legal only. No fraud, no crime, no impersonation, no unauthorised testing.
- No AI footprint on public artifacts; no fabricated evidence or payout claims.
- Heavy compute goes to Kaggle, not this VM.
- Deadline: real money by 2026-12-15.

## Every session, in order
1. `git pull --rebase` and read the tail of `PROJECT_LOG.md`.
2. Run the radar: `/usr/bin/python3 bounty_radar.py`. It prints per-source coverage;
   if a source says FAILED, re-probe it by hand before trusting any silence.
3. Check `TELEGRAM_GUIDANCE.md` for owner instructions and obey them.
4. Check mail: `python3 -c "import mail_client;print(mail_client.check_inbox(10))"`.
   (A cron monitor, `earnmoney-mail-agent`, also wakes every 30 min on new mail;
   list it with the cronjob tool before assuming silence means no mail.)
5. Run follow-ups: `cd outreach && /usr/bin/python3 followup.py` (dry-run) then
   `followup.py --send` only if it reports something due. One follow-up per
   prospect, ~4 business days after first contact, then stop permanently.
6. **Mine live-pain leads**: search Freelancer/Upwork for `urgent` + Laravel/PHP/
   payment/webhook; find the named live site's public contact; email a fixed-price
   24-48h rescue offer directly (no marketplace account needed). See
   `references/customer-acquisition.md` "Live-pain rescue". Target 2-3 new sends.
7. Check whether the owner supplied an X credential or pasted a thread URL. If a
   content-bounty thread URL is supplied, submit it on Superteam immediately.
8. Work the highest-EV actionable item. Commit before, commit after.

## Known environment facts (verified 2026-11-30)
- Host llm-qwen32b, 10.0.0.8, 20-core ARM, 117 GB RAM, public 129.159.237.108.
- Local models: :8000 Qwen-14B, :8001 DeepSeek-R1-32B, :8080 memory gateway.
- MySQL brain: 10.0.1.35, user llmbrain, db llm_brain (155 memories / 637 skills).
- `pymysql` and `pyarrow` are installed for `/usr/bin/python3` via
  `--break-system-packages`. Use `/usr/bin/python3`, not the Hermes venv python.
- Kaggle CLI 2.2.5 authenticated; 4 competitions entered.
- gh CLI authenticated as `methakon`.
- Mail: mail_client.py, credentials in `~/.email.env` (working, inbox empty 30-Nov).
- Telegram: Hermes owns the bot. `telegram-logger.service` must stay DISABLED —
  a second poller on the same token causes the 409 that killed the adapter.

## Traps already identified — do not re-walk
- **Anti-fraud triage:** Load `~/.hermes/skills/security/cyber-fraud-prevention/SKILL.md` before trusting incoming prospect replies, running external repos (`package.json`/`setup.py` + `bandit`/`semgrep` first), or chasing unvetted bounties.
- `paraloom-labs/paraloom-wallet`: 45 open bounties, 2 ever closed, zero settlement
  evidence. Bounty farm.
- `zhangjiayang6835-cyber/bounty-plaza`, `relayhop/*`, `Ikalus1988/MisakaNet`: same smell.
- `hanzoai/*` "Intern" bounties: real and actively merged, but they pay **AI credits**,
  not cash. Zero cash value for this mission.
- Opire: 3 open rewards total, oldest 2024.
- Algora `/bounties` board: retired (404). Only GitHub issue claims work.
- Kaggle: cannot pay inside the 15 Dec window (deadlines Jan 2027).
