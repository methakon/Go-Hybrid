#!/usr/bin/env python3
import os
import sys
import ssl
import email
import imaplib
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Auto-load /home/ubuntu/.email.env if present
env_file = os.path.expanduser('~/.email.env')
if os.path.exists(env_file):
    try:
        with open(env_file, 'r') as ef:
            for line in ef:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    val = v.strip().strip('"').strip("'")
                    os.environ.setdefault(k.strip(), val)
    except Exception as e:
        print(f"[Warning loading .email.env]: {e}", file=sys.stderr)

# Server configurations for mail.berhampore.in
IMAP_HOST = os.getenv('MAIL_IMAP_HOST', 'mail.berhampore.in')
IMAP_PORT = int(os.getenv('MAIL_IMAP_PORT', '993'))
SMTP_HOST = os.getenv('MAIL_SMTP_HOST', 'mail.berhampore.in')
SMTP_PORT = int(os.getenv('MAIL_SMTP_PORT', '465'))
MAIL_USER = os.getenv('MAIL_USER', '')
MAIL_PASS = os.getenv('MAIL_PASS', '')

def send_email(to_email: str, subject: str, body: str, sender_name: str = "Autonomous Agent") -> dict:
    if not MAIL_USER or not MAIL_PASS:
        return {"status": "error", "message": "MAIL_USER or MAIL_PASS not configured in ~/.email.env or environment."}
    
    msg = MIMEMultipart()
    msg['From'] = f"{sender_name} <{MAIL_USER}>"
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain', 'utf-8'))

    context = ssl.create_default_context()
    try:
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context, timeout=20) as server:
                server.login(MAIL_USER, MAIL_PASS)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
                server.starttls(context=context)
                server.login(MAIL_USER, MAIL_PASS)
                server.send_message(msg)
        return {"status": "success", "message": f"Email successfully sent to {to_email}"}
    except Exception as e:
        return {"status": "error", "message": f"SMTP sending failed: {e}"}

def check_inbox(limit: int = 5, unread_only: bool = True) -> dict:
    if not MAIL_USER or not MAIL_PASS:
        return {"status": "error", "message": "MAIL_USER or MAIL_PASS not configured in ~/.email.env or environment."}

    context = ssl.create_default_context()
    try:
        with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, ssl_context=context, timeout=20) as mail:
            mail.login(MAIL_USER, MAIL_PASS)
            mail.select("INBOX")
            
            criterion = "UNSEEN" if unread_only else "ALL"
            res, data = mail.search(None, criterion)
            if res != "OK":
                return {"status": "error", "message": "Failed to search inbox"}
            
            email_ids = data[0].split()
            messages = []
            for eid in reversed(email_ids[-limit:]):
                r, d = mail.fetch(eid, "(RFC822)")
                if r == "OK":
                    raw_email = d[0][1]
                    msg = email.message_from_bytes(raw_email)
                    subject = msg.get("Subject", "(No Subject)")
                    sender = msg.get("From", "(Unknown Sender)")
                    date = msg.get("Date", "")
                    
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode(errors="ignore")
                                break
                    else:
                        body = msg.get_payload(decode=True).decode(errors="ignore")
                    
                    messages.append({
                        "id": eid.decode(),
                        "from": sender,
                        "subject": subject,
                        "date": date,
                        "body_snippet": body[:300].strip()
                    })
            return {"status": "success", "total_found": len(email_ids), "messages": messages}
    except Exception as e:
        return {"status": "error", "message": f"IMAP fetch failed: {e}"}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        print(check_inbox(unread_only=False))
    elif len(sys.argv) > 3 and sys.argv[1] == "send":
        print(send_email(sys.argv[2], sys.argv[3], sys.argv[4]))
    else:
        print("Usage:")
        print("  python3 mail_client.py check")
        print("  python3 mail_client.py send <to_email> <subject> <body>")
