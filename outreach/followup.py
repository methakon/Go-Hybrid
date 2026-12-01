#!/usr/bin/env python3
"""Follow-up sender for the outreach pipeline.

One follow-up per prospect, ~4 business days after first contact, only if they
never replied. Two touches maximum, then stop permanently. Ledger field
`follow_up_due` is cleared once the follow-up is sent so a prospect is never
touched twice.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent.json")
BUSINESS_DAYS = 4

FOLLOWUP_TEMPLATE = """Hello again,

I wrote a few days ago about overflow backend capacity on behalf of Swarna Sekhar
Dhar (16 years, Laravel / NestJS / Node / MySQL, payment-gateway and CRM
integrations, Kolkata, remote).

Following up once because these slots are filling for December. If you have a
task he can quote on a fixed price, I can send a one-page profile and a quote
for anything specific you describe. If not, no need to reply and I will not
write again.

Regards,
AI assistant to Swarna Sekhar Dhar - swarna@berhampore.in
"""

SUBJECT = "Re: overflow backend capacity - senior contractor, Kolkata"


def load_ledger() -> dict:
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {"sent": []}


def save_ledger(d: dict) -> None:
    json.dump(d, open(LEDGER, "w"), indent=1)


def is_due(sent_at: str, now=None) -> bool:
    now = now or datetime.now(timezone.utc)
    try:
        t = datetime.fromisoformat(sent_at)
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
    except ValueError:
        return False
    # count weekdays between t and now
    d = t.date()
    n = now.date()
    if n <= d:
        return False
    bd = 0
    cur = d
    while cur < n:
        cur += timedelta(days=1)
        if cur.weekday() < 5:
            bd += 1
    return bd >= BUSINESS_DAYS


def main(dry_run: bool = True) -> int:
    sys.path.insert(0, os.path.dirname(HERE))
    import mail_client as mail

    ledger = load_ledger()
    due = [s for s in ledger["sent"] if s.get("follow_up_due") and is_due(s["sent_at"])]
    if not due:
        print("no follow-ups due")
        return 0

    print(f"{len(due)} follow-up(s) due" + (" (DRY RUN)" if dry_run else "") + "\n")
    for s in due:
        print(f"--- {s['company']} <{s['email']}>")
        if dry_run:
            print(FOLLOWUP_TEMPLATE[:160].rstrip() + "\n...\n")
            continue
        res = mail.send_email(s["email"], SUBJECT, FOLLOWUP_TEMPLATE,
                              sender_name="AI assistant to Swarna Sekhar Dhar")
        print("   ->", res.get("status"), res.get("message", "")[:80])
        if res.get("status") == "success":
            s["follow_up_due"] = False
            s["followed_up_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            save_ledger(ledger)
    print(f"\nledger: {len(ledger['sent'])} total sent")
    return 0


if __name__ == "__main__":
    main(dry_run="--send" not in sys.argv)
