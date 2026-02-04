# Memory Assistant Plugin Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform the memory system from MCP-based to a Claude Code Plugin/Skill that works globally without per-project configuration, automatically detects memory triggers, and provides smart search across Mac/Windows/Linux.

**Architecture:**
- **Plugin-based architecture** with SKILL.md files defining agent behavior
- **Hook injection** via SessionStart hook to inject skill definitions into additionalContext
- **Subagent dispatch** for memory recording operations (separate from main agent)
- **Cross-platform support** using pathlib for paths and platform detection (bash/PowerShell)
- **Dual write mechanism**: Markdown files (human-readable) + SQLite vector index (semantic search)

**Tech Stack:**
- Python 3.10+ (cross-platform)
- pathlib for cross-platform path handling
- SQLite for vector storage
- Claude Code Plugin/Skill system
- Bash (macOS/Linux) + PowerShell (Windows) hooks

---

## Task 1: Create Plugin Directory Structure

**Files:**
- Create: `memory-assistant/.claude-plugin/plugin.json`
- Create: `memory-assistant/skills/remember/SKILL.md`
- Create: `memory-assistant/skills/recall/SKILL.md`
- Create: `memory-assistant/core/__init__.py`
- Create: `memory-assistant/README.md`

**Step 1: Create plugin.json manifest**

```json
{
  "name": "memory-assistant",
  "version": "1.0.0",
  "description": "自动识别并保存用户的重要信息到记忆系统",
  "author": {
    "name": "Claude Memory System",
    "email": "noreply@anthropic.com"
  },
  "homepage": "https://github.com/anthropics/claude-memory",
  "keywords": ["memory", "remember", "knowledge", "context"],
  "skills": ["remember", "recall"],
  "hooks": {
    "session-start": true,
    "session-end": true
  }
}
```

**Step 2: Create README with quick start**

```markdown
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
```

**Step 3: Verify structure**

```bash
ls -la memory-assistant/
# Should show: .claude-plugin/, skills/, core/, README.md
```

---

## Task 2: Implement Cross-Platform Configuration Module

**Files:**
- Create: `memory-assistant/core/platform.py`
- Create: `memory-assistant/core/config.py`

**Step 1: Write platform detection tests**

```python
# tests/test_platform.py
import pytest
from memory_assistant.core.platform import PlatformConfig

def test_detect_windows():
    """Test Windows platform detection."""
    # Mock sys.platform for testing
    import sys
    original_platform = sys.platform
    try:
        sys.platform = "win32"
        assert PlatformConfig.is_windows() == True
    finally:
        sys.platform = original_platform

def test_detect_unix():
    """Test Unix/macOS platform detection."""
    import sys
    original_platform = sys.platform
    try:
        sys.platform = "darwin"
        assert PlatformConfig.is_windows() == False
    finally:
        sys.platform = original_platform

def test_claude_dir_macos():
    """Test Claude directory on macOS."""
    import sys
    from pathlib import Path
    original_platform = sys.platform
    try:
        sys.platform = "darwin"
        result = PlatformConfig.get_claude_dir()
        assert result == Path.home() / ".claude"
    finally:
        sys.platform = original_platform
```

**Step 2: Run tests to verify they fail**

```bash
pytest tests/test_platform.py -v
# Expected: FAIL with "module not found"
```

**Step 3: Implement platform detection**

```python
# memory_assistant/core/platform.py
import sys
import os
from pathlib import Path

class PlatformConfig:
    """Cross-platform configuration utilities."""

    @staticmethod
    def is_windows() -> bool:
        """Check if running on Windows."""
        return sys.platform == "win32"

    @staticmethod
    def is_macos() -> bool:
        """Check if running on macOS."""
        return sys.platform == "darwin"

    @staticmethod
    def is_linux() -> bool:
        """Check if running on Linux."""
        return sys.platform.startswith("linux")

    @staticmethod
    def get_claude_dir() -> Path:
        """Get Claude Code configuration directory."""
        if PlatformConfig.is_windows():
            # Windows: %APPDATA%\claude
            base = Path(os.path.expandvars("%APPDATA%")) / "claude"
        else:
            # macOS/Linux: ~/.claude
            base = Path.home() / ".claude"
        return base

    @staticmethod
    def get_memory_system_dir() -> Path:
        """Get memory system directory."""
        return PlatformConfig.get_claude_dir() / "memory-system"

    @staticmethod
    def get_script_extension() -> str:
        """Get script extension for current platform."""
        return ".ps1" if PlatformConfig.is_windows() else ".sh"

    @staticmethod
    def get_python_command() -> str:
        """Get Python command for current platform."""
        return "python" if PlatformConfig.is_windows() else "python3"
```

**Step 4: Run tests to verify they pass**

```bash
pytest tests/test_platform.py -v
# Expected: PASS
```

**Step 5: Implement configuration module**

```python
# memory_assistant/core/config.py
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
from memory_assistant.core.platform import PlatformConfig

@dataclass
class MemoryConfig:
    """Memory system configuration."""

    memory_system_home: Path
    global_memory_dir: Path
    vector_db_path: Path
    auto_save_enabled: bool = True
    auto_search_enabled: bool = True

    @classmethod
    def load(cls) -> "MemoryConfig":
        """Load configuration from environment or defaults."""
        home = PlatformConfig.get_memory_system_dir()

        return cls(
            memory_system_home=home,
            global_memory_dir=home / "global",
            vector_db_path=home / "vectors.db",
            auto_save_enabled=True,
            auto_search_enabled=True
        )

    def get_project_memory_dir(self, project_id: str) -> Path:
        """Get memory directory for a specific project."""
        # Project memories stored in project's .claude-memory/
        # This is a symbolic link or calculated path
        return Path.cwd() / ".claude-memory"
```

**Step 6: Commit**

```bash
git add memory-assistant/core/
git commit -m "feat: add cross-platform configuration module"
```

---

## Task 3: Implement Auto-Save Functionality

**Files:**
- Create: `memory-assistant/core/auto_save.py`
- Modify: `memory-assistant/core/__init__.py`

**Step 1: Write auto-save detection tests**

