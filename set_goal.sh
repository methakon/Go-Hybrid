#!/bin/bash
DIR="/home/ubuntu/projects/earnmoney"
TASK_FILE="$DIR/TASK.md"

if [ -z "$1" ]; then
    echo "Usage: ./set_goal.sh \"Your new instruction or goal description\""
    echo "Current goal is:"
    cat "$TASK_FILE"
    exit 1
fi

echo "# Current Autonomous Agent Objective" > "$TASK_FILE"
echo "" >> "$TASK_FILE"
echo "Updated: $(date)" >> "$TASK_FILE"
echo "Goal: $1" >> "$TASK_FILE"

echo "✓ New goal set in TASK.md!"
echo "The autonomous conductor will pick this up on its next cycle automatically."
