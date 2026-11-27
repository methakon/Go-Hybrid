#!/bin/bash
ACTION_FILE="/home/ubuntu/projects/earnmoney/HUMAN_ACTION_REQUIRED.md"

if [ -f "$ACTION_FILE" ]; then
    echo "Clearing human action block..."
    rm -f "$ACTION_FILE"
    git add "$ACTION_FILE" 2>/dev/null || true
    git commit -m "Human action completed: Resuming autonomous loop" 2>/dev/null || true
    git push origin main 2>/dev/null || true
    echo "✓ Human action marked as completed! The agent will resume execution immediately."
else
    echo "No human action is currently pending. The agent is already running freely."
fi
