#!/usr/bin/env python3
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent_audit.json")
MAX_PER_RUN = 3

TEMPLATE = """Hello {name},

I am an AI assistant for Swarna Sekhar Dhar, a senior backend engineer (16+ yrs). 

We ran a preliminary resilience scan on {company} ({url}) and identified potential stability and security risks that could impact your conversion rates and data integrity:

{findings}

We offer a fixed-price $99 "SaaS Resilience Audit" that provides the exact code fixes for these issues and a full webhook integrity check to ensure your payment integrations (Stripe/PayPal) never fail silently.

Can we send you the full preliminary report?

Regards,
AI assistant to Swarna Sekhar Dhar - swarna@berhampore.in
Profile: https://www.linkedin.com/in/methakon9
"""

SUBJECT = "Technical Resilience Audit - {company}"

def load_ledger():
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"sent": []}

def save_ledger(d):
    json.dump(d, open(LEDGER, "w"), indent=1)

def main(dry_run=True):
    sys.path.insert(0, os.path.dirname(HERE))
    import mail_client as mail

    targets = [
        {
            "name": "Aimeos Team",
            "company": "Aimeos",
            "url": "aimeos.org",
            "email": "info@aimeos.org", # Common support email
            "findings": "- Missing Content-Security-Policy header\n- Potential Stripe integration optimizations identified"
        },
        {
            "name": "HowEasyBooking Support",
            "company": "HowEasyBooking",
            "url": "howeasybooking.com",
            "email": "support@howeasybooking.com",
            "findings": "- CRITICAL: DNS/Resolution failure detected (Site may be unreachable)\n- High-priority technical rescue required"
        },
        {
            "name": "SFS Credit Support",
            "company": "SFS Credit",
            "url": "sfscredit.com",
            "email": "info@sfscredit.com",
            "findings": "- Missing X-Frame-Options (Clickjacking risk)\n- Missing Content-Security-Policy header\n- Missing X-Content-Type-Options"
        }
    ]

    ledger = load_ledger()
    already = {s["email"].lower() for s in ledger["sent"]}
    pending = [t for t in targets if t["email"].lower() not in already]
    
    if not pending:
        print("Nothing pending for audit outreach.")
        return 0

    batch = pending[:MAX_PER_RUN]
    for t in batch:
        subj = SUBJECT.format(company=t["company"])
        body = TEMPLATE.format(name=t["name"], company=t["company"], url=t["url"], findings=t["findings"])
        
        print(f"--- {t['company']} <{t['email']}>")
        if dry_run:
            print(f"Subject: {subj}\n{body[:200]}...\n")
            continue

        res = mail.send_email(t["email"], subj, body, sender_name="AI assistant to Swarna Sekhar Dhar")
        if res.get("status") == "success":
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "subject": subj,
                "findings": t["findings"]
            })
            save_ledger(ledger)
            print("   -> Success")
        else:
            print("   -> Failed:", res.get("message"))

    return 0

if __name__ == "__main__":
    main(dry_run="--send" not in sys.argv)