```python
# tests/test_auto_save.py
import pytest
from memory_assistant.core.auto_save import AutoSaveDetector

def test_detect_remember_pattern():
    """Test detection of '请记住' pattern."""
    detector = AutoSaveDetector()

    # Should trigger
    assert detector.should_save("请记住：我喜欢用Python开发") == True
    assert detector.should_save("记住这个配置很重要") == True

    # Should not trigger
    assert detector.should_save("帮我写一个函数") == False
    assert detector.should_save("这是什么意思？") == False

def test_detect_emphasis_pattern():
    """Test detection of emphasis patterns."""
    detector = AutoSaveDetector()

    assert detector.should_save("我强调一下：这部分很关键") == True
    assert detector.should_save("注意：这个bug很隐蔽") == True
    assert detector.should_save("重要：API密钥不要泄露") == True

def test_determine_scope():
    """Test scope determination (project vs global)."""
    detector = AutoSaveDetector()

    # Project-related
    scope, _ = detector.determine_scope_and_category("当前项目使用TypeScript开发前端")
    assert scope == "project"

    # Global preference
    scope, _ = detector.determine_scope_and_category("我喜欢用dark mode主题")
    assert scope == "global"
```

**Step 2: Run tests to verify they fail**

```bash
pytest tests/test_auto_save.py -v
# Expected: FAIL with "module not found"
```

**Step 3: Implement auto-save detector**

```python
# memory_assistant/core/auto_save.py
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class MemoryScope(Enum):
    """Memory scope."""
    AUTO = "auto"  # Auto-detect
    PROJECT = "project"
    GLOBAL = "global"

class MemoryCategory(Enum):
    """Memory category."""
    KNOWLEDGE = "knowledge"
    PREFERENCE = "preference"
    LESSON = "lesson"
    PATTERN = "pattern"

@dataclass
class MemoryTrigger:
    """Detected memory trigger."""
    should_save: bool
    scope: MemoryScope
    category: MemoryCategory
    content: str
    confidence: float

class AutoSaveDetector:
    """Automatically detect when user wants to save memory."""

    # Trigger patterns
    SAVE_PATTERNS = [
        "请记住",
        "记住",
        "我强调",
        "重要",
        "注意",
    ]

    # Project-related keywords
    PROJECT_KEYWORDS = [
        "项目", "当前项目", "这个项目",
        "前端", "后端", "技术栈",
        "部署", "架构", "代码",
        "项目使用", "我们用"
    ]

    # Preference-related keywords
    PREFERENCE_KEYWORDS = [
        "我喜欢", "我偏好", "我习惯",
        "风格", "主题", "配置"
    ]

    def should_save(self, message: str) -> bool:
        """Check if message should trigger auto-save."""
        message_lower = message.lower()

        for pattern in self.SAVE_PATTERNS:
            if pattern in message:
                return True

        return False

    def determine_scope_and_category(
        self, content: str
    ) -> Tuple[MemoryScope, MemoryCategory]:
        """Determine memory scope and category from content."""

        # Check for project keywords
        is_project = any(kw in content for kw in self.PROJECT_KEYWORDS)

        # Check for preference keywords
        is_preference = any(kw in content for kw in self.PREFERENCE_KEYWORDS)

        if is_project:
            return MemoryScope.PROJECT, MemoryCategory.PATTERN
        elif is_preference:
            return MemoryScope.GLOBAL, MemoryCategory.PREFERENCE
        else:
            # Default to global knowledge
            return MemoryScope.GLOBAL, MemoryCategory.KNOWLEDGE

    def detect(self, message: str) -> Optional[MemoryTrigger]:
        """Detect if message triggers memory save."""
        if not self.should_save(message):
            return None

        # Extract content after trigger phrase
        content = message
        for pattern in self.SAVE_PATTERNS:
            if pattern in message:
                idx = message.index(pattern) + len(pattern)
                content = message[idx:].strip("：:\n ")
                break

        scope, category = self.determine_scope_and_category(content)

        return MemoryTrigger(
            should_save=True,
            scope=scope,
            category=category,
            content=content,
            confidence=0.9
        )
```

**Step 4: Run tests to verify they pass**

```bash
pytest tests/test_auto_save.py -v
# Expected: PASS
```

**Step 5: Implement memory saver (dispatches to subagent)**

```python
# memory_assistant/core/auto_save.py (add to file)

import subprocess
import sys
from pathlib import Path
from memory_assistant.core.platform import PlatformConfig

class MemorySaver:
    """Save memory using subagent process."""

    def __init__(self):
        self.python_cmd = PlatformConfig.get_python_command()
        self.memory_dir = PlatformConfig.get_memory_system_dir()

    def save_to_project(self, content: str, category: str) -> bool:
        """Save to project memory directory."""
        from memory_assistant.core.project_memory import ProjectMemory

        project_mem = ProjectMemory()
        project_mem.save(content, category)
        return True

    def save_to_global(self, content: str, category: str) -> bool:
        """Save to global memory."""
        # Import existing storage
        sys.path.insert(0, str(self.memory_dir))
        from core.storage import MemoryStorage
        import uuid

        storage = MemoryStorage()
        memory = Memory(
            id=str(uuid.uuid4())[:8],
            content=content,
            category=category,
            file_path=self._get_file_name(category),
            tags=[]
        )

        storage.write_memory(memory)
        return True

    def _get_file_name(self, category: str) -> str:
        """Get file name for category."""
        mapping = {
            "knowledge": "MEMORY.md",
            "preference": "PREFERENCES.md",
            "lesson": "LESSONS.md"
        }
        return mapping.get(category, "MEMORY.md")
```

**Step 6: Create project memory module**

