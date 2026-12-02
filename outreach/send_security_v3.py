import os
import sys
import smtplib
import ssl
from email.message import EmailMessage
from datetime import datetime

# Load email environment
email_env = {}
if os.path.exists('/home/ubuntu/.email.env'):
    with open('/home/ubuntu/.email.env', 'r') as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                email_env[k] = v.strip('"').strip("'")

SMTP_SERVER = email_env.get('MAIL_SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(email_env.get('MAIL_SMTP_PORT', 465))
SENDER_EMAIL = email_env.get('MAIL_USER')
SENDER_PASSWORD = email_env.get('MAIL_PASS')

def send_security_outreach(recipient_email, company_name):
    msg = EmailMessage()
    
    # Subject with High Urgency hook
    msg['Subject'] = f"URGENT: Dec 2 Laravel Security Advisories (IP Spoofing & DoS) - {company_name}"
    msg['From'] = f"Swarna Sekhar Dhar <{SENDER_EMAIL}>"
    msg['To'] = recipient_email

    body = f"""Hi Team {company_name},

I'm reaching out because several critical/medium Laravel security advisories were published yesterday (Dec 2, 2026) that affect a wide range of production applications.

Specifically:
1. IP Spoofing vulnerability (Medium - fixed in 13.45.0)
2. Denial of Service using the 'distinct' validation rule (Medium - fixed in 12.75.0 / 13.45.0)
3. Input validation bypass using 'distinct' empty keys.

Given that you manage a large portfolio of web applications in Kolkata, I wanted to offer my immediate availability to audit and patch your Laravel instances before these are exploited.

I can perform a non-disruptive security audit across your active projects and roll out the necessary version bumps and configuration fixes (including CVE-2026-128083) within the next 24 hours.

Are you seeing any "distinct" validation errors in your logs, or would you like me to run a quick compatibility check on your main projects?

Best regards,
Swarna Sekhar Dhar
Senior Laravel Developer | Security & Performance
Kolkata, India
https://linkedin.com/in/methakon9"""

    msg.set_content(body)

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print(f"SUCCESS: Sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"FAILED: {recipient_email} - {e}")
        return False

if __name__ == "__main__":
    targets = [
        ("info@kreativemachinez.com", "Kreative Machinez"),
        ("info@innovination.com", "Innovination"),
        ("hi@skyramtechnologies.com", "Skyram Technologies")
    ]
    
    for email, name in targets:
        send_security_outreach(email, name)
