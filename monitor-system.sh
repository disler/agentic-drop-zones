#!/bin/bash

# System monitoring script to check for resource issues

echo "🔍 System Resource Monitor"
echo "=========================="

echo "📊 Current Load:"
uptime

echo ""
echo "💾 Memory Usage:"
free -h

echo ""
echo "🐳 Docker Containers:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Image}}"

echo ""
echo "⚡ Top CPU Processes:"
ps aux --sort=-%cpu | head -5

echo ""
echo "🔍 Checking for Claude processes:"
CLAUDE_PROCS=$(ps aux | grep -E "(claude|node.*claude)" | grep -v grep | wc -l)
if [ $CLAUDE_PROCS -gt 0 ]; then
    echo "⚠️  Found $CLAUDE_PROCS Claude processes:"
    ps aux | grep -E "(claude|node.*claude)" | grep -v grep
else
    echo "✅ No Claude processes found"
fi

echo ""
echo "🔍 Checking for agentic containers:"
AGENTIC_CONTAINERS=$(docker ps -a | grep agentic | wc -l)
if [ $AGENTIC_CONTAINERS -gt 0 ]; then
    echo "⚠️  Found $AGENTIC_CONTAINERS agentic containers:"
    docker ps -a | grep agentic
else
    echo "✅ No agentic containers found"
fi