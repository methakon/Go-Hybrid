#!/usr/bin/env python3
"""Forward new conductor log lines to Telegram; credentials come only from environment."""
import html
import os
import sys
import time
import urllib.request
import urllib.parse

LOG_FILE = os.environ.get("EARNMONEY_LOG_FILE", "/home/ubuntu/projects/earnmoney/agent.log")
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


def send(text: str) -> None:
    if not TOKEN or not CHAT_ID:
        raise RuntimeError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are required")
    text = text[-3900:]
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data)
    with urllib.request.urlopen(req, timeout=20) as response:
        if response.status != 200:
            raise RuntimeError(f"Telegram HTTP {response.status}")


def main() -> None:
    if not TOKEN or not CHAT_ID:
        print("Telegram credentials missing; logger not started", file=sys.stderr)
        raise SystemExit(2)
    with open(LOG_FILE, "a+", encoding="utf-8") as fh:
        fh.seek(0, os.SEEK_END)
        pending, last = [], time.monotonic()
        while True:
            line = fh.readline()
            if line:
                pending.append(line.rstrip())
            if pending and (len(pending) >= 20 or time.monotonic() - last >= 10):
                send("EarnMoney log\n" + "\n".join(pending[-20:]))
                pending, last = [], time.monotonic()
            if not line:
                time.sleep(0.5)


if __name__ == "__main__":
    main()
