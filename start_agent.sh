#!/bin/bash
SESSION="earnmoney"
DIR="/home/ubuntu/projects/earnmoney"

cd "$DIR" || exit 1

if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "⚠️ Agent session '$SESSION' is already running!"
    echo "Use './status_agent.sh' or './attach_agent.sh' to inspect."
    exit 0
fi

echo "🚀 Starting Autonomous Agent in background tmux session '$SESSION'..."
tmux new-session -d -s "$SESSION" "python3 autonomous_conductor.py 2>&1 | tee -a agent.log"
sleep 1

if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "✓ Agent successfully launched 24/7 in background!"
    echo "You can safely close this terminal or shut down your laptop anytime."
    echo ""
    echo "Commands:"
    echo "  ./status_agent.sh   - View live logs and execution state"
    echo "  ./attach_agent.sh   - Open the live interactive agent screen"
    echo "  ./stop_agent.sh     - Stop the background agent"
else
    echo "❌ Failed to start tmux session. Check agent.log for details."
fi
