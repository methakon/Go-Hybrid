#!/usr/bin/env python3
"""bounce_triage.py - read FULL delivery-status bodies and name the failed recipients.

mail_client.check_inbox truncates the body to 300 chars, which cuts off the part
of a bounce report that names the recipient and the reason. This reader parses the
message/delivery-status part directly so "0 replies" can be separated from
"the mail never arrived".

Usage: /usr/bin/python3 outreach/bounce_triage.py [--limit N]
Output: one line per bounce; then a summary of dead addresses.
"""
import argparse
import email
import imaplib
import os
import re
import ssl
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mail_client import IMAP_HOST, IMAP_PORT, MAIL_PASS, MAIL_USER  # noqa: E402


def fetch(limit: int = 60):
    ctx = ssl.create_default_context()
    out = []
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, ssl_context=ctx, timeout=25) as m:
        m.login(MAIL_USER, MAIL_PASS)
        m.select("INBOX")
        res, data = m.search(None, "ALL")
        if res != "OK":
            return out
        ids = data[0].split()[-limit:]
        for eid in reversed(ids):
            r, d = m.fetch(eid, "(RFC822)")
            if r != "OK":
                continue
            out.append(email.message_from_bytes(d[0][1]))
    return out


def bounce_details(msg):
    """Return (failed_recipients, diagnostic) from a DSN, or (None, None)."""
    recipients, diag = [], []
    if not msg.is_multipart():
        body = msg.get_payload(decode=True) or b""
        text = body.decode(errors="ignore")
        return (set(re.findall(r"[\w.+-]+@[\w.-]+\.\w{2,}", text)) - {MAIL_USER},
                " ".join(text.split())[:200])
    for part in msg.walk():
        ctype = part.get_content_type()
        payload = part.get_payload(decode=True)
        if payload is None:
            continue
        text = payload.decode(errors="ignore")
        if ctype == "message/delivery-status":
            for m in re.finditer(r"^(?:Final|Original)-Recipient:\s*rfc822;\s*(\S+)",
                                 text, re.I | re.M):
                recipients.append(m.group(1).strip("<>"))
            for m in re.finditer(r"^(?:Diagnostic-Code|Action|Status):\s*(.+)$",
                                 text, re.I | re.M):
                diag.append(m.group(0).strip())
        elif ctype == "text/plain" and not recipients:
            recipients += re.findall(r"<([\w.+-]+@[\w.-]+\.\w{2,})>", text)
            diag.append(" ".join(text.split())[:160])
    return set(recipients), " | ".join(diag)[:300]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=60)
    a = ap.parse_args()
    msgs = fetch(a.limit)
    print(f"scanned {len(msgs)} messages")
    dead = defaultdict(list)
    n = 0
    for msg in msgs:
        subj = (msg.get("Subject") or "").lower()
        frm = (msg.get("From") or "").lower()
        if not ("undelivered" in subj or "delivery status" in subj
                or "returned to sender" in subj or "mailer-daemon" in frm):
            continue
        n += 1
        rec, diag = bounce_details(msg)
        rec = rec or set()
        reason = "nullmx" if "NullMX" in diag or "does not accept mail" in diag else (
            "dns" if "Host or domain name not found" in diag or "NXDOMAIN" in diag.upper() else (
                "5xx" if re.search(r"\b5\d\d\b", diag) else "other"))
        print(f"BOUNCE {msg.get('Date','')[:31]:32s} {reason:6s} "
              f"{','.join(sorted(rec))[:60]:60s} {diag[:90]}")
        for r_ in rec:
            dead[r_].append(reason)
    print(f"\n{len(dead)} distinct failed recipients across {n} bounces")
    for addr, reasons in sorted(dead.items()):
        print(f"  {addr:45s} {reasons}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
