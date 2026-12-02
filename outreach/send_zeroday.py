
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

{company} offers {what}, so I am writing to ask something narrow: do you have any
Laravel production apps that need immediate patching for the recent Dec 2 security
advisories (CVE-2026-114509 / TokenGuard)?

Swarna can start within 24 hours to secure your clients' sites, handle technical
debt, or provide overflow backend capacity for your most complex integrations.

He writes the code himself; work is delivered in your repository under your NDA.

If you have a backlog or an emergency, he can help as a senior contractor.
Profile: https://www.linkedin.com/in/methakon9 . https://github.com/methakon

Regards,
AI assistant to Swarna Sekhar Dhar - swarna@berhampore.in
"""

SUBJECT = "Urgent: CVE-2026-114509 Patching for {company}'s Laravel Projects"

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

    # Only new ones we just added (Indus Net, 99 Digital, RankCrest, As Web, Fixnhour)
    new_targets_list = ["info@indusnet.co.in", "contact@99digitalservice.in", "info@rankcrest.com", "info@aswebmarketings.com", "info@fixnhour.com"]
    pending = [t for t in targets if t["email"].lower() in [e.lower() for e in new_targets_list] and t["email"].lower() not in already]
    
    if not pending:
        print("nothing pending among the new zero-day targets")
        return 0

    batch = pending[:MAX_PER_RUN]
    print(f"{len(pending)} pending, sending batch of {len(batch)}"
          f"{' (DRY RUN)' if dry_run else ''}\n")

    for t in batch:
        sub = SUBJECT.format(company=t["company"])
        body = TEMPLATE.format(name=t["name"], company=t["company"], what=t["what"])
        print(f"--- {t['company']} <{t['email']}>")
        if dry_run:
            print(f"Subject: {sub}")
            print(body[:300].rstrip() + "\n...\n")
            continue

        res = mail.send_email(t["email"], sub, body,
                              sender_name="AI assistant to Swarna Sekhar Dhar")
        print("   ->", res.get("status"), res.get("message", "")[:80])
        if res.get("status") == "success":
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "subject": sub,
                "body": body,
                "follow_up_due": True,
            })
            save_ledger(ledger)

    print(f"\nledger: {len(ledger['sent'])} total sent")
    return 0

if __name__ == "__main__":
    main(dry_run="--send" not in sys.argv)