```python
# memory_assistant/core/project_memory.py
from pathlib import Path
from datetime import datetime
from typing import Optional
from memory_assistant.core.project import ProjectIdentifier

class ProjectMemory:
    """Handle project-specific memory operations."""

    def __init__(self):
        self.identifier = ProjectIdentifier()

    def save(self, content: str, category: str) -> None:
        """Save memory to project directory."""
        cwd = Path.cwd()
        memory_dir = self.identifier.get_project_memory_dir(cwd)

        # Ensure directory exists
        memory_dir.mkdir(parents=True, exist_ok=True)

        # Map category to file
        category_map = {
            "knowledge": "CONTEXT.md",
            "pattern": "PATTERNS.md",
            "lesson": "LESSONS.md",
            "preference": "PATTERNS.md"
        }

        target_file = category_map.get(category, "CONTEXT.md")
        file_path = memory_dir / target_file

        # Append content with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_entry = f"\n\n## {timestamp}\n\n{content}"

        if file_path.exists():
            existing = file_path.read_text(encoding="utf-8")
            file_path.write_text(existing + new_entry, encoding="utf-8")
        else:
            # Create with header
            header = f"# {target_file.replace('.md', '')}\n\n{new_entry}"
            file_path.write_text(header, encoding="utf-8")

    def get_context(self) -> Optional[str]:
        """Get project context if available."""
        cwd = Path.cwd()
        memory_dir = self.identifier.get_project_memory_dir(cwd)
        context_file = memory_dir / "CONTEXT.md"

        if context_file.exists():
            return context_file.read_text(encoding="utf-8")
        return None
```

**Step 7: Run tests**

```bash
pytest tests/test_auto_save.py -v
# Expected: PASS
```

**Step 8: Commit**

```bash
git add memory-assistant/core/auto_save.py memory-assistant/core/project_memory.py
git commit -m "feat: add auto-save detection and memory saving"
```

---

## Task 4: Create Remember Skill

**Files:**
- Create: `memory-assistant/skills/remember/SKILL.md`
- Create: `memory-assistant/skills/remember/handler.py`

**Step 1: Create SKILL.md definition**

```markdown
# Remember Skill

Automatically saves important information to memory.

## Trigger Patterns

This skill activates when user says:
- "请记住：[内容]"
- "记住：[内容]"
- "我强调：[内容]"
- "重要：[内容]"
- "注意：[内容]"

## Behavior

When triggered:
1. Extract content after trigger phrase
2. Determine if project-related or global
3. Save to appropriate location
4. Confirm with user

## Scope Detection

**Project Memory** (saves to `.claude-memory/`):
- Contains: "项目", "当前项目", "前端", "后端", "架构", "技术栈"
- Category: "pattern" → PATTERNS.md
- Category: "knowledge" → CONTEXT.md

**Global Memory** (saves to `~/.claude/memory-system/`):
- Contains: "我喜欢", "我偏好", "我习惯"
- Category: "preference" → PREFERENCES.md
- Default: "knowledge" → MEMORY.md

## Example

User: "请记住：当前项目使用TypeScript开发前端"

Action:
1. Detect "项目" keyword → project memory
2. Detect "TypeScript", "前端" → pattern category
3. Save to `.claude-memory/PATTERNS.md`
4. Respond: "✅ 已保存到项目记忆 (PATTERNS.md)"

## Implementation

Use `memory_assistant.skills.remember.handler.RememberHandler`
```

**Step 2: Implement handler**

```python
# memory_assistant/skills/remember/handler.py
from typing import Optional
from memory_assistant.core.auto_save import AutoSaveDetector, MemorySaver
from memory_assistant.core.platform import PlatformConfig

class RememberHandler:
    """Handle remember skill triggers."""

    def __init__(self):
        self.detector = AutoSaveDetector()
        self.saver = MemorySaver()

    def handle(self, message: str) -> Optional[str]:
        """Handle remember trigger.

        Returns:
            Response message for user, or None if not a trigger.
        """
        trigger = self.detector.detect(message)
        if not trigger or not trigger.should_save:
            return None

        content = trigger.content
        category = trigger.category.value

        # Save based on scope
        if trigger.scope.value == "project":
            success = self.saver.save_to_project(content, category)
            if success:
                project_id = self._get_project_id()
                return f"✅ 已保存到项目记忆 ({project_id})"
        else:
            success = self.saver.save_to_global(content, category)
            if success:
                return f"✅ 已保存到全局{self._category_name(category)}"

        return "❌ 保存失败"

    def _get_project_id(self) -> str:
        """Get current project ID."""
        from memory_assistant.core.project import ProjectIdentifier
        identifier = ProjectIdentifier()
        return identifier.identify(Path.cwd())

    def _category_name(self, category: str) -> str:
        """Get human-readable category name."""
        names = {
            "knowledge": "知识库",
            "preference": "偏好",
            "lesson": "经验",
            "pattern": "模式"
        }
        return names.get(category, "记忆")

def check_and_remember(message: str) -> Optional[str]:
    """Convenience function to check and remember."""
    handler = RememberHandler()
    return handler.handle(message)
```

**Step 3: Add export to __init__.py**

```python
# memory_assistant/skills/remember/__init__.py
from memory_assistant.skills.remember.handler import RememberHandler, check_and_remember

__all__ = ["RememberHandler", "check_and_remember"]
```

**Step 4: Write test**

```python
# tests/test_remember_skill.py
from memory_assistant.skills.remember import check_and_remember

def test_remember_project_memory():
    """Test saving project memory."""
    result = check_and_remember("请记住：当前项目使用TypeScript开发前端")
    assert result is not None
    assert "已保存到项目记忆" in result

def test_remember_global_preference():
    """Test saving global preference."""
    result = check_and_remember("记住：我喜欢用dark mode主题")
    assert result is not None
    assert "已保存到全局" in result or "偏好" in result

def test_no_trigger():
    """Test non-trigger message."""
    result = check_and_remember("帮我写一个函数")
    assert result is None
```

**Step 5: Run test**

```bash
pytest tests/test_remember_skill.py -v
# Expected: PASS
```

**Step 6: Commit**

```bash
git add memory-assistant/skills/remember/
git commit -m "feat: add remember skill with auto-detection"
```

---

## Task 5: Create Recall Skill with Smart Search

**Files:**
- Create: `memory-assistant/skills/recall/SKILL.md`
- Create: `memory-assistant/skills/recall/handler.py`

**Step 1: Create SKILL.md with smart search logic**

