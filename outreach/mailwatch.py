#!/usr/bin/env python3
"""Mailbox monitor — prints the highest-seen mailbox UID, one stable line.

Used as a cron *monitor* (change-detector), not a reporter. Output is exactly
`MAX_UID <n>` every tick, so unchanged mail = identical bytes = the agent is
suppressed. When new mail arrives the UID rises, the line changes, and the agent
wakes with the diff. The agent then reads full bodies itself via mail_client.

Reads the same mailbox as mail_client (swarna@berhampore.in) where owner
instructions and agency replies both land. No secrets in output.
"""
import os
import sys
import ssl
import imaplib

_HOME = os.environ.get("HOME") or os.path.expanduser("~")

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
        print("MAILWATCH_ERR no credentials")
        return 1

    try:
        ctx = ssl.create_default_context()
        with imaplib.IMAP4_SSL(HOST, PORT, ssl_context=ctx, timeout=20) as m:
            m.login(USER, PASS)
            m.select("INBOX")
            res, data = m.uid("search", None, "ALL")
            if res != "OK":
                print("MAILWATCH_ERR SEARCH failed")
                return 1
            uids = [int(x) for x in data[0].split()] if data[0] else []
    except Exception as e:
        print("MAILWATCH_ERR", e)
        return 1

    # stable single line: max uid (0 if empty)
    print(f"MAX_UID {max(uids) if uids else 0}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
