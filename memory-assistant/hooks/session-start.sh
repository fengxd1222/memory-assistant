#!/bin/bash
# SessionStart Hook - Inject memory context at session start
set -e

MEMORY_DIR="$HOME/.claude/memory-system"
MEMORY_ASSISTANT="$HOME/.claude/plugins/memory-assistant"

# 1. Load project memory if exists
PROJECT_MEMORY_FILE=".claude-memory/CONTEXT.md"
if [ -f "$PROJECT_MEMORY_FILE" ]; then
    echo "📚 Project Context:"
    echo "=================="
    cat "$PROJECT_MEMORY_FILE"
    echo "=================="
else
    echo "ℹ️  No project context found (.claude-memory/CONTEXT.md)"
fi

# 2. Set environment variables
export MEMORY_SYSTEM_HOME="$MEMORY_DIR"
export MEMORY_ASSISTANT_ENABLED="true"

echo "🧠 Memory Assistant Plugin 已启用"