```markdown
# Recall Skill

Searches memories with automatic mode detection.

## Trigger Patterns

This skill activates when user says:
- "请搜索：[关键词]"
- "搜索：[关键词]"
- "找一下：[关键词]"
- "我记得有说过：[关键词]"

## Smart Search Mode

Automatically determines search mode based on query:

**Vector Search** (semantic):
- Fuzzy descriptions: "那个bug", "之前说的", "类似的"
- Questions about meaning: "怎么配置", "为什么"
- Examples: "之前提到的部署问题", "那个关于API的讨论"

**Keyword Search** (exact):
- Specific terms: "TypeScript", "API", "前端"
- Tech stack names
- File names, command names

**Hybrid Search** (default):
- Combines both for comprehensive results

## Scope

Searches both:
1. Project memories (`.claude-memory/`)
2. Global memories (`~/.claude/memory-system/`)

## Example

User: "请搜索：之前说的前端框架"

Action:
1. Detect "之前说的" → fuzzy query → vector search
2. Search both project and global memories
3. Return top 5 results with similarity scores

Response format:
```
🧠 找到 3 条相关记忆：

1. **前端技术栈** (相似度: 0.89)
   当前项目使用TypeScript开发前端
   来源: 项目记忆

2. **框架选择** (相似度: 0.75)
   ...
```

## Implementation

Use `memory_assistant.skills.recall.handler.RecallHandler`
```

**Step 2: Implement smart search decision logic**

```python
# memory_assistant/skills/recall/handler.py
from typing import List, Dict, Optional
import re
from memory_assistant.core.platform import PlatformConfig

class SearchModeDetector:
    """Detect appropriate search mode from query."""

    # Patterns indicating semantic/vector search
    FUZZY_PATTERNS = [
        r"那个.+",
        r"之前.+",
        r"类似的",
        r"相关的",
        r"怎么.+",  # how to
        r"为什么.+",  # why
        r"有说过",
    ]

    # Patterns indicating exact keyword search
    EXACT_PATTERNS = [
        r"^[A-Z][a-z]+$",  # TypeScript, Python
        r"^[a-z-]+$",  # api-key, config
        r"\.py$", r"\.ts$",  # file extensions
    ]

    def detect_mode(self, query: str) -> str:
        """Detect search mode from query.

        Returns:
            "vector", "keyword", or "hybrid"
        """
        # Check for fuzzy patterns
        for pattern in self.FUZZY_PATTERNS:
            if re.search(pattern, query):
                return "vector"

        # Check for exact patterns
        for pattern in self.EXACT_PATTERNS:
            if re.search(pattern, query):
                return "keyword"

        # Default to hybrid
        return "hybrid"

class RecallHandler:
    """Handle recall/search triggers."""

    def __init__(self):
        self.mode_detector = SearchModeDetector()
        self.memory_dir = PlatformConfig.get_memory_system_dir()

    def handle(self, message: str) -> Optional[str]:
        """Handle search trigger.

        Returns:
            Search results or None if not a trigger.
        """
        # Extract query
        query = self._extract_query(message)
        if not query:
            return None

        # Detect search mode
        mode = self.mode_detector.detect_mode(query)

        # Perform search
        results = self._search(query, mode)

        return self._format_results(results, mode)

    def _extract_query(self, message: str) -> Optional[str]:
        """Extract search query from message."""
        # Trigger phrases
        triggers = ["请搜索：", "搜索：", "找一下：", "我记得有说过：", "找找"]

        for trigger in triggers:
            if trigger in message:
                return message.replace(trigger, "").strip()

        return None

    def _search(self, query: str, mode: str) -> List[Dict]:
        """Perform search using existing search module."""
        import sys
        sys.path.insert(0, str(self.memory_dir))

        from core.search import MemorySearch
        import asyncio

        searcher = MemorySearch()

        if mode == "vector":
            results = asyncio.run(searcher.vector_search(query, limit=5))
        elif mode == "keyword":
            results = searcher.keyword_search(query, limit=5)
        else:  # hybrid
            results = asyncio.run(searcher.hybrid_search(query, limit=5))

        return results

    def _format_results(self, results: List[Dict], mode: str) -> str:
        """Format search results for display."""
        if not results:
            return "📭 未找到相关记忆"

        mode_emoji = {"keyword": "🔍", "vector": "🧠", "hybrid": "🔀"}
        output = f"{mode_emoji.get(mode, '')} 找到 {len(results)} 条相关记忆：\n\n"

        for i, result in enumerate(results, 1):
            title = result.get('title', 'N/A')
            content = result.get('content', '')
            similarity = result.get('similarity', '')

            output += f"{i}. **{title}**"
            if similarity:
                output += f" (相似度: {similarity})"
            output += f"\n   {content[:150]}"
            if len(content) > 150:
                output += "..."
            if result.get('source'):
                output += f"\n   来源: {result['source']}"
            output += "\n\n"

        return output

def check_and_recall(message: str) -> Optional[str]:
    """Convenience function to check and recall."""
    handler = RecallHandler()
    return handler.handle(message)
```

**Step 3: Write tests**

```python
# tests/test_recall_skill.py
from memory_assistant.skills.recall import check_and_recall, SearchModeDetector

def test_detect_vector_mode():
    """Test fuzzy query triggers vector mode."""
    detector = SearchModeDetector()
    assert detector.detect_mode("之前说的那个问题") == "vector"
    assert detector.detect_mode("怎么配置API") == "vector"

def test_detect_keyword_mode():
    """Test exact term triggers keyword mode."""
    detector = SearchModeDetector()
    assert detector.detect_mode("TypeScript") == "keyword"
    assert detector.detect_mode("api-key") == "keyword"

def test_detect_hybrid_mode():
    """Test ambiguous query uses hybrid."""
    detector = SearchModeDetector()
    assert detector.detect_mode("前端开发") == "hybrid"

def test_extract_query():
    """Test query extraction from message."""
    from memory_assistant.skills.recall.handler import RecallHandler
    handler = RecallHandler()

    assert handler._extract_query("请搜索：TypeScript") == "TypeScript"
    assert handler._extract_query("找一下：之前说的bug") == "之前说的bug"
    assert handler._extract_query("普通消息") is None
```

