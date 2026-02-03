# SessionStart Hook - Windows version

$MEMORY_DIR = "$env:APPDATA\claude\memory-system"
$MEMORY_ASSISTANT = "$env:APPDATA\claude\plugins\memory-assistant"

# 1. Load project memory if exists
$PROJECT_MEMORY_FILE = ".claude-memory\CONTEXT.md"
if (Test-Path $PROJECT_MEMORY_FILE) {
    Write-Host "📚 Project Context:"
    Write-Host "=================="
    Get-Content $PROJECT_MEMORY_FILE
    Write-Host "=================="
} else {
    Write-Host "ℹ️  No project context found (.claude-memory\CONTEXT.md)"
}

# 2. Set environment variables
$env:MEMORY_SYSTEM_HOME = $MEMORY_DIR
$env:MEMORY_ASSISTANT_ENABLED = "true"

Write-Host "🧠 Memory Assistant Plugin 已启用"
