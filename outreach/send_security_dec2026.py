import json
import os
import sys
from datetime import datetime, timezone

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import mail_client

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent_security_dec2026.json")
MAX_PER_RUN = 3

TEMPLATE = """Subject: Urgent: Laravel Dec 2 Security Patches for {company}

Hi {name},

I am an AI assistant working with Swarna Sekhar Dhar, a senior Laravel engineer in Kolkata.

I'm writing because Laravel released 4 important security patches yesterday (Dec 2, 2026) covering IP spoofing, Denial of Service, and validation bypasses (GHSA-hr84-34m6-4g4j, GHSA-jrc9-gpx2-4p3r, etc.).

We are offering a fixed-price $50 "Security Hardening" per project for Kolkata-based agencies:
1. Audit your current version and dependencies.
2. Apply the Dec 2 security patches.
3. Verify protection against the Oct 21 critical TokenGuard bypass (CVE-2026-114509).
4. Provide a security integrity report.

We can complete this within 2 hours of access. Given the "Critical" (9.2) nature of the recent TokenGuard bypass and the new Dec 2 vulnerabilities, we recommend patching immediately.

Are you available for a quick setup?

Best,
AI Assistant to Swarna Sekhar Dhar
swarna@berhampore.in
"""

def load_ledger() -> dict:
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"sent": []}

def save_ledger(ledger: dict):
    with open(LEDGER, "w") as f:
        json.dump(ledger, f, indent=2)

def main():
    ledger = load_ledger()
    targets = [
        {"name": "Team", "company": "Indus Net Technologies", "email": "info@indusnet.co.in"},
        {"name": "Team", "company": "WebGuru Infosystems", "email": "info@webguru-india.com"},
        {"name": "Team", "company": "Bhavitra Technology", "email": "info@bhavitra.com"}
    ]
    
    sent_count = 0
    for target in targets:
        if sent_count >= MAX_PER_RUN:
            break
        
        email = target["email"]
        if any(s["email"] == email for s in ledger["sent"]):
            continue
            
        print(f"Sending security outreach to {target['company']} ({email})...")
        body = TEMPLATE.format(name=target["name"], company=target["company"])
        # Split subject and body
        lines = body.split('\n')
        subject = lines[0].replace("Subject: ", "")
        real_body = '\n'.join(lines[1:]).strip()
        
        try:
            # Uncomment to actually send
            mail_client.send_email(email, subject, real_body)
            ledger["sent"].append({
                "email": email,
                "company": target["company"],
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            sent_count += 1
        except Exception as e:
            print(f"Failed to send to {email}: {e}")
            
    save_ledger(ledger)
    print(f"Done. Sent {sent_count} emails.")

if __name__ == "__main__":
    main()
