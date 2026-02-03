# Memory Assistant Plugin - User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Basic Usage](#basic-usage)
5. [Advanced Features](#advanced-features)
6. [Memory Types and Scopes](#memory-types-and-scopes)
7. [Search Modes](#search-modes)
8. [Platform-Specific Notes](#platform-specific-notes)
9. [Troubleshooting](#troubleshooting)
10. [FAQ](#faq)

## Introduction

The Memory Assistant Plugin automatically captures important information during your Claude Code sessions. It intelligently determines whether to save information to project-specific memory or global memory, and provides smart search capabilities that automatically select the best search mode based on your query.

### Key Benefits

- **Zero Configuration**: Works out of the box with sensible defaults
- **Automatic Detection**: Recognizes when you want to save something
- **Smart Categorization**: Automatically sorts memories by type and scope
- **Intelligent Search**: Finds relevant information using semantic or exact matching
- **Cross-Platform**: Works seamlessly on macOS, Linux, and Windows

## Installation

### Prerequisites

- Claude Code installed
- Python 3.6 or higher
- Git (optional, for cloning)

### Step 1: Download the Plugin

**Option A: Clone from Git Repository**

```bash
cd ~/.claude/plugins/
git clone https://github.com/anthropics/claude-memory memory-assistant
```

**Option B: Download and Extract**

1. Download the latest release from GitHub
2. Extract to `~/.claude/plugins/memory-assistant` (macOS/Linux)
   or `%APPDATA%\claude\plugins\memory-assistant` (Windows)

### Step 2: Run the Installer

```bash
cd ~/.claude/plugins/memory-assistant
python3 install.py
```

On Windows, use:

```powershell
cd $env:APPDATA\claude\plugins\memory-assistant
python install.py
```

### Step 3: Verify Installation

Check that the plugin files are in place:

```bash
ls ~/.claude/plugins/memory-assistant/
```

You should see:
- `.claude-plugin/`
- `skills/`
- `core/`
- `hooks/`
- `install.py`

## Configuration

### Configure Hooks

The plugin uses Claude Code's hooks system to automatically load at session start and clean up at session end.

#### macOS/Linux

Edit `~/.claude/settings.json`:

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

#### Windows (PowerShell)

Edit `%APPDATA%\claude\settings.json`:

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

### Verify Configuration

Restart Claude Code. You should see:

```
🧠 Memory Assistant Plugin 已启用
```

If working in a project with existing memory:

```
📚 Project Context:
==================
[Your project context will appear here]
==================
```

## Basic Usage

### Saving Memories

#### Automatic Triggers

The plugin automatically detects when you want to save information. Use any of these trigger phrases:

- "请记住：[content]"
- "记住：[content]"
- "我强调：[content]"
- "重要：[content]"
- "注意：[content]"

#### Examples

**Save project-specific information:**

```
请记住：当前项目使用TypeScript开发前端，后端用Python FastAPI
```

Result: Saved to `.claude-memory/PATTERNS.md`

**Save global preferences:**

```
请记住：我喜欢用4空格缩进，不用tab
```

Result: Saved to `~/.claude/memory-system/global/PREFERENCES.md`

**Save important knowledge:**

```
重要：数据库密码存储在.env.local文件中，不要提交到git
```

Result: Saved to `~/.claude/memory-system/global/MEMORY.md`

### Searching Memories

#### Automatic Search Mode Detection

The plugin automatically selects the best search mode based on your query:

**Fuzzy/Semantic Queries (Vector Search):**

```
请搜索：之前说的前端框架
请搜索：那个关于部署的问题
请搜索：类似的bug修复
```

**Exact Term Queries (Keyword Search):**

```
请搜索：TypeScript
请搜索：FastAPI
请搜索：.env.local
```

#### Search Examples

```
请搜索：前端
```

Returns memories containing "前端" with relevance scores.

```
请搜索：项目架构
```

Uses semantic search to find related architectural discussions.

### Listing Memories

**List project memories:**

```
请列出项目记忆
```

**List global memories:**

```
请列出全局记忆
```

## Advanced Features

### Memory Categories

The plugin automatically categorizes memories:

| Category | Trigger Keywords | Storage Location |
|----------|-----------------|------------------|
| Pattern | "项目", "前端", "后端", "架构", "技术栈" | `.claude-memory/PATTERNS.md` |
| Knowledge | General information | `~/.claude/memory-system/global/MEMORY.md` |
| Preference | "我喜欢", "我偏好", "我习惯" | `~/.claude/memory-system/global/PREFERENCES.md` |
| Lesson | "教训", "学到", "注意" | `~/.claude/memory-system/global/LESSONS.md` |

### Memory Scopes

**Project Memory:**
- Saved to `.claude-memory/` in your project directory
- Automatically loaded when you work on that project
- Ideal for: technical stack, architecture, patterns, project-specific decisions

**Global Memory:**
- Saved to `~/.claude/memory-system/`
- Available across all projects
- Ideal for: preferences, general knowledge, lessons learned

### Direct Memory Access

You can directly edit memory files:

**Project Memory:**
```bash
# View project patterns
cat .claude-memory/PATTERNS.md

# View project context
cat .claude-memory/CONTEXT.md

# View project lessons
cat .claude-memory/LESSONS.md
```

**Global Memory:**
```bash
# View global preferences
cat ~/.claude/memory-system/global/PREFERENCES.md

# View global knowledge
cat ~/.claude/memory-system/global/MEMORY.md
```

## Memory Types and Scopes

### Automatic Scope Detection

The plugin intelligently determines whether to save to project or global memory based on content analysis:

**Project Memory Triggers:**
- "项目", "当前项目", "这个项目"
- "前端", "后端", "技术栈"
- "部署", "架构", "代码"
- "项目使用", "我们用"

**Global Memory Triggers:**
- "我喜欢", "我偏好", "我习惯"
- "风格", "主题", "配置"
- Any content without project-specific keywords

### Category Examples

**Pattern (Project):**
```
请记住：项目使用React + TypeScript + Tailwind CSS
```

**Knowledge (Global):**
```
请记住：Python虚拟环境应该用venv而不是virtualenv
```

**Preference (Global):**
```
请记住：我喜欢用vim作为默认编辑器
```

**Lesson (Global):**
```
请记住：永远不要在git中提交.env文件
```

## Search Modes

### Vector Search (Semantic)

**Best for:** Fuzzy descriptions, questions about meaning, "I remember something about..."

**Examples:**
- "之前说的部署问题"
- "那个关于API的讨论"
- "类似的bug"

**How it works:** Uses embeddings to find semantically similar content, even if exact words don't match.

### Keyword Search (Exact)

**Best for:** Specific terms, tech stack names, file names

**Examples:**
- "TypeScript"
- "FastAPI"
- ".env.local"

**How it works:** Matches exact words and phrases for precise results.

### Hybrid Search (Combined)

**Default mode** when uncertain. Combines vector and keyword search for comprehensive results.

## Platform-Specific Notes

### macOS

**Permissions:**
- No special permissions required
- Hooks stored in `~/.claude/hooks/`

**Python:**
- Use `python3` command
- System Python or Homebrew Python both work

### Linux

**Permissions:**
- May need to mark hook scripts as executable:
  ```bash
  chmod +x ~/.claude/hooks/*.sh
  ```

**Python:**
- Use `python3` command
- Ensure Python 3.6+ is installed

### Windows

**PowerShell Execution Policy:**

If you get "execution of scripts is disabled" error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Path Translation:**
- `~` translates to `%USERPROFILE%`
- Hooks in `%APPDATA%\claude\hooks\`

**Python:**
- Use `python` command (not `python3`)
- Ensure Python is in PATH

## Troubleshooting

### Memories Not Saving

**Symptom:** "请记住" commands don't save anything.

**Solutions:**

1. Check hooks are configured:
   ```bash
   cat ~/.claude/settings.json | grep -A5 hooks
   ```

2. Verify plugin exists:
   ```bash
   ls ~/.claude/plugins/memory-assistant/
   ```

3. Check SessionStart hook ran:
   - Look for "🧠 Memory Assistant Plugin 已启用" message
   - If missing, check hook path is correct

4. Check file permissions:
   ```bash
   ls -la ~/.claude/hooks/session-start-memory-assistant.sh
   # Should be executable (rwxr-xr-x)
   ```

### Search Not Working

**Symptom:** "请搜索" returns no results.

**Solutions:**

1. Rebuild index:
   ```bash
   python3 ~/.claude/memory-system/memory.py index
   ```

2. Check vector database exists:
   ```bash
   ls ~/.claude/memory-system/vectors.db
   ```

3. Verify memories exist:
   ```bash
   # Check project memory
   ls .claude-memory/

   # Check global memory
   ls ~/.claude/memory-system/global/
   ```

### Windows PowerShell Issues

**Symptom:** Hooks don't run on Windows.

**Solutions:**

1. Check execution policy:
   ```powershell
   Get-ExecutionPolicy -List
   ```

2. Set to RemoteSigned:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

3. Use PowerShell, not cmd.exe:
   - Right-click → "Run with PowerShell"

### Plugin Not Loading

**Symptom:** No "Memory Assistant Plugin 已启用" message.

**Solutions:**

1. Verify settings.json syntax:
   ```bash
   python3 -m json.tool ~/.claude/settings.json
   ```

2. Check hook file paths are correct for your platform:
   - macOS/Linux: `~/.claude/hooks/`
   - Windows: `~/AppData/Roaming/claude/hooks/`

3. Restart Claude Code completely

## FAQ

### Q: Can I use this without the memory-system core?

A: Yes, the plugin includes fallback mode that saves directly to Markdown files if the vector database is not available.

### Q: Will my memories be synced across machines?

A: Project memories (`.claude-memory/`) can be synced via Git. Global memories (`~/.claude/memory-system/`) need to be synced separately (e.g., with Dropbox, GitHub, etc.).

### Q: Can I edit memory files directly?

A: Yes, all memory files are plain Markdown. You can edit them directly in any text editor.

### Q: How do I delete a memory?

A: Edit the relevant Markdown file and remove the entry. Then rebuild the search index:
```bash
python3 ~/.claude/memory-system/memory.py index
```

### Q: Does this work with multiple projects?

A: Yes, each project has its own `.claude-memory/` directory. The plugin automatically loads the correct memory based on your current working directory.

### Q: Can I disable the plugin temporarily?

A: Remove or comment out the hooks in `~/.claude/settings.json`:
```json
{
  "hooks": {
    "SessionStart": [
      // "bash ~/.claude/hooks/session-start-memory-assistant.sh"
    ]
  }
}
```

### Q: What languages are supported?

A: The trigger phrases ("请记住", "我强调", etc.) are Chinese, but the content can be in any language. You can modify the trigger patterns in the skill files.

### Q: How much disk space does this use?

A: Minimal. Text-only Markdown files and a small SQLite database (~1-5 MB for typical usage).

## Support

For issues, questions, or contributions:

- GitHub Issues: https://github.com/anthropics/claude-memory/issues
- Documentation: See `docs/ARCHITECTURE.md` for technical details

## License

MIT License - See LICENSE file for details.
