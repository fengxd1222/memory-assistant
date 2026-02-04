#!/usr/bin/env python3
"""
Smart installer for Memory Assistant Plugin.
Handles CLAUDE.md injection, settings.json configuration, and cross-platform setup.
"""
import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


class Installer:
    """Smart installer with configuration management."""

    CLAUDE_MD_MARKER = "<!-- MEMORY_ASSISTANT_v1.0 -->"

    def __init__(self):
        try:
            from memory_assistant.core.platform import PlatformConfig
        except ImportError:
            from core.platform import PlatformConfig
        self.platform = PlatformConfig()
        self.claude_dir = self.platform.get_claude_dir()
        self.plugin_dir = self.claude_dir / "plugins" / "memory-assistant"

    def inject_claude_md_instructions(self) -> bool:
        """Inject memory assistant instructions into CLAUDE.md."""
        claude_md = self.claude_dir / "CLAUDE.md"

        instructions = f"""
{self.CLAUDE_MD_MARKER}
## 🧠 Memory Assistant - 自动记忆系统

**CRITICAL**: 你必须主动检测用户消息中的记忆触发词，并自动调用相应的 MCP 工具。

### 📝 记忆保存触发词

当用户消息包含以下**任一触发词**时，**立即**调用 `mcp__memory__memory_remember` 工具：

- "请记住"
- "记住"
- "我强调"
- "重要:"
- "注意:"
- "不要忘记"
- "务必记住"

### 🎯 自动分类规则

**Scope 检测**（保存位置）：

**Project Memory** (scope="project"):
- 包含关键词: "项目"、"当前项目"、"这个项目"
- 包含关键词: "前端"、"后端"、"架构"、"技术栈"
- 包含关键词: "部署"、"代码"、"我们用"
- 示例: "当前项目使用 TypeScript 开发前端"

**Global Memory** (scope="global"):
- 包含关键词: "我喜欢"、"我偏好"、"我习惯"
- 包含关键词: "风格"、"主题"、"配置"
- 默认情况（不包含项目关键词）
- 示例: "我喜欢用 dark mode 主题"

**Category 检测**（记忆类型）：

- **pattern**: 技术栈、架构、代码模式
- **preference**: 个人偏好、习惯
- **lesson**: 经验教训、踩坑记录
- **knowledge**: 默认类别

### 🔍 搜索触发词

当用户消息包含以下**任一触发词**时，**立即**调用 `mcp__memory__memory_recall` 工具：

- "请搜索:"
- "搜索:"
- "找一下:"
- "我记得"
- "之前说过"
- "回忆一下"

**Search Mode 自动检测**：

- **Vector Search** (mode="vector"): 模糊查询，如 "之前说的"、"那个"、"类似的"
- **Keyword Search** (mode="keyword"): 精确术语，如 "TypeScript"、"API"
- **Hybrid Search** (mode="hybrid"): 默认模式

### 💡 调用示例

**示例 1: 保存项目记忆**

用户: "请记住：当前项目使用 TypeScript 开发前端"

你应该：
1. 检测到触发词 "请记住"
2. 提取内容: "当前项目使用 TypeScript 开发前端"
3. 检测到 "项目"、"TypeScript"、"前端" → scope="project", category="pattern"
4. 调用工具:
```json
{{
  "content": "当前项目使用 TypeScript 开发前端",
  "scope": "project",
  "category": "pattern"
}}
```
5. 向用户确认: "✅ 已保存到项目记忆"

**示例 2: 保存全局偏好**

用户: "记住：我喜欢用 4 空格缩进"

你应该：
1. 检测到触发词 "记住"
2. 提取内容: "我喜欢用 4 空格缩进"
3. 检测到 "我喜欢" → scope="global", category="preference"
4. 调用工具:
```json
{{
  "content": "我喜欢用 4 空格缩进",
  "scope": "global",
  "category": "preference"
}}
```
5. 向用户确认: "✅ 已保存到全局偏好"

**示例 3: 搜索记忆**

用户: "请搜索：之前说的前端框架"

你应该：
1. 检测到触发词 "请搜索"
2. 提取查询: "之前说的前端框架"
3. 检测到 "之前说的" → mode="vector"（模糊查询）
4. 调用工具:
```json
{{
  "query": "之前说的前端框架",
  "mode": "vector",
  "limit": 5
}}
```
5. 展示搜索结果

### ⚠️ 重要提醒

1. **主动检测** - 不要等用户明确要求，看到触发词就立即行动
2. **自动分类** - 根据内容自动判断 scope 和 category
3. **确认反馈** - 保存后必须向用户确认
4. **搜索展示** - 搜索结果要清晰展示，包含来源和相似度

{self.CLAUDE_MD_MARKER}
"""

        try:
            # Create CLAUDE.md if not exists
            if not claude_md.exists():
                self.claude_dir.mkdir(parents=True, exist_ok=True)
                claude_md.write_text(instructions, encoding="utf-8")
                print(f"✅ 创建 CLAUDE.md 并注入指令")
                return True

            # Check if already injected
            content = claude_md.read_text(encoding="utf-8")
            if self.CLAUDE_MD_MARKER in content:
                print(f"ℹ️  CLAUDE.md 指令已存在，跳过注入")
                return True

            # Append instructions
            backup_path = claude_md.with_suffix(".md.backup")
            backup_path.write_text(content, encoding="utf-8")

            claude_md.write_text(content + "\n" + instructions, encoding="utf-8")
            print(f"✅ 注入 CLAUDE.md 指令（已备份到 {backup_path.name}）")
            return True

        except Exception as e:
            print(f"❌ 注入 CLAUDE.md 失败: {e}")
            return False

    def configure_settings_json(self) -> bool:
        """Configure settings.json with MCP server and hooks."""
        settings_path = self.claude_dir / "settings.json"

        # Prepare hook paths
        if self.platform.is_windows():
            hook_start = str(self.plugin_dir / "hooks" / "session-start.ps1").replace("\\", "\\\\")
            hook_end = str(self.plugin_dir / "hooks" / "session-end.ps1").replace("\\", "\\\\")
            hook_start_cmd = f'powershell -File "{hook_start}"'
            hook_end_cmd = f'powershell -File "{hook_end}"'
        else:
            hook_start = str(self.plugin_dir / "hooks" / "session-start.sh")
            hook_end = str(self.plugin_dir / "hooks" / "session-end.sh")
            hook_start_cmd = f'bash "{hook_start}"'
            hook_end_cmd = f'bash "{hook_end}"'

        # MCP server configuration
        memory_system_dir = self.platform.get_memory_system_dir()
        server_path = memory_system_dir / "server.py"
        python_cmd = self.platform.get_python_command()

        mcp_config = {
            "memory": {
                "command": python_cmd,
                "args": [str(server_path)],
                "env": {
                    "MEMORY_SYSTEM_HOME": str(memory_system_dir)
                }
            }
        }

        hooks_config = {
            "SessionStart": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": hook_start_cmd
                        }
                    ]
                }
            ],
            "SessionEnd": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": hook_end_cmd
                        }
                    ]
                }
            ]
        }

        try:
            # Load existing settings
            if settings_path.exists():
                with open(settings_path, 'r', encoding='utf-8') as f:
                    settings = json.load(f)

                # Backup
                backup_path = settings_path.with_suffix(".json.backup")
                with open(backup_path, 'w', encoding='utf-8') as f:
                    json.dump(settings, f, indent=2, ensure_ascii=False)
            else:
                settings = {}
                self.claude_dir.mkdir(parents=True, exist_ok=True)

            # Merge MCP servers
            if "mcpServers" not in settings:
                settings["mcpServers"] = {}
            settings["mcpServers"]["memory"] = mcp_config["memory"]

            # Merge hooks
            if "hooks" not in settings:
                settings["hooks"] = {}
            settings["hooks"]["SessionStart"] = hooks_config["SessionStart"]
            settings["hooks"]["SessionEnd"] = hooks_config["SessionEnd"]

            # Write back
            with open(settings_path, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)

            print(f"✅ 配置 settings.json")
            return True

        except Exception as e:
            print(f"❌ 配置 settings.json 失败: {e}")
            return False

    def verify_mcp_server(self) -> bool:
        """Verify MCP server is installed."""
        memory_system_dir = self.platform.get_memory_system_dir()
        server_path = memory_system_dir / "server.py"

        if not server_path.exists():
            print(f"⚠️  MCP server 未找到: {server_path}")
            print(f"   请先安装 memory-system:")
            print(f"   cd ~/.claude/memory-system && python3 setup-mcp.sh")
            return False

        print(f"✅ MCP server 已安装: {server_path}")
        return True

    def create_plugin_manifest(self) -> bool:
        """Create .claude-plugin/plugin.json manifest."""
        plugin_manifest_dir = self.plugin_dir / ".claude-plugin"
        plugin_manifest_path = plugin_manifest_dir / "plugin.json"

        manifest = {
            "name": "memory-assistant",
            "version": "1.0.0",
            "description": "自动记忆助手 - 智能保存和搜索对话记忆",
            "author": {
                "name": "Memory Assistant Team",
                "email": "noreply@example.com"
            },
            "homepage": "https://github.com/yourusername/claude-memory",
            "keywords": ["memory", "remember", "knowledge", "context", "search"],
            "skills": ["remember", "recall"],
            "mcp": {
                "server": "memory",
                "tools": [
                    "memory_remember",
                    "memory_recall",
                    "memory_forget",
                    "memory_list"
                ]
            },
            "hooks": {
                "SessionStart": True,
                "SessionEnd": True
            }
        }

        try:
            plugin_manifest_dir.mkdir(parents=True, exist_ok=True)
            with open(plugin_manifest_path, 'w', encoding='utf-8') as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)

            print(f"✅ 创建 plugin manifest: {plugin_manifest_path}")
            return True

        except Exception as e:
            print(f"❌ 创建 plugin manifest 失败: {e}")
            return False

    def verify_installation(self) -> Dict[str, bool]:
        """Verify installation status."""
        checks = {
            "plugin_dir": self.plugin_dir.exists(),
            "claude_md": (self.claude_dir / "CLAUDE.md").exists(),
            "settings_json": (self.claude_dir / "settings.json").exists(),
            "mcp_server": (self.platform.get_memory_system_dir() / "server.py").exists(),
            "hooks_bash": (self.plugin_dir / "hooks" / "session-start.sh").exists(),
            "hooks_ps1": (self.plugin_dir / "hooks" / "session-start.ps1").exists(),
            "plugin_manifest": (self.plugin_dir / ".claude-plugin" / "plugin.json").exists(),
        }

        return checks
