#!/bin/bash
SESSION="earnmoney"

if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "Stopping background agent '$SESSION'..."
    tmux kill-session -t "$SESSION"
    echo "✓ Agent session stopped."
else
    echo "Agent session '$SESSION' is not currently running."
fi