**Step 4: Run tests**

```bash
pytest tests/test_recall_skill.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add memory-assistant/skills/recall/
git commit -m "feat: add recall skill with smart search mode detection"
```

---

## Task 6: Create Cross-Platform Hooks

**Files:**
- Create: `memory-assistant/hooks/session-start.sh`
- Create: `memory-assistant/hooks/session-start.ps1`
- Create: `memory-assistant/hooks/session-end.sh`
- Create: `memory-assistant/hooks/session-end.ps1`

**Step 1: Create SessionStart hook (bash)**

```bash
#!/bin/bash
# SessionStart Hook - Inject memory context at session start

MEMORY_DIR="$HOME/.claude/memory-system"
MEMORY_ASSISTANT="$HOME/.claude/plugins/memory-assistant"

# 1. Load project memory if exists
PROJECT_MEMORY_FILE=".claude-memory/CONTEXT.md"
if [ -f "$PROJECT_MEMORY_FILE" ]; then
    echo "📚 项目上下文已加载"
fi

# 2. Add skill definitions to additionalContext
if [ -d "$MEMORY_ASSISTANT/skills" ]; then
    for skill_dir in "$MEMORY_ASSISTANT/skills"/*; do
        if [ -f "$skill_dir/SKILL.md" ]; then
            skill_name=$(basename "$skill_dir")
            # This will be injected by Claude Code
            # See plugin.json for skill definitions
        fi
    done
fi

# 3. Set environment variables
export MEMORY_SYSTEM_HOME="$MEMORY_DIR"
export MEMORY_ASSISTANT_ENABLED="true"

echo "🧠 Memory Assistant Plugin 已启用"
```

**Step 2: Create SessionStart hook (PowerShell)**

```powershell
# SessionStart Hook - Windows version

$MEMORY_DIR = "$env:APPDATA\claude\memory-system"
$MEMORY_ASSISTANT = "$env:APPDATA\claude\plugins\memory-assistant"

# 1. Load project memory if exists
$PROJECT_MEMORY_FILE = ".claude-memory\CONTEXT.md"
if (Test-Path $PROJECT_MEMORY_FILE) {
    Write-Host "📚 项目上下文已加载"
}

# 2. Set environment variables
$env:MEMORY_SYSTEM_HOME = $MEMORY_DIR
$env:MEMORY_ASSISTANT_ENABLED = "true"

Write-Host "🧠 Memory Assistant Plugin 已启用"
```

**Step 3: Create SessionEnd hook (bash)**

```bash
#!/bin/bash
# SessionEnd Hook - Auto-extract and save important information

MEMORY_DIR="$HOME/.claude/memory-system"
PYTHON_CMD="${PYTHON_CMD:-python3}"

# Run auto-extraction if enabled
if [ "$MEMORY_AUTO_EXTRACT" = "true" ]; then
    # This will be called by the auto-save functionality
    # during the session, not at end
    :
fi

echo "👋 Session ended. Memories have been saved."
```

**Step 4: Create SessionEnd hook (PowerShell)**

```powershell
# SessionEnd Hook - Windows version

Write-Host "👋 Session ended. Memories have been saved."
```

**Step 5: Create hook installer**

```python
# memory_assistant/hooks/install.py
import sys
import shutil
from pathlib import Path

def install_hooks():
    """Install hooks to Claude Code configuration."""
    from memory_assistant.core.platform import PlatformConfig

    platform = PlatformConfig()
    claude_dir = platform.get_claude_dir()
    hooks_dir = claude_dir / "hooks"

    # Ensure hooks directory exists
    hooks_dir.mkdir(parents=True, exist_ok=True)

    # Get script extension
    ext = platform.get_script_extension()

    # Copy session-start hook
    src_start = Path(__file__).parent / f"session-start{ext}"
    dst_start = hooks_dir / f"session-start-memory-assistant{ext}"

    shutil.copy(src_start, dst_start)
    print(f"✅ Installed session-start hook to {dst_start}")

    # Copy session-end hook
    src_end = Path(__file__).parent / f"session-end{ext}"
    dst_end = hooks_dir / f"session-end-memory-assistant{ext}"

    shutil.copy(src_end, dst_end)
    print(f"✅ Installed session-end hook to {dst_end}")

    # Note: User needs to configure these in settings.json
    print("\n⚠️  请在 ~/.claude/settings.json 中添加以下配置：")
    print("""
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
""")

if __name__ == "__main__":
    install_hooks()
```

**Step 6: Make shell scripts executable**

```bash
chmod +x memory-assistant/hooks/*.sh
```

**Step 7: Commit**

```bash
git add memory-assistant/hooks/
git commit -m "feat: add cross-platform hooks (bash + PowerShell)"
```

---

## Task 7: Update Existing Components

**Files:**
- Modify: `memory-assistant/core/project.py` (use existing from memory-system)
- Create: `memory-assistant/core/project.py`

**Step 1: Copy ProjectIdentifier from existing code**

```python
# memory_assistant/core/project.py
from pathlib import Path
import hashlib
import subprocess

class ProjectIdentifier:
    """Identify and manage project memory directories."""

    def identify(self, cwd: Path) -> str:
        """Generate unique project ID."""
        # Try git remote URL
        git_dir = cwd / ".git"
        if git_dir.exists():
            try:
                remote_url = subprocess.check_output(
                    ["git", "config", "--get", "remote.origin.url"],
                    cwd=cwd,
                    stderr=subprocess.DEVNULL
                ).decode("utf-8").strip()

                if remote_url:
                    # Hash URL to get consistent ID
                    return hashlib.md5(remote_url.encode()).hexdigest()[:8]
            except:
                pass

        # Fallback to directory name
        return cwd.name.lower().replace(" ", "-")

    def get_project_memory_dir(self, cwd: Path) -> Path:
        """Get memory directory for project."""
        return cwd / ".claude-memory"

    def is_project_dir(self, cwd: Path) -> bool:
        """Check if directory is a project root."""
        # Has .git or common project files
        indicators = [".git", "package.json", "pyproject.toml", "Cargo.toml", "go.mod"]
        return any((cwd / indicator).exists() for indicator in indicators)
```

