
import mail_client
import imaplib
import email
import ssl
import os
import re

MAIL_USER = os.getenv('MAIL_USER')
MAIL_PASS = os.getenv('MAIL_PASS')
IMAP_HOST = 'mail.berhampore.in'
IMAP_PORT = 993

def get_recipient(eid):
    context = ssl.create_default_context()
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, ssl_context=context) as mail:
        mail.login(MAIL_USER, MAIL_PASS)
        mail.select("INBOX")
        r, d = mail.fetch(eid, "(RFC822)")
        raw_email = d[0][1]
        msg = email.message_from_bytes(raw_email)
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode(errors="ignore")
                    break
        else:
            body = msg.get_payload(decode=True).decode(errors="ignore")
        
        # Look for <email@address.com>
        match = re.search(r"<([^>]+@[^>]+)>", body)
        if match:
            return match.group(1)
        return "Unknown"

for eid in ['17', '16', '15', '14', '13', '12', '11', '10', '9', '8']:
    print(f"EID {eid}: {get_recipient(eid)}")
