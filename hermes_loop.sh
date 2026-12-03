#!/usr/bin/env bash
set -u
WORKDIR="$HOME/projects/earnmoney"
HERMES_BIN="$HOME/.local/bin/hermes"
LOG_FILE="$WORKDIR/logs/hermes_loop.log"
OUT_TMP="/tmp/hermes_last_cycle.txt"
mkdir -p "$WORKDIR/logs"
cd "$WORKDIR"

send_telegram() {
    local msg="$1"
    python3 - "$msg" << 'PYEOF'
import os, sys, json, urllib.request
env = {}
env_file = os.path.expanduser("~/.hermes/.env")
if os.path.isfile(env_file):
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
tok = env.get("TELEGRAM_BOT_TOKEN", "")
cid = env.get("TELEGRAM_HOME_CHANNEL", "")
if not tok or not cid:
    sys.exit(0)
text = sys.argv[1][:3800]
req = urllib.request.Request(
    f"https://api.telegram.org/bot{tok}/sendMessage",
    data=json.dumps({"chat_id": cid, "text": text}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
try:
    urllib.request.urlopen(req, timeout=15)
except Exception as e:
    print(f"Telegram send error: {e}")
PYEOF
}

extract_summary() {
    python3 - "$1" << 'PYEOF'
import sys, re
raw = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
# Strip ANSI escape codes
raw = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", raw)
# Extract text between last "☤ Hermes" and "Resume this session" or end
parts = raw.split("☤ Hermes")
if len(parts) > 1:
    tail = parts[-1].split("Resume this session")[0]
    tail = re.sub(r"─{5,}", "", tail).strip()
    print(tail[:3200])
else:
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    print("\n".join(lines[-15:])[:3200])
PYEOF
}

cycle=1
while true; do
    ts="$(TZ=Asia/Kolkata date '+%d-%m-%Y %H:%M:%S IST')"
    echo "[$ts] === Starting Hermes Autonomous Cycle #$cycle ===" >> "$LOG_FILE"
    "$HERMES_BIN" chat \
        --oneshot \
        --query-file "$WORKDIR/HERMES_LOOP_PROMPT.txt" \
        --in "$WORKDIR" \
        -s earnmoney-project,cyber-fraud-prevention,git-bounties-earnings \
        --yolo \
        --run-budget 2700 \
        --max-turns 100 \
        > "$OUT_TMP" 2>&1 || true
    cat "$OUT_TMP" >> "$LOG_FILE"
    summary="$(extract_summary "$OUT_TMP")"
    ts_end="$(TZ=Asia/Kolkata date '+%d-%m-%Y %H:%M:%S IST')"
    if [ -n "$summary" ]; then
        send_telegram "[EarnMoney Cycle #$cycle | $ts_end]
$summary" >> "$LOG_FILE" 2>&1
    fi
    sleep_sec=45
    if grep -qiE "all fallback providers failed|rate.?limit|429|quota|no response|api.?error|connection.?error" "$OUT_TMP" 2>/dev/null && ! grep -q "☤ Hermes" "$OUT_TMP" 2>/dev/null; then
        sleep_sec=300
    fi
    echo "[$ts_end] === Cycle #$cycle finished; sleeping ${sleep_sec}s ===" >> "$LOG_FILE"
    cycle=$((cycle + 1))
    sleep "$sleep_sec"
done
