# SessionEnd Hook - Windows version

$MEMORY_DIR = "$env:APPDATA\claude\memory-system"

if (Test-Path $MEMORY_DIR) {
    # Rebuild index
    $GLOBAL_MEM = "$MEMORY_DIR\global\MEMORY.md"
    $PROJECT_MEM = ".claude-memory\CONTEXT.md"

    if (Test-Path $GLOBAL_MEM -or Test-Path $PROJECT_MEM) {
        # Index in background using Start-Job
        $scriptBlock = {
            param($MEMORY_DIR)
            $pythonCode = @"
import sys
sys.path.insert(0, '$MEMORY_DIR')
from core.search import MemorySearch
searcher = MemorySearch()
searcher.index_memories()
"@
            python -c $pythonCode
        }
        Start-Job -ScriptBlock $scriptBlock -ArgumentList $MEMORY_DIR | Out-Null
        Write-Host "🔄 Memory index updated in background."
    }
}

Write-Host "👋 Session ended."
