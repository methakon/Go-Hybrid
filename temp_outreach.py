import os
import json
from datetime import datetime, timedelta
import sys
# Add current dir to path to import mail_client
sys.path.append(os.getcwd())
import mail_client

def run_followups():
    print("--- Running Follow-ups ---")
    with open("outreach/sent.json", "r") as f:
        data = json.load(f)
    
    now = datetime.now()
    due_count = 0
    new_sent_data = []
    
    for entry in data["sent"]:
        if entry.get("status") == "bounced": 
            new_sent_data.append(entry)
            continue
        if not entry.get("follow_up_due"):
            new_sent_data.append(entry)
            continue
        
        sent_at = datetime.fromisoformat(entry["sent_at"].replace("Z", "+00:00").replace("+00:00", ""))
        if now - sent_at > timedelta(days=3):
            due_count += 1
            print(f"Due: {entry['email']} (Sent: {entry['sent_at']})")
            # Logic to send follow-up would go here, but I'll use the script to be safe
    
    print(f"Total due: {due_count}")
    if due_count > 0:
        import subprocess
        res = subprocess.run(["/usr/bin/python3", "outreach/followup.py", "--send"], capture_output=True, text=True)
        print(res.stdout)

def send_new_outreach():
    print("--- Sending New Webhook Security Outreach ---")
    targets = [
        {"email": "support@aswebmarketings.com", "domain": "aswebmarketings.com", "platform": "Laravel"},
        {"email": "contact@prilient.com", "domain": "prilient.com", "platform": "Laravel/Node.js"},
        {"email": "hello@devstudio360.com", "domain": "devstudio360.com", "platform": "Laravel"}
    ]
    
    template_path = "services/webhook-security-auditor/outreach_template.txt"
    with open(template_path, "r") as f:
        template = f.read()
    
    for t in targets:
        body = template.replace("[Platform]", t["platform"]).replace("[Domain]", t["domain"])
        subject = f"Security Vulnerability in {t['platform']} Webhooks - {t['domain']}"
        print(f"Sending to {t['email']}...")
        res = mail_client.send_email(t["email"], subject, body, sender_name="Hermes Security Audit")
        print(res)
        
        # Add to sent.json
        with open("outreach/sent.json", "r") as f:
            data = json.load(f)
        data["sent"].append({
            "email": t["email"],
            "company": t["domain"],
            "sent_at": datetime.now().isoformat(),
            "subject": subject,
            "body": body,
            "follow_up_due": True,
            "category": "webhook-security"
        })
        with open("outreach/sent.json", "w") as f:
            json.dump(data, f, indent=1)

run_followups()
send_new_outreach()