**Step 2: Write test**

```python
# tests/test_project.py
from memory_assistant.core.project import ProjectIdentifier
from pathlib import Path
import tempfile

def test_identify_git_project():
    """Test project ID from git remote."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create git repo
        subprocess.run(["git", "init"], cwd=tmppath, capture_output=True)
        subprocess.run(
            ["git", "config", "remote.origin.url", "https://github.com/user/repo"],
            cwd=tmppath,
            capture_output=True
        )

        identifier = ProjectIdentifier()
        project_id = identifier.identify(tmppath)

        assert project_id is not None
        assert len(project_id) == 8

def test_identify_non_git_project():
    """Test project ID from directory name."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir) / "my-project"

        identifier = ProjectIdentifier()
        project_id = identifier.identify(tmppath)

        assert project_id == "my-project"
```

**Step 3: Run test**

```bash
pytest tests/test_project.py -v
# Expected: PASS
```

**Step 4: Commit**

```bash
git add memory_assistant/core/project.py
git commit -m "feat: add project identification module"
```

---

## Task 8: Create Install Scripts

**Files:**
- Create: `memory-assistant/install.py`
- Create: `memory-assistant/install.sh`

**Step 1: Create Python installer**

```python
#!/usr/bin/env python3
"""
Memory Assistant Plugin Installer

Installs the plugin to Claude Code configuration.
"""
import sys
import shutil
import subprocess
from pathlib import Path

def main():
    """Main installation routine."""
    from memory_assistant.core.platform import PlatformConfig

    platform = PlatformConfig()
    claude_dir = platform.get_claude_dir()
    plugin_dir = claude_dir / "plugins" / "memory-assistant"

    # Get current plugin directory (where install.py is located)
    current_dir = Path(__file__).parent.parent

    print(f"📦 安装 Memory Assistant Plugin...")
    print(f"   目标目录: {plugin_dir}")

    # Remove existing installation
    if plugin_dir.exists():
        print(f"🗑️  删除旧版本...")
        shutil.rmtree(plugin_dir)

    # Copy plugin directory
    print(f"📋 复制文件...")
    shutil.copytree(current_dir, plugin_dir)

    # Install hooks
    print(f"🔗 安装 hooks...")
    hooks_installer = plugin_dir / "hooks" / "install.py"
    if hooks_installer.exists():
        subprocess.run([sys.executable, str(hooks_installer)], check=True)

    # Install dependencies
    print(f"📚 安装依赖...")
    requirements = plugin_dir / "requirements.txt"
    if requirements.exists():
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
            check=True
        )

    print(f"\n✅ 安装完成！")
    print(f"\n📝 下一步：")
    print(f"   1. 在 ~/.claude/settings.json 中配置 hooks (见上方提示)")
    print(f"   2. 重启 Claude Code")
    print(f"   3. 尝试: '请记住：我喜欢用 Python 开发'")

if __name__ == "__main__":
    main()
```

**Step 2: Create shell installer wrapper**

```bash
#!/bin/bash
# Quick installer for Unix-like systems

cd "$(dirname "$0")"
python3 install.py
```

**Step 3: Create requirements.txt**

```text
# Memory Assistant Plugin Requirements
# No external dependencies required - uses Python stdlib only
```

**Step 4: Commit**

```bash
git add memory-assistant/install.py memory-assistant/install.sh memory-assistant/requirements.txt
git commit -m "feat: add installation scripts"
```

---

## Task 9: Test Cross-Platform Functionality

**Files:**
- Create: `tests/test_cross_platform.py`

**Step 1: Write cross-platform tests**

```python
# tests/test_cross_platform.py
import pytest
import sys
from pathlib import Path
from memory_assistant.core.platform import PlatformConfig
from memory_assistant.core.auto_save import AutoSaveDetector
from memory_assistant.skills.remember import check_and_remember
from memory_assistant.skills.recall import check_and_recall

class TestCrossPlatform:
    """Test cross-platform compatibility."""

    def test_platform_detection(self):
        """Test platform is correctly detected."""
        platform = PlatformConfig()

        # Should not raise
        is_win = platform.is_windows()
        is_mac = platform.is_macos()
        is_linux = platform.is_linux()

        # Exactly one should be True
        assert sum([is_win, is_mac, is_linux]) == 1

    def test_claude_dir_path(self):
        """Test Claude directory is valid."""
        platform = PlatformConfig()
        claude_dir = platform.get_claude_dir()

        assert claude_dir is not None
        assert isinstance(claude_dir, Path)

    def test_remember_works(self):
        """Test remember skill works on all platforms."""
        result = check_and_remember("请记住：测试记忆功能")
        assert result is not None
        assert "已保存" in result or "保存" in result

    def test_recall_works(self):
        """Test recall skill works on all platforms."""
        result = check_and_recall("请搜索：测试")
        # Should not crash
        assert result is not None

    def test_path_handling(self):
        """Test paths work with pathlib."""
        from memory_assistant.core.project import ProjectIdentifier

        identifier = ProjectIdentifier()
        cwd = Path.cwd()

        # Should handle pathlib.Path
        memory_dir = identifier.get_project_memory_dir(cwd)
        assert isinstance(memory_dir, Path)

    def test_script_extension(self):
        """Test correct script extension for platform."""
        platform = PlatformConfig()
        ext = platform.get_script_extension()

        if sys.platform == "win32":
            assert ext == ".ps1"
        else:
            assert ext == ".sh"

    def test_python_command(self):
        """Test correct Python command for platform."""
        platform = PlatformConfig()
        cmd = platform.get_python_command()

        assert cmd in ["python", "python3"]
        if sys.platform == "win32":
            assert cmd == "python"
```

**Step 2: Run tests**

```bash
pytest tests/test_cross_platform.py -v
# Expected: PASS
```

**Step 3: Test on macOS**

```bash
# On macOS
python3 -m pytest tests/ -v
```

**Step 4: Document Windows testing**

