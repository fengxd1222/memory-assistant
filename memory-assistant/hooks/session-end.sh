#!/bin/bash
# SessionEnd Hook - Index new memories for search

MEMORY_DIR="$HOME/.claude/memory-system"
PYTHON_CMD="${PYTHON_CMD:-python3}"

# Rebuild vector index if there are new memories
if [ -d "$MEMORY_DIR" ]; then
    # Check if there are new memories
    GLOBAL_MEM="$MEMORY_DIR/global/MEMORY.md"
    PROJECT_MEM=".claude-memory/CONTEXT.md"

    if [ -f "$GLOBAL_MEM" ] || [ -f "$PROJECT_MEM" ]; then
        # Rebuild index in background
        $PYTHON_CMD -c "
import sys
sys.path.insert(0, '$MEMORY_DIR')
from core.search import MemorySearch
searcher = MemorySearch()
searcher.index_memories()
print('✅ 记忆索引已更新')
" 2>/dev/null &
    fi
fi

echo "👋 Session ended."
