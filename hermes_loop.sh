#!/usr/bin/env bash
set -u
WORKDIR="/home/ubuntu/projects/earnmoney"
HERMES_BIN="/home/ubuntu/.local/bin/hermes"
LOG_FILE="$WORKDIR/logs/hermes_loop.log"
mkdir -p "$WORKDIR/logs"
cd "$WORKDIR"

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
        --run-budget 600 \
        --max-turns 40 \
        >> "$LOG_FILE" 2>&1 || true
    ts_end="$(TZ=Asia/Kolkata date '+%d-%m-%Y %H:%M:%S IST')"
    echo "[$ts_end] === Cycle #$cycle finished; sleeping 45s ===" >> "$LOG_FILE"
    cycle=$((cycle + 1))
    sleep 45
done
