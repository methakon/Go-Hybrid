#!/usr/bin/env python3
"""Mailbox watchdog — prints NEW inbound mail since last tick, nothing otherwise.

Deterministic across ticks: persists the highest-seen UID in a state file and
prints only messages with UID > last-seen. First run establishes the baseline
and prints one line, so the scheduler's first tick is not "silent".

Reads the same mailbox as mail_client (swarna@berhampore.in) where owner
instructions and agency replies both land. No secrets in output.
"""
import os
import sys
import ssl
import imaplib

_HOME = os.environ.get("HOME") or os.path.expanduser("~")

STATE = os.path.join(_HOME, ".hermes/cache/mailwatch_uid")

ENV = {}
with open(os.path.join(_HOME, ".email.env")) as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            ENV[k.strip()] = v.strip().strip('"').strip("'")

HOST = ENV.get("MAIL_IMAP_HOST", "mail.berhampore.in")
PORT = int(ENV.get("MAIL_IMAP_PORT", "993"))
USER = ENV.get("MAIL_USER", "")
PASS = ENV.get("MAIL_PASS", "")


def main():
    if not USER or not PASS:
        print("mailwatch: MAIL_USER/PASS not configured")
        return 1

    last_uid = 0
    if os.path.exists(STATE):
        try:
            last_uid = int(open(STATE).read().strip())
        except ValueError:
            last_uid = 0

    try:
        ctx = ssl.create_default_context()
        with imaplib.IMAP4_SSL(HOST, PORT, ssl_context=ctx, timeout=20) as m:
            m.login(USER, PASS)
            m.select("INBOX")
            res, data = m.uid("search", None, "ALL")
            if res != "OK":
                print("mailwatch: SEARCH failed")
                return 1
            uids = [int(x) for x in data[0].split()] if data[0] else []
    except Exception as e:
        print("mailwatch: IMAP error:", e)
        return 1

    if not uids:
        return 0

    max_uid = max(uids)
    new = [u for u in uids if u > last_uid]
    if not new:
        return 0

    # persist before printing so a crash never re-reports
    with open(STATE, "w") as f:
        f.write(str(max_uid))

    if last_uid == 0:
        print(f"mailwatch: baseline set at UID {max_uid} ({len(new)} existing messages); new mail reported from next tick")
        return 0

    print(f"mailwatch: {len(new)} NEW message(s) (UID > {last_uid})")
    ctx = ssl.create_default_context()
    with imaplib.IMAP4_SSL(HOST, PORT, ssl_context=ctx, timeout=20) as m:
        m.login(USER, PASS)
        m.select("INBOX")
        for u in sorted(new)[-10:]:
            r, d = m.uid("fetch", str(u), "(RFC822.HEADER)")
            if r == "OK" and d[0]:
                raw = d[0][1]
                import email
                msg = email.message_from_bytes(raw)
                print(f"  - UID {u} | {msg.get('From','?')} | {msg.get('Subject','(no subject)')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
