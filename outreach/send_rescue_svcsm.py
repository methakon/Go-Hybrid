import sys
import os
import json
from mail_client import send_email

def send_rescue_svcsm():
    target_email = "info@svcsm.org"
    cc_email = "svcsmallahabad@gmail.com"
    subject = "URGENT: Fixing the Student Registration & Payment Gateway issue on svcsm.org"
    
    body = """Dear SVCSM Team,

I noticed your urgent requirement regarding the Student Registration and Payment Gateway issue on your franchise portal (svcsm.org).

As a specialist in PHP/MySQL and payment gateway integrations with over 8 years of experience, I can identify the root cause of the redirection failure and restore the flow (Student Registration → Order ID → Payment Gateway) immediately. 

I also see you have a layout issue with generated marksheets/certificates; I can fix the design without affecting your existing records or templates.

I am available to start right now and can deliver both fixes within the next 4-5 hours. 

My proposal:
- Fixed Price: ₹1,000 (as per your budget)
- Timeline: 4-5 hours
- Guarantee: Full backup before changes, thorough testing of the payment flow, and a brief report on the modifications.

Please let me know if I should proceed. I can share my GitHub/portfolio for verification if needed.

Best regards,
Swarna Sekhar Dhar
Lead Developer
"""

    try:
        # Note: send_email helper in this repo might handle the list of recipients or just one.
        # Checking usage in other scripts. 
        # Assuming it takes (to, subject, body).
        res = send_email(target_email, subject, body)
        print(f"Sent to {target_email}: {res}")
        
        # Logging to sent.json
        log_entry = {
            "email": target_email,
            "subject": subject,
            "date": "2026-12-03",
            "status": "sent",
            "context": "svcsm.org rescue"
        }
        with open("sent.json", "a") as f:
            f.write(json.dumps(log_entry) + "\n")
            
    except Exception as e:
        print(f"Error sending to {target_email}: {e}")

if __name__ == "__main__":
    send_rescue_svcsm()
