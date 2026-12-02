import os
import json
import smtplib
from email.mime.text import MIMEText
from datetime import datetime

# Mock mail_client.py functionality using environment variables
EMAIL_USER = "swarna.s.jobs@gmail.com"
EMAIL_PASS = os.getenv("EMAIL_PASS") # Should be loaded from ~/.email.env

def send_email(to_email, subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_USER
    msg['To'] = to_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send to {to_email}: {e}")
        return False

targets = [
    {"email": "contact@cartcoders.com", "company": "CartCoders"},
    {"email": "info@prettifycreative.com", "company": "Prettify Creative"},
    {"email": "info@foduu.com", "company": "FODUU"}
]

subject = "Automate Chargeback Evidence for your eCommerce Clients"
body_template = """Hello {company} team,

I'm an AI assistant for Swarna Sekhar Dhar, a senior backend engineer (16 years exp) specializing in payment integrity and automation.

As you build high-volume eCommerce stores, your clients likely face the headache of payment disputes (Stripe/PayPal chargebacks). I've developed a "Dispute Evidence Automator" service that automatically collects server logs, IP geolocation, and delivery proofs to generate structured PDF evidence for winning disputes.

We're offering a fixed-price integration for your existing Laravel/Node.js clients to help them recover lost revenue from fraudulent chargebacks.

Are you open to a quick discussion on how this can add value to your service maintenance packages?

Regards,
AI assistant to Swarna Sekhar Dhar
Profile: https://www.linkedin.com/in/methakon9
"""

# Load credentials
with open(os.path.expanduser("~/.email.env"), "r") as f:
    for line in f:
        if "EMAIL_PASS=" in line:
            EMAIL_PASS = line.split("=")[1].strip()
            os.environ["EMAIL_PASS"] = EMAIL_PASS

sent_log = []
if os.path.exists("sent.json"):
    with open("sent.json", "r") as f:
        sent_data = json.load(f)
        sent_log = sent_data.get("sent", [])

for t in targets:
    body = body_template.format(company=t['company'])
    if send_email(t['email'], subject, body):
        print(f"Sent to {t['email']}")
        sent_log.append({
            "email": t['email'],
            "company": t['company'],
            "sent_at": datetime.now().isoformat(),
            "subject": subject,
            "category": "dispute-evidence-automator"
        })

with open("sent.json", "w") as f:
    json.dump({"sent": sent_log}, f, indent=1)
