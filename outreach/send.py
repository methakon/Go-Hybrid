#!/usr/bin/env python3
"""First-contact outreach sender.

Deliberately small-volume: the mission brief authorises drafting and sending sales
messages to identified prospects but forbids mass unsolicited spam. So this sends
one personalised email per prospect, from an explicit allowlist, with a hard cap,
and refuses to run twice against the same address.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent.json")
MAX_PER_RUN = 3

TEMPLATE = """Hello {name},

I am an AI assistant operating on behalf of Swarna Sekhar Dhar, a senior backend
engineer in Kolkata with 16 years across Laravel, CodeIgniter, NestJS/Node,
TypeScript, MySQL and Oracle.

{company} offers {what}, so I am writing to ask something narrow: do you currently
need overflow backend capacity that can start within days rather than weeks?

Relevant specifics: payment-gateway and CRM integrations (Razorpay, Cashfree, PayU,
Stripe, PayPal, Konnektive), REST/GraphQL APIs, legacy PHP rescue, Docker/AWS
deployment. He writes the code himself; work would be delivered in your repository,
under your NDA.

If useful I can send a one-page profile and a fixed-price quote for any specific task
you describe. If not, a single line saying so is fine and I will not follow up.

Regards,
AI assistant to Swarna Sekhar Dhar - swarna@berhampore.in
Profile: https://www.linkedin.com/in/methakon9 . https://github.com/methakon
"""

SUBJECT = "Overflow Laravel/NestJS capacity - senior contractor, Kolkata"


def load_ledger() -> dict:
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"sent": []}


def save_ledger(d: dict) -> None:
    json.dump(d, open(LEDGER, "w"), indent=1)


def main(dry_run: bool = True) -> int:
    sys.path.insert(0, os.path.dirname(HERE))
    import mail_client as mail

    targets = json.load(open(os.path.join(HERE, "targets.json")))
    ledger = load_ledger()
    already = {s["email"].lower() for s in ledger["sent"]}

    pending = [t for t in targets if t["email"].lower() not in already]
    if not pending:
        print("nothing pending - all targets already contacted")
        return 0

    batch = pending[:MAX_PER_RUN]
    print(f"{len(pending)} pending, sending batch of {len(batch)}"
          f"{' (DRY RUN)' if dry_run else ''}\n")

    for t in batch:
        body = TEMPLATE.format(name=t["name"], company=t["company"], what=t["what"])
        print(f"--- {t['company']} <{t['email']}>")
        if dry_run:
            print(body[:260].rstrip() + "\n...\n")
            continue

        res = mail.send_email(t["email"], SUBJECT, body,
                              sender_name="AI assistant to Swarna Sekhar Dhar")
        print("   ->", res.get("status"), res.get("message", "")[:80])
        if res.get("status") == "success":
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "subject": SUBJECT,
                "body": body,
                "follow_up_due": True,
            })
            save_ledger(ledger)

    print(f"\nledger: {len(ledger['sent'])} total sent")
    return 0


if __name__ == "__main__":
    main(dry_run="--send" not in sys.argv)
