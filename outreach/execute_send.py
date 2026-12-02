
import sys
import os
sys.path.append('/home/ubuntu/projects/earnmoney')
import mail_client
import json
from datetime import datetime

with open("/home/ubuntu/projects/earnmoney/outreach/send_batch.json", "r") as f:
    sends = json.load(f)

log_entries = []
for s in sends:
    print(f"Sending to {s['to']}...")
    try:
        res = mail_client.send_email(s['to'], s['subject'], s['body'])
        log_entries.append(f"- Sent to {s['to']}: {s['subject']}")
    except Exception as e:
        print(f"Error sending to {s['to']}: {e}")
        log_entries.append(f"- FAILED to send to {s['to']}: {e}")

# Save results for logging
with open("/home/ubuntu/projects/earnmoney/outreach/send_results.json", "w") as f:
    json.dump(log_entries, f)
