#!/bin/bash
SESSION="earnmoney"
DIR="/home/ubuntu/projects/earnmoney"
ACTION_FILE="$DIR/HUMAN_ACTION_REQUIRED.md"

cd "$DIR" || exit 1

echo "=========================================="
echo "🤖 Autonomous Agent Status"
echo "Time (IST): $(date '+%d-%m-%Y %H:%M:%S IST')"
echo "=========================================="

if [ -f "$ACTION_FILE" ]; then
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║  🚨 ACTION REQUIRED FROM YOU (HUMAN VERIFICATION NEEDED)      ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    cat "$ACTION_FILE"
    echo ""
    echo "👉 Once you complete this action, run: ./resume_agent.sh"
    echo "=========================================="
fi

if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "State: 🟢 RUNNING 24/7 in background tmux session"
else
    echo "State: 🔴 STOPPED"
fi

echo ""
echo "=== Last 20 lines of agent.log ==="
if [ -f "agent.log" ]; then
    tail -n 20 agent.log
else
    echo "(No agent.log yet)"
fi

echo ""
echo "=== Git Status ==="
git status -s