```markdown
# Windows Testing Checklist

- [ ] Run tests with `python -m pytest tests/ -v`
- [ ] Test remember skill: "请记住：我喜欢用Windows"
- [ ] Test recall skill: "请搜索：Windows"
- [ ] Verify hooks work in PowerShell
- [ ] Check paths use backslashes correctly
```

**Step 5: Commit**

```bash
git add tests/test_cross_platform.py
git commit -m "test: add cross-platform compatibility tests"
```

---

## Task 10: Update SessionEnd Hook Integration

**Files:**
- Modify: `memory-assistant/hooks/session-end.sh`
- Modify: `memory-assistant/hooks/session-end.ps1`

**Step 1: Update SessionEnd to trigger memory indexing**

```bash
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
```

**Step 2: Update PowerShell version**

```powershell
# SessionEnd Hook - Windows version

$MEMORY_DIR = "$env:APPDATA\claude\memory-system"

if (Test-Path $MEMORY_DIR) {
    # Rebuild index
    $GLOBAL_MEM = "$MEMORY_DIR\global\MEMORY.md"
    $PROJECT_MEM = ".claude-memory\CONTEXT.md"

    if (Test-Path $GLOBAL_MEM) {
        # Index in background
        Start-Job -ScriptBlock {
            python -c "import sys; sys.path.insert(0, '$MEMORY_DIR'); from core.search import MemorySearch; searcher = MemorySearch(); searcher.index_memories()"
        } | Out-Null
    }
}

Write-Host "👋 Session ended."
```

**Step 3: Commit**

```bash
git add memory-assistant/hooks/session-end.sh memory-assistant/hooks/session-end.ps1
git commit -m "feat: add memory indexing to session-end hook"
```

---

## Task 11: Create User Documentation

**Files:**
- Create: `memory-assistant/README.md` (update if exists)
- Create: `memory-assistant/docs/USER_GUIDE.md`
- Create: `memory-assistant/docs/ARCHITECTURE.md`

**Step 1: Update README**

```markdown
# Memory Assistant Plugin

> Auto-capture important information during Claude Code sessions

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
│   └── project.py                # Project identification
└── hooks/
    ├── session-start.sh          # macOS/Linux startup
    ├── session-start.ps1         # Windows startup
    ├── session-end.sh            # macOS/Linux shutdown
    └── session-end.ps1           # Windows shutdown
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
```

**Step 2: Create User Guide**

```markdown
# Memory Assistant User Guide

## Memory Triggers

The plugin automatically detects when you want to save something:

| Trigger | Example | Saves To |
|---------|---------|----------|
| "请记住" | 请记住：我喜欢用Python | 全局偏好 |
| "记住" | 记住这个配置 | 自动检测 |
| "我强调" | 我强调：这个API很关键 | 自动检测 |
| "重要" | 重要：这个bug要注意 | 自动检测 |
| "注意" | 注意：部署前先测试 | 自动检测 |

## Scope Decision Logic

**Project Memory** (`.claude-memory/`):
- Contains: "项目", "当前项目", "前端", "后端", "架构"
- Examples:
  - "当前项目使用TypeScript"
  - "项目的技术栈是Python"
  - "前端采用React框架"

**Global Memory** (`~/.claude/memory-system/`):
- Contains: "我喜欢", "我偏好", "我习惯"
- Examples:
  - "我喜欢用dark mode"
  - "我习惯用Vim编辑器"

## Search Modes

**Vector Search** (semantic):
- Fuzzy: "之前说的", "那个问题"
- Questions: "怎么", "为什么"
- Example: "之前提到的部署问题"

**Keyword Search** (exact):
- Specific terms: "TypeScript", "API"
- Tech names: "React", "Python"
- Example: "TypeScript配置"

## File Structure

```
~/.claude/
├── memory-system/
│   ├── global/
│   │   ├── MEMORY.md        # Global knowledge
│   │   ├── PREFERENCES.md   # User preferences
│   │   └── LESSONS.md       # Lessons learned
│   └── vectors.db           # Search index
└── plugins/
    └── memory-assistant/    # Plugin files

/path/to/project/
└── .claude-memory/
    ├── CONTEXT.md           # Project context
    ├── PATTERNS.md          # Code patterns
    └── LESSONS.md           # Project lessons
```

## Tips

1. **Be specific**: "当前项目使用TypeScript" is better than "使用TypeScript"
2. **Use triggers**: "请记住" ensures it's saved
3. **Check confirmations**: Plugin always confirms what it saved
4. **Search naturally**: Just describe what you're looking for

## Examples

### Saving Code Patterns

```
请记住：当前项目使用TypeScript，组件放在src/components/目录
```

→ Saves to `.claude-memory/PATTERNS.md`

### Saving Preferences

```
记住：我喜欢用4空格缩进，单引号优先
```

→ Saves to `~/.claude/memory-system/global/PREFERENCES.md`

### Searching

```
请搜索：之前说的组件目录在哪
```

→ Vector search finds: "组件放在src/components/"

```
请搜索：TypeScript
```

→ Keyword search finds all TypeScript-related memories
```

**Step 3: Create Architecture Doc**

```markdown
# Memory Assistant Architecture

## Design Principles

1. **Zero Configuration**: Works out of the box, no setup needed
2. **Cross-Platform**: macOS, Linux, Windows support
3. **Smart Defaults**: Auto-detects project vs global, vector vs keyword
4. **Human Readable**: Markdown files first, database for search
5. **Fail Gracefully**: Never blocks normal Claude operation

## Components

### 1. Plugin Manifest (.claude-plugin/plugin.json)

Defines plugin metadata and hooks.

### 2. Skills (skills/*/SKILL.md)

Define agent behavior patterns loaded via SessionStart hook.

### 3. Core Modules

**platform.py**: Cross-platform utilities
- `PlatformConfig.is_windows()` - Platform detection
- `PlatformConfig.get_claude_dir()` - Claude config directory
- `PlatformConfig.get_script_extension()` - .sh or .ps1

**auto_save.py**: Auto-detection logic
- `AutoSaveDetector.should_save()` - Detect triggers
- `AutoSaveDetector.determine_scope_and_category()` - Project vs global
- `MemorySaver.save_to_project()` - Save to project memory
- `MemorySaver.save_to_global()` - Save to global memory

**project.py**: Project identification
- `ProjectIdentifier.identify()` - Generate project ID
- `ProjectIdentifier.get_project_memory_dir()` - Get memory directory
- `ProjectIdentifier.is_project_dir()` - Check if project root

### 4. Hooks

**SessionStart**: Injects skill definitions, loads project context
**SessionEnd**: Rebuilds search index

## Data Flow

### Saving Memory

```
User: "请记住：当前项目使用TypeScript"
  ↓
