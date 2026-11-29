#!/usr/bin/env python3
"""Two-way Telegram interface:
1. Forwards conductor log lines to Telegram.
2. Listens for user guidance sent in Telegram and injects it into active agent cycles.
"""
import datetime
import html
import json
import os
import sys
import threading
import time
import urllib.parse
import urllib.request
import zoneinfo

IST = zoneinfo.ZoneInfo("Asia/Kolkata")
LOG_FILE = os.environ.get("EARNMONEY_LOG_FILE", "/home/ubuntu/projects/earnmoney/agent.log")
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
GUIDANCE_FILE = "/home/ubuntu/projects/earnmoney/TELEGRAM_GUIDANCE.md"


def send(text: str) -> None:
    if not TOKEN or not CHAT_ID:
        return
    text = text[-3900:]
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data)
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            pass
    except Exception as e:
        print(f"[Telegram Send Error]: {e}", file=sys.stderr)


def poll_incoming_guidance() -> None:
    """Continuously poll for messages from the owner and save them to TELEGRAM_GUIDANCE.md."""
    last_update_id = 0
    print("[Telegram Poller]: Started polling for owner guidance...", flush=True)
    
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={last_update_id + 1}&timeout=10"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            
            if data.get("ok") and data.get("result"):
                for update in data["result"]:
                    last_update_id = max(last_update_id, update.get("update_id", 0))
                    msg = update.get("message", {})
                    sender_id = str(msg.get("chat", {}).get("id", ""))
                    text = msg.get("text", "").strip()

                    # Only accept guidance from the authorized CHAT_ID
                    if sender_id == str(CHAT_ID) and text:
                        now_str = datetime.datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S IST")
                        print(f"[Telegram Guidance Received at {now_str}]: {text}", flush=True)
                        
                        # Append to guidance file for conductor
                        with open(GUIDANCE_FILE, "a", encoding="utf-8") as f:
                            f.write(f"\n- [{now_str}] {text}\n")
                        
                        # Also save to MySQL shared memory if possible
                        try:
                            import pymysql
                            conn = pymysql.connect(
                                host="10.0.1.35", user="llmbrain", password="LlmBrain_2026_Secure#99",
                                database="llm_brain", charset="utf8mb4", autocommit=True
                            )
                            with conn.cursor() as cur:
                                cur.execute(
                                    "INSERT INTO long_term_memories (category, fact_key, memory_value) "
                                    "VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE memory_value = VALUES(memory_value)",
                                    ("owner_live_guidance", f"guidance_{int(time.time())}", text)
                                )
                            conn.close()
                        except Exception as dbe:
                            print(f"[MySQL Guidance Save Error]: {dbe}", file=sys.stderr)

                        # Confirm receipt on Telegram
                        reply = (
                            f"🎯 <b>Guidance Received!</b>\n\n"
                            f"<i>\"{html.escape(text)}\"</i>\n\n"
                            f"✅ Injected into active agent cycle context ({now_str})."
                        )
                        send(reply)
        except Exception as e:
            time.sleep(5)
        time.sleep(1)


def main() -> None:
    if not TOKEN or not CHAT_ID:
        print("Telegram credentials missing; logger not started", file=sys.stderr)
        raise SystemExit(2)

    # Start poller thread
    poller = threading.Thread(target=poll_incoming_guidance, daemon=True)
    poller.start()

    # Log tail loop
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
