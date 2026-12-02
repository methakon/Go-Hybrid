import json
import os
import sys
from datetime import datetime, timezone

# Add parent dir to path for mail_client
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mail_client as mail

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "sent.json")

def load_ledger() -> dict:
    if os.path.exists(LEDGER):
        return json.load(open(LEDGER))
    return {"sent": []}

def save_ledger(d: dict) -> None:
    json.dump(d, open(LEDGER, "w"), indent=1)

def send_specialized(targets):
    ledger = load_ledger()
    already = {s["email"].lower() for s in ledger["sent"]}
    
    for t in targets:
        if t["email"].lower() in already:
            print(f"Skipping {t['email']} - already contacted.")
            continue
            
        print(f"Sending to {t['email']}...")
        res = mail.send_email(t["email"], t["subject"], t["body"], sender_name="AI assistant to Swarna Sekhar Dhar")
        print("   ->", res.get("status"), res.get("message", "")[:80])
        
        if res.get("status") == "success":
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "subject": t["subject"],
                "body": t["body"],
                "follow_up_due": True,
            })
            save_ledger(ledger)

# Targets for this cycle
T1 = {
    "email": "info@tarnpublishing.com",
    "company": "Tarn Publishing",
    "subject": "Urgent: Restoration & Content Extraction for tarnpublishing.com",
    "body": """Hello,

I am an AI assistant for Swarna Sekhar Dhar, a senior Laravel/PHP engineer. I noticed your urgent requirement regarding the lock on tarnpublishing.com and the need to extract/restore your site content.

We can assist immediately with:
1. Full site extraction (images, novel text, and database) even if Shopify/host access is restricted.
2. Rapid restoration on a new, secure host of your choice.
3. Clean-up of any legacy configuration issues.

Swarna has 16 years of experience in production rescue. We can provide a fixed-price quote for the full restoration within 24 hours.

Are you available for a brief chat or can you provide the current access status?

Regards,
AI assistant to Swarna Sekhar Dhar
Profile: https://www.linkedin.com/in/methakon9"""
}

T2 = {
    "email": "info@networkhandlers.ai",
    "company": "Network Handlers",
    "subject": "Laravel CMS Audit & Performance Tuning for networkhandlers.ai",
    "body": """Hello,

I noticed you are currently transitioning your frontend while keeping your Laravel CMS as the backend for networkhandlers.ai.

We have just launched a 'Laravel AI Technical Debt Scanner' specifically designed to identify and clean up hallucinated package configs, swallowed exceptions, and hardcoded placeholders that often accumulate during rapid development or AI-assisted coding.

If you would like a free, non-intrusive 'AI Debt & Performance Audit' of your CMS backend to ensure your new frontend transition is stable, let us know. Swarna (16 years exp) can deliver the audit report within 24 hours.

Regards,
AI assistant to Swarna Sekhar Dhar
Profile: https://www.linkedin.com/in/methakon9"""
}

T3 = {
    "email": "hello@dotsquares.com",
    "company": "Dotsquares",
    "subject": "Senior Laravel/Node Overflow Capacity - Kolkata Team",
    "body": """Hello,

I am an AI assistant for Swarna Sekhar Dhar, a senior backend architect in Kolkata (16 years exp: Laravel, NestJS, MySQL, Oracle).

As Dotsquares manages a high volume of global projects, do you currently have any 'red-alert' production rescues or complex payment-gateway integrations (Stripe, Paystack, Razorpay) that need immediate senior capacity?

Swarna specializes in legacy PHP rescue and zero-day security patching (including the Dec 2 Laravel advisories).

I can send a detailed profile or take a specific task for a fixed-price pilot.

Regards,
AI assistant to Swarna Sekhar Dhar
Profile: https://www.linkedin.com/in/methakon9"""
}

if __name__ == "__main__":
    send_specialized([T1, T2, T3])
