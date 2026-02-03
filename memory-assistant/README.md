# Memory Assistant Plugin

> Auto-capture important information during your Claude Code sessions

## Features

- **Auto-detect memory triggers**: "请记住", "我强调", "重要"
- **Smart project vs global**: Automatically saves to correct location
- **Intelligent search**: Auto-selects vector/keyword/hybrid mode
- **Cross-platform**: macOS, Linux, Windows
- **Zero configuration**: Works out of the box

## Quick Start

### Installation

```bash
# Clone to plugins directory
cd ~/.claude/plugins/
git clone https://github.com/anthropics/claude-memory memory-assistant

# Run installer
cd memory-assistant
python3 install.py
```

### Configure Hooks

Add to `~/.claude/settings.json`:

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

Windows (PowerShell):

```json
{
  "hooks": {
    "SessionStart": [
      "powershell -File ~/AppData/Roaming/claude/hooks/session-start-memory-assistant.ps1"
    ],
    "SessionEnd": [
      "powershell -File ~/AppData/Roaming/claude/hooks/session-end-memory-assistant.ps1"
    ]
  }
}
```

## Usage

### Automatic Memory Saving

Just say:

```
请记住：当前项目使用TypeScript开发前端
```

The plugin will:
1. Detect "项目" → save to project memory
2. Detect "TypeScript" → save as code pattern
3. Write to `.claude-memory/PATTERNS.md`
4. Confirm: "✅ 已保存到项目记忆"

### Searching

```
请搜索：之前说的前端框架
```

Auto-detects fuzzy query → uses vector search for semantic matching.

```
请搜索：TypeScript
```

Auto-detects exact term → uses keyword search for precise matches.

### Manual Commands

| Command | Description |
|---------|-------------|
| `请记住：[内容]` | Save to memory (auto project/global) |
| `请搜索：[关键词]` | Search memories (smart mode) |
| `请列出项目记忆` | List all project memories |
| `请列出全局记忆` | List all global memories |

## How It Works

1. **Trigger Detection**: Hooks inject skill definitions at session start
2. **Auto-Save**: When trigger pattern detected, saves to appropriate location
3. **Dual Storage**: Markdown files (readable) + vector index (searchable)
4. **Smart Search**: Analyzes query to select best search mode

## Architecture

```
memory-assistant/
├── .claude-plugin/plugin.json    # Plugin manifest
├── skills/
│   ├── remember/SKILL.md         # Remember behavior definition
│   └── recall/SKILL.md           # Recall behavior definition
├── core/
│   ├── platform.py               # Cross-platform utilities
│   ├── auto_save.py              # Auto-detection logic
│   ├── project.py                # Project identification
│   └── project_memory.py         # Project memory operations
├── hooks/
│   ├── install.py                # Hook installer
│   ├── session-start.sh          # macOS/Linux startup
│   ├── session-start.ps1         # Windows startup
│   ├── session-end.sh            # macOS/Linux shutdown
│   └── session-end.ps1           # Windows shutdown
└── install.py                    # Plugin installer
```

## Troubleshooting

**Memories not saving:**
- Check hooks are configured in settings.json
- Verify `.claude/plugins/memory-assistant/` exists
- Check SessionStart hook ran (look for "🧠 Memory Assistant Plugin 已启用")

**Search not working:**
- Run `python3 ~/.claude/memory-system/memory.py index` to rebuild index
- Check `~/.claude/memory-system/vectors.db` exists

**Windows issues:**
- Use PowerShell, not cmd.exe
- Check execution policy: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

## Development

```bash
# Run tests
pytest tests/ -v

# Test specific platform
pytest tests/test_cross_platform.py -v

# Test specific skill
pytest tests/test_remember_skill.py -v
```

## License

MIT
