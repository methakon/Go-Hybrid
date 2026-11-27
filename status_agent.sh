#!/bin/bash
SESSION="earnmoney"
DIR="/home/ubuntu/projects/earnmoney"

cd "$DIR" || exit 1

echo "=========================================="
echo "🤖 Autonomous Agent Status"
echo "=========================================="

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
