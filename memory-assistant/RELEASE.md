# Memory Assistant v1.0.0 Release

## What's New

This is a complete redesign of the memory system, transforming it from an MCP-based approach to a plugin/skill architecture that works globally without per-project configuration.

### Key Features

1. **Zero Configuration**: Just install and it works
2. **Auto-Detection**: Recognizes when you want to save something
3. **Smart Search**: Automatically picks the best search mode
4. **Cross-Platform**: Works on Mac, Windows, Linux

## Installation

```bash
cd ~/.claude/plugins/
git clone https://github.com/anthropics/claude-memory memory-assistant
cd memory-assistant
python3 install.py
```

## Migration from MCP

If you were using the MCP-based version:

1. Remove old MCP config:
   ```bash
   # Remove .mcp.json files from project directories
   rm .mcp.json
   ```

2. Install new plugin:
   ```bash
   cd ~/.claude/plugins/
   git clone https://github.com/anthropics/claude-memory memory-assistant
   cd memory-assistant
   python3 install.py
   ```

3. Configure hooks in `~/.claude/settings.json`:
   ```json
   {
     "hooks": {
       "SessionStart": [
         "bash ~/.claude/hooks/session-start-memory-assistant.sh"
       ],
       "SessionEnd": [
         "bash ~/.claude/hooks/session-end-memory-assistant.sh"
       ]
     }
   }
   ```

4. Your existing memories are preserved in `~/.claude/memory-system/`

## Breaking Changes

- No longer uses MCP protocol
- Hooks must be configured in `~/.claude/settings.json`
- Project memories now stored in `.claude-memory/` instead of project root

## Known Issues

- Windows PowerShell execution policy may need adjustment
- Very large memory files (>10k entries) may slow search

## Next Release

- Web UI for browsing memories
- Memory export/import
- Enhanced privacy options
