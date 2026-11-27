#!/bin/bash
SESSION="earnmoney"

if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "Connecting to live agent screen... (Press Ctrl+B then D to detach safely)"
    sleep 1
    tmux attach-session -t "$SESSION"
else
    echo "Agent session '$SESSION' is not running. Start it with ./start_agent.sh"
fi
