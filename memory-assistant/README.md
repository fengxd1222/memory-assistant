# Memory Assistant Plugin

Auto-captures important information during your Claude Code sessions.

## Installation

```bash
# Clone or copy this directory to ~/.claude/plugins/memory-assistant
cp -r memory-assistant ~/.claude/plugins/

# Run install script
python3 ~/.claude/plugins/memory-assistant/install.py
```

## Usage

No configuration needed! The plugin automatically:
- Detects "请记住", "记住", "我强调", "重要", "注意" triggers
- Saves to project or global memory based on content
- Provides smart search (auto-detects fuzzy vs exact queries)

## Manual Commands

- `请记住：[内容]` - Save memory
- `请搜索：[关键词]` - Search memories
- `请列出项目记忆` - List project memories
- `请列出全局记忆` - List global memories
