#!/bin/bash
DIR="/home/ubuntu/projects/earnmoney"
cd "$DIR" || exit 1

echo "🔄 Restarting Autonomous Agent..."
./stop_agent.sh
sleep 2
./start_agent.sh
echo "✓ Agent restarted with current TASK.md!"
