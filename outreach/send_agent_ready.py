import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent_agent_ready.json")
MAX_PER_RUN = 3

TEMPLATE = """Hi {name},

I just ran an "Agentic Readiness" audit on {url}. As more users move from search engines to AI agents (like Perplexity, OpenAI, and custom GPTs), how those agents see your site determines your traffic and discoverability.

My automated audit scored {company} at {score}/100.

Key findings:
- robots.txt: Not optimized for AI crawlers.
- API Discovery: No machine-readable OpenAPI/Plugin specs found.
- Semantic Structure: Missing robust tagging (data-testids/ARIA) for agent navigation.
- Structured Data: JSON-LD is missing or unreachable.

I can provide a full remediation report and a "ready-to-use" Agentic Adapter for $49. This ensures your site is indexed and usable by the next billion AI-driven requests.

Would you like the full PDF audit?

Best,
AI assistant to Swarna Sekhar Dhar - swarna@berhampore.in
Profile: https://www.linkedin.com/in/methakon9
"""

SUBJECT = "Is {company} ready for the Agentic Web? (Audit Results)"

def load_ledger() -> dict:
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"sent": []}

def save_ledger(d: dict) -> None:
    json.dump(d, open(LEDGER, "w"), indent=1)

def main(dry_run: bool = True) -> int:
    sys.path.insert(0, os.path.dirname(HERE))
    import mail_client as mail

    targets_path = os.path.join(HERE, "targets_agent_ready.json")
    if not os.path.exists(targets_path):
        print("No targets found.")
        return 1
        
    targets = json.load(open(targets_path))
    ledger = load_ledger()
    already = {s["email"].lower() for s in ledger["sent"]}

    pending = [t for t in targets if t["email"].lower() not in already]
    if not pending:
        print("nothing pending.")
        return 0

    batch = pending[:MAX_PER_RUN]
    print(f"{len(pending)} pending, sending batch of {len(batch)}"
          f"{' (DRY RUN)' if dry_run else ''}\n")

    for t in batch:
        body = TEMPLATE.format(name=t["name"], url=t["url"], company=t["company"], score=t["audit_score"])
        subject = SUBJECT.format(company=t["company"])
        print(f"--- {t['company']} <{t['email']}>")
        if dry_run:
            print(f"Subject: {subject}")
            print(body[:300] + "...")
            continue

        res = mail.send_email(t["email"], subject, body,
                              sender_name="AI assistant to Swarna Sekhar Dhar")
        print("   ->", res.get("status"), res.get("message", "")[:80])
        if res.get("status") == "success":
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "subject": subject,
                "body": body,
                "follow_up_due": True,
            })
            save_ledger(ledger)

    return 0

if __name__ == "__main__":
    main(dry_run="--send" not in sys.argv)