Hook (SessionStart) loaded skill definitions
  ↓
RememberHandler detects trigger
  ↓
AutoSaveDetector determines:
  - Scope: project (contains "项目")
  - Category: pattern (contains "TypeScript")
  ↓
MemorySaver.save_to_project()
  ↓
Write to .claude-memory/PATTERNS.md
  ↓
Response: "✅ 已保存到项目记忆"
```

### Searching Memory

```
User: "请搜索：之前说的前端框架"
  ↓
RecallHandler extracts query: "之前说的前端框架"
  ↓
SearchModeDetector analyzes:
  - "之前说的" → fuzzy → vector mode
  ↓
MemorySearch.vector_search()
  ↓
Query SQLite vector database
  ↓
Return top 5 results with similarity scores
```

## Cross-Platform Handling

| Aspect | macOS/Linux | Windows |
|--------|-------------|---------|
| Paths | pathlib.Path (~/.claude) | pathlib.Path (%APPDATA%\claude) |
| Scripts | .sh (bash) | .ps1 (PowerShell) |
| Python | python3 | python |
| Process | subprocess | subprocess (same) |

## Integration Points

1. **SessionStart Hook**: Loads skill definitions into additionalContext
2. **Existing Memory System**: Reuses storage.py, search.py, vector_store.py
3. **Plugin System**: Uses Claude Code plugin architecture

## Future Enhancements

- [ ] Web UI for browsing memories
- [ ] Export/import memories
- [ ] Memory analytics (most searched, etc.)
- [ ] Auto-cleanup of old memories
- [ ] Encryption for sensitive memories
```

**Step 4: Commit**

```bash
git add memory-assistant/README.md memory-assistant/docs/
git commit -m "docs: add comprehensive user documentation"
```

---

## Task 12: Final Testing and Release

**Files:**
- Create: `memory-assistant/CHANGELOG.md`
- Create: `memory-assistant/RELEASE.md`

**Step 1: Run full test suite**

```bash
pytest tests/ -v --cov=memory_assistant --cov-report=html
```

Expected: All tests pass, >90% coverage

**Step 2: Test on macOS**

```bash
# Fresh install test
cd /tmp
rm -rf test-memory-assistant
git clone <repo> test-memory-assistant
cd test-memory-assistant/memory-assistant
python3 install.py

# Test remember
echo "请记住：macOS测试记忆" | python3 -c "
import sys
sys.path.insert(0, '.')
from skills.remember import check_and_remember
print(check_and_remember('请记住：macOS测试记忆'))
"

# Test recall
python3 -c "
import sys
sys.path.insert(0, '.')
from skills.recall import check_and_recall
print(check_and_recall('请搜索：macOS'))
"
```

**Step 3: Create CHANGELOG**

```markdown
# Changelog

## [1.0.0] - 2026-02-03

### Added
- Auto-detect memory triggers ("请记住", "我强调", "重要")
- Smart project vs global memory detection
- Intelligent search mode selection (vector/keyword/hybrid)
- Cross-platform support (macOS, Linux, Windows)
- Zero-configuration installation
- SessionStart/SessionEnd hooks
- Project memory directories (.claude-memory/)

### Changed
- Migrated from MCP-based to Skill-based architecture
- No per-project .mcp.json configuration needed
- Global installation via hooks

### Fixed
- Memories not saving without explicit configuration
- Search mode requiring manual specification
```

**Step 4: Create release notes**

```markdown
# Memory Assistant v1.0.0 Release

## What's New

This is a complete redesign of the memory system, transforming it from an MCP-based approach to a plugin/skill architecture.

### Key Features

1. **Zero Configuration**: Just install and it works
2. **Auto-Detection**: Recognizes when you want to save something
3. **Smart Search**: Automatically picks the best search mode
4. **Cross-Platform**: Works on Mac, Windows, Linux

### Installation

```bash
cd ~/.claude/plugins/
git clone https://github.com/anthropics/claude-memory memory-assistant
cd memory-assistant
python3 install.py
```

### Migration from MCP

If you were using the MCP-based version:

1. Uninstall old MCP config (remove .mcp.json files)
2. Install new plugin (see above)
3. Your existing memories are preserved in ~/.claude/memory-system/

## Breaking Changes

- No longer uses MCP protocol
- Hooks must be configured in ~/.claude/settings.json

## Known Issues

- Windows PowerShell execution policy may need adjustment
- Very large memory files (>10k entries) may slow search

## Next Release

- Web UI for browsing memories
- Memory export/import
- Enhanced privacy options
```

**Step 5: Tag release**

```bash
git tag -a v1.0.0 -m "Release v1.0.0 - Memory Assistant Plugin"
git push origin v1.0.0
```

**Step 6: Final commit**

```bash
git add CHANGELOG.md RELEASE.md
git commit -m "chore: prepare v1.0.0 release"
```

---

## Summary

This plan implements the Memory Assistant as a Claude Code Plugin with:

1. **12 main tasks** covering plugin structure, cross-platform support, skills, hooks, and documentation
2. **Zero configuration** - works out of the box after installation
3. **Auto-detection** - recognizes "请记住", "我强调", "重要" triggers
4. **Smart search** - automatically selects vector/keyword/hybrid mode
5. **Cross-platform** - macOS, Linux, Windows support via bash/PowerShell

**Total estimated steps**: ~60 individual steps across 12 tasks
**Testing**: Comprehensive test suite with cross-platform coverage
**Documentation**: User guide, architecture docs, installation guide
