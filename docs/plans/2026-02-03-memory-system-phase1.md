# Claude Code Memory System - Phase 1: 基础框架

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**目标:** 实现最小可用版本 - Hook 自动加载每日笔记和项目记忆，无需向量搜索和 AI 提取。

**架构:** 使用 SessionStart Hook 在会话开始时识别项目、加载今天的每日笔记和项目专属记忆，注入为 additionalContext。核心存储模块负责读写 Markdown 文件。

**技术栈:** Python 3.10+, Bash Hooks, Markdown 文件存储

---

## 前置准备

### Task 0: 项目初始化

**文件:**
- Create: `~/.claude/memory-system/core/__init__.py`
- Create: `~/.claude/memory-system/core/config.py`
- Create: `~/.claude/memory-system/utils/__init__.py`
- Create: `~/.claude/memory-system/utils/logger.py`
- Create: `~/.claude/memory-system/utils/file_utils.py`
- Create: `~/.claude/memory-system/memory/MEMORY.md`
- Create: `~/.claude/memory-system/memory/PREFERENCES.md`
- Create: `~/.claude/memory-system/memory/LESSONS.md`
- Create: `~/.claude/memory-system/memory/2026/02/2026-02-03.md`

**Step 1: 创建目录结构**

```bash
# 在实际系统中，路径应该是 ~/.claude/memory-system/
# 这里使用项目目录进行开发
mkdir -p ~/.claude/memory-system/{core,utils,hooks,memory/2026/02}
mkdir -p ~/.claude/memory-system/tests
```

**Step 2: 创建 requirements.txt**

```bash
cat > ~/.claude/memory-system/requirements.txt << 'EOF'
# MCP
mcp>=0.1.0

# HTTP
httpx>=0.25.0

# Data validation
pydantic>=2.0.0

# Logging
loguru>=0.7.0

# Testing
pytest>=7.0.0
pytest-asyncio>=0.21.0
pytest-cov>=4.0.0
EOF
```

**Step 3: 安装依赖**

```bash
cd ~/.claude/memory-system
pip install -r requirements.txt
```

**Step 4: Commit**

```bash
cd ~/.claude/memory-system
git init
git add requirements.txt
git commit -m "chore: initialize project with requirements"
```

---

## 核心模块

### Task 1: 配置管理模块

**文件:**
- Create: `core/config.py`
- Test: `tests/test_config.py`

**Step 1: 写配置测试**

```python
# tests/test_config.py
import pytest
from pathlib import Path
from core.config import MemoryConfig, get_config

def test_config_default_values():
    """测试默认配置值"""
    config = MemoryConfig()
    assert config.memory_dir == Path.home() / ".claude" / "memory-system" / "memory"
    assert config.project_memory_dir == ".claude-memory"
    assert config.daily_retention_days == 90

def test_get_config_singleton():
    """测试配置单例"""
    config1 = get_config()
    config2 = get_config()
    assert config1 is config2

def test_config_with_custom_path():
    """测试自定义路径"""
    config = MemoryConfig(memory_dir="/tmp/test-memory")
    assert config.memory_dir == Path("/tmp/test-memory")

def test_get_daily_note_path():
    """测试每日笔记路径生成"""
    config = get_config()
    from datetime import date
    test_date = date(2026, 2, 3)
    path = config.get_daily_note_path(test_date)
    assert "2026" in str(path)
    assert "02" in str(path)
    assert "2026-02-03.md" in str(path)
```

**Step 2: 运行测试（预期失败）**

```bash
cd ~/.claude/memory-system
pytest tests/test_config.py -v
# Expected: FAIL - ModuleNotFoundError
```

**Step 3: 实现配置模块**

```python
# core/config.py
from pathlib import Path
from dataclasses import dataclass, field
from datetime import date
import os

@dataclass
class MemoryConfig:
    """记忆系统配置"""
    memory_dir: Path = field(default_factory=lambda: Path.home() / ".claude" / "memory-system" / "memory")
    project_memory_dir: str = ".claude-memory"
    daily_retention_days: int = 90
    zhipu_api_key: str = field(default_factory=lambda: os.getenv("ZHIPU_API_KEY", ""))

    def get_daily_note_path(self, date: date) -> Path:
        """获取每日笔记路径"""
        return self.memory_dir / str(date.year) / f"{date.month:02d}" / f"{date.isoformat()}.md"

    def get_memory_file_path(self, category: str) -> Path:
        """获取记忆文件路径"""
        return self.memory_dir / f"{category.upper()}.md"

    def get_project_memory_dir(self, project_root: Path) -> Path:
        """获取项目记忆目录"""
        return project_root / self.project_memory_dir

# 全局配置实例
_config: MemoryConfig | None = None

def get_config() -> MemoryConfig:
    """获取全局配置单例"""
    global _config
    if _config is None:
        _config = MemoryConfig()
    return _config

def set_config(config: MemoryConfig) -> None:
    """设置全局配置"""
    global _config
    _config = config
```

**Step 4: 运行测试（预期通过）**

```bash
pytest tests/test_config.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add core/config.py tests/test_config.py
git commit -m "feat: implement configuration management module"
```

---

### Task 2: 日志工具模块

**文件:**
- Create: `utils/logger.py`
- Test: `tests/test_logger.py`

**Step 1: 写日志测试**

```python
# tests/test_logger.py
import pytest
from loguru import logger
from utils.logger import setup_logger, get_logger

def test_setup_logger():
    """测试日志设置"""
    setup_logger()
    assert logger.level("DEBUG")  # 默认级别

def test_get_logger():
    """测试获取 logger"""
    log = get_logger("test_module")
    assert log is not None
    log.info("test message")

def test_log_file_creation(tmp_path):
    """测试日志文件创建"""
    log_file = tmp_path / "test.log"
    setup_logger(log_file=str(log_file))
    logger.info("test")
    assert log_file.exists()
```

**Step 2: 运行测试（预期失败）**

```bash
pytest tests/test_logger.py -v
# Expected: FAIL
```

**Step 3: 实现日志模块**

```python
# utils/logger.py
from loguru import logger
import sys
from pathlib import Path

def setup_logger(log_file: str | Path = None, level: str = "INFO"):
    """设置日志系统"""
    logger.remove()  # 移除默认 handler

    # 控制台输出
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True
    )

    # 文件输出（如果指定）
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        logger.add(
            log_path,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=level,
            rotation="10 MB",
            retention="30 days"
        )

def get_logger(name: str):
    """获取指定名称的 logger"""
    return logger.bind(name=name)
```

**Step 4: 运行测试**

```bash
pytest tests/test_logger.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add utils/logger.py tests/test_logger.py
git commit -m "feat: add logging utility module"
```

---

### Task 3: 文件工具模块

**文件:**
- Create: `utils/file_utils.py`
- Test: `tests/test_file_utils.py`

**Step 1: 写测试**

```python
# tests/test_file_utils.py
import pytest
from pathlib import Path
from utils.file_utils import (
    ensure_directory,
    read_markdown_file,
    write_markdown_file,
    append_markdown_file
)

def test_ensure_directory(tmp_path):
    """测试目录创建"""
    test_dir = tmp_path / "nested" / "dir"
    ensure_directory(test_dir)
    assert test_dir.exists()
    assert test_dir.is_dir()

def test_read_write_markdown(tmp_path):
    """测试 Markdown 读写"""
    test_file = tmp_path / "test.md"
    content = "# Test\n\nHello world"
    write_markdown_file(test_file, content)
    assert test_file.exists()

    read_content = read_markdown_file(test_file)
    assert read_content == content

def test_append_markdown(tmp_path):
    """测试 Markdown 追加"""
    test_file = tmp_path / "test.md"
    write_markdown_file(test_file, "# Initial\n")
    append_markdown_file(test_file, "\n## Added\n")
    content = read_markdown_file(test_file)
    assert "Initial" in content
    assert "Added" in content

def test_read_nonexistent_file(tmp_path):
    """测试读取不存在的文件"""
    result = read_markdown_file(tmp_path / "nonexistent.md")
    assert result == ""

def test_extract_sections():
    """测试提取 Markdown 章节"""
    content = "# Section 1\nContent 1\n\n# Section 2\nContent 2"
    from utils.file_utils import extract_markdown_sections
    sections = extract_markdown_sections(content)
    assert "Section 1" in sections
    assert "Section 2" in sections
```

**Step 2: 运行测试**

```bash
pytest tests/test_file_utils.py -v
# Expected: FAIL
```

**Step 3: 实现文件工具**

```python
# utils/file_utils.py
from pathlib import Path
from typing import Dict

def ensure_directory(path: Path) -> None:
    """确保目录存在"""
    path.mkdir(parents=True, exist_ok=True)

def read_markdown_file(path: Path) -> str:
    """读取 Markdown 文件"""
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")

def write_markdown_file(path: Path, content: str) -> None:
    """写入 Markdown 文件"""
    ensure_directory(path.parent)
    path.write_text(content, encoding="utf-8")

def append_markdown_file(path: Path, content: str) -> None:
    """追加内容到 Markdown 文件"""
    if path.exists():
        existing = read_markdown_file(path)
        content = existing + "\n" + content
    write_markdown_file(path, content)

def extract_markdown_sections(content: str) -> Dict[str, str]:
    """提取 Markdown 章节内容"""
    import re
    sections = {}
    current_section = "root"
    current_content = []

    for line in content.split("\n"):
        if line.startswith("# "):
            if current_content:
                sections[current_section] = "\n".join(current_content).strip()
            current_section = line[2:].strip()
            current_content = []
        else:
            current_content.append(line)

    if current_content:
        sections[current_section] = "\n".join(current_content).strip()

    return sections
```

**Step 4: 运行测试**

```bash
pytest tests/test_file_utils.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add utils/file_utils.py tests/test_file_utils.py
git commit -m "feat: add file utility functions"
```

---

### Task 4: 项目识别模块

**文件:**
- Create: `core/project.py`
- Test: `tests/test_project.py`

**Step 1: 写测试**

```python
# tests/test_project.py
import pytest
from pathlib import Path
from core.project import ProjectIdentifier, identify_project
from unittest.mock import patch

def test_identify_from_git_remote(tmp_path):
    """测试从 git remote 识别项目"""
    # 创建模拟 git 目录
    git_dir = tmp_path / "test-project" / ".git"
    git_dir.mkdir(parents=True)

    # 模拟 git config 输出
    with patch('subprocess.run') as mock_run:
        mock_run.return_value.stdout = b"git@github.com:user/repo.git"
        identifier = identify_project(tmp_path / "test-project")
        assert identifier == "user/repo"

def test_identify_from_directory_name(tmp_path):
    """测试从目录名识别项目"""
    project_path = tmp_path / "my-project"
    project_path.mkdir()

    with patch('subprocess.run', side_effect=FileNotFoundError):
        identifier = identify_project(project_path)
        assert identifier == "my-project"

def test_get_project_memory_dir(tmp_path):
    """测试获取项目记忆目录"""
    project_path = tmp_path / "project"
    project_path.mkdir()

    memory_dir = ProjectIdentifier().get_project_memory_dir(project_path)
    assert memory_dir == project_path / ".claude-memory"

def test_project_memory_exists(tmp_path):
    """测试项目记忆目录是否存在"""
    project_path = tmp_path / "project"
    project_path.mkdir()

    # 不存在
    identifier = ProjectIdentifier()
    assert not identifier.project_memory_exists(project_path)

    # 创建后存在
    identifier.get_project_memory_dir(project_path).mkdir()
    assert identifier.project_memory_exists(project_path)

def test_read_project_context(tmp_path):
    """测试读取项目上下文"""
    project_path = tmp_path / "project"
    memory_dir = project_path / ".claude-memory"
    memory_dir.mkdir(parents=True)

    (memory_dir / "CONTEXT.md").write_text("# Project Context\n\nThis is a test project")

    identifier = ProjectIdentifier()
    context = identifier.read_project_context(project_path)
    assert "test project" in context
```

**Step 2: 运行测试**

```bash
pytest tests/test_project.py -v
# Expected: FAIL
```

**Step 3: 实现项目识别**

```python
# core/project.py
from pathlib import Path
import subprocess
from dataclasses import dataclass
from typing import Optional
from utils.logger import get_logger
from core.config import get_config

logger = get_logger("project")

@dataclass
class ProjectInfo:
    """项目信息"""
    id: str
    root: Path
    memory_dir: Path
    has_memory: bool = False

class ProjectIdentifier:
    """项目识别器"""

    def __init__(self):
        self.config = get_config()

    def identify(self, cwd: Path) -> Optional[str]:
        """识别当前项目"""
        # 首先尝试从 git remote 获取
        git_id = self._identify_from_git(cwd)
        if git_id:
            return git_id

        # 否则使用目录名
        return cwd.name

    def _identify_from_git(self, cwd: Path) -> Optional[str]:
        """从 git remote 获取项目 ID"""
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=cwd,
                capture_output=True,
                timeout=2
            )
            if result.returncode == 0:
                url = result.stdout.decode().strip()
                # 提取项目名: git@github.com:user/repo.git -> user/repo
                # 或 https://github.com/user/repo.git -> user/repo
                if ":" in url:
                    project_part = url.split(":")[-1]
                else:
                    project_part = url.split("/")[-2:]

                return project_part.replace(".git", "")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass
        return None

    def get_project_memory_dir(self, cwd: Path) -> Path:
        """获取项目记忆目录"""
        return cwd / self.config.project_memory_dir

    def project_memory_exists(self, cwd: Path) -> bool:
        """检查项目记忆是否存在"""
        memory_dir = self.get_project_memory_dir(cwd)
        return memory_dir.exists() and any(memory_dir.iterdir())

    def read_project_context(self, cwd: Path) -> str:
        """读取项目上下文"""
        memory_dir = self.get_project_memory_dir(cwd)
        if not memory_dir.exists():
            return ""

        context_file = memory_dir / "CONTEXT.md"
        if context_file.exists():
            return context_file.read_text(encoding="utf-8")

        # 如果没有 CONTEXT.md，尝试读取其他文件
        content_parts = []
        for file in ["PATTERNS.md", "LESSONS.md"]:
            file_path = memory_dir / file
            if file_path.exists():
                content_parts.append(f"## {file}\n\n{file_path.read_text(encoding='utf-8')}")

        return "\n\n".join(content_parts)

def identify_project(cwd: Path) -> Optional[str]:
    """便捷函数：识别项目"""
    return ProjectIdentifier().identify(cwd)
```

**Step 4: 运行测试**

```bash
pytest tests/test_project.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add core/project.py tests/test_project.py
git commit -m "feat: add project identification module"
```

---

### Task 5: 存储模块

**文件:**
- Create: `core/storage.py`
- Test: `tests/test_storage.py`

**Step 1: 写测试**

```python
# tests/test_storage.py
import pytest
from pathlib import Path
from datetime import date
from core.storage import MemoryStorage, Memory
from core.config import get_config

@pytest.fixture
def storage(tmp_path):
    """创建临时存储"""
    config = get_config()
    config.memory_dir = tmp_path / "memory"
    return MemoryStorage()

def test_write_daily_note(storage, tmp_path):
    """测试写入每日笔记"""
    content = "# Today's Work\n\n- Implemented feature X"
    storage.write_daily_note(content)
    note_path = tmp_path / "memory" / str(date.today().year) / f"{date.today().month:02d}" / f"{date.today().isoformat()}.md"
    assert note_path.exists()
    assert "feature X" in note_path.read_text()

def test_read_daily_note(storage):
    """测试读取每日笔记"""
    content = "# Test\n\nContent"
    storage.write_daily_note(content)
    read = storage.read_daily_note()
    assert "Test" in read

def test_write_memory(storage, tmp_path):
    """测试写入记忆"""
    memory = Memory(
        id="test-1",
        content="Test memory content",
        category="knowledge",
        file_path="MEMORY.md"
    )
    storage.write_memory(memory)

    memory_file = tmp_path / "memory" / "MEMORY.md"
    assert memory_file.exists()
    assert "Test memory content" in memory_file.read_text()

def test_read_memory_file(storage):
    """测试读取记忆文件"""
    storage.write_memory(Memory(
        id="test-1",
        content="# Test Memory\n\nContent here",
        category="knowledge",
        file_path="MEMORY.md"
    ))

    content = storage.read_memory_file("MEMORY.md")
    assert "Test Memory" in content
    assert "Content here" in content

def test_append_to_daily_note(storage):
    """测试追加到每日笔记"""
    storage.write_daily_note("# Initial\n\nContent 1")
    storage.append_to_daily_note("\n\n## Added\n\nContent 2")

    content = storage.read_daily_note()
    assert "Content 1" in content
    assert "Content 2" in content

def test_load_project_memory(tmp_path, storage):
    """测试加载项目记忆"""
    project_dir = tmp_path / "project"
    memory_dir = project_dir / ".claude-memory"
    memory_dir.mkdir(parents=True)

    (memory_dir / "PATTERNS.md").write_text("# Patterns\n\nUse TypeScript")
    (memory_dir / "LESSONS.md").write_text("# Lessons\n\nAvoid callback hell")

    content = storage.load_project_memory(project_dir)
    assert "TypeScript" in content
    assert "callback hell" in content

def test_load_project_memory_when_not_exists(tmp_path, storage):
    """测试项目记忆不存在时"""
    project_dir = tmp_path / "project"
    project_dir.mkdir()

    content = storage.load_project_memory(project_dir)
    assert content == ""
```

**Step 2: 运行测试**

```bash
pytest tests/test_storage.py -v
# Expected: FAIL
```

**Step 3: 实现存储模块**

```python
# core/storage.py
from pathlib import Path
from datetime import date
from dataclasses import dataclass
from typing import Optional, List
from core.config import get_config
from utils.file_utils import read_markdown_file, write_markdown_file, append_markdown_file, ensure_directory
from utils.logger import get_logger

logger = get_logger("storage")

@dataclass
class Memory:
    """记忆数据结构"""
    id: str
    content: str
    category: str
    file_path: str
    project_id: Optional[str] = None
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []

class MemoryStorage:
    """记忆存储管理"""

    def __init__(self):
        self.config = get_config()

    def write_daily_note(self, content: str, note_date: date = None) -> Path:
        """写入每日笔记"""
        if note_date is None:
            note_date = date.today()

        note_path = self.config.get_daily_note_path(note_date)
        write_markdown_file(note_path, content)
        logger.info(f"Written daily note to {note_path}")
        return note_path

    def read_daily_note(self, note_date: date = None) -> str:
        """读取每日笔记"""
        if note_date is None:
            note_date = date.today()

        note_path = self.config.get_daily_note_path(note_date)
        return read_markdown_file(note_path)

    def append_to_daily_note(self, content: str, note_date: date = None) -> None:
        """追加到每日笔记"""
        if note_date is None:
            note_date = date.today()

        note_path = self.config.get_daily_note_path(note_date)
        append_markdown_file(note_path, content)

    def write_memory(self, memory: Memory) -> None:
        """写入记忆到文件"""
        memory_path = self.config.memory_dir / memory.file_path
        existing_content = read_markdown_file(memory_path)

        # 构建新记忆条目
        entry = self._format_memory_entry(memory)

        # 追加到文件
        new_content = existing_content + "\n\n" + entry if existing_content else entry
        write_markdown_file(memory_path, new_content)
        logger.info(f"Written memory {memory.id} to {memory.file_path}")

    def read_memory_file(self, category: str) -> str:
        """读取记忆文件"""
        memory_path = self.config.get_memory_file_path(category)
        return read_markdown_file(memory_path)

    def load_project_memory(self, project_root: Path) -> str:
        """加载项目记忆"""
        from core.project import ProjectIdentifier

        identifier = ProjectIdentifier()
        memory_dir = identifier.get_project_memory_dir(project_root)

        if not memory_dir.exists():
            return ""

        content_parts = []
        for file in ["CONTEXT.md", "PATTERNS.md", "LESSONS.md"]:
            file_path = memory_dir / file
            if file_path.exists():
                content = read_markdown_file(file_path)
                if content.strip():
                    header = file.replace(".md", "").replace("_", " ").title()
                    content_parts.append(f"## {header}\n\n{content}")

        return "\n\n".join(content_parts)

    def _format_memory_entry(self, memory: Memory) -> str:
        """格式化记忆条目"""
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        tags_str = " ".join([f"#{t}" for t in memory.tags]) if memory.tags else ""

        parts = [
            f"### {memory.id}",
            f"**Date:** {timestamp}",
        ]

        if memory.project_id:
            parts.append(f"**Project:** {memory.project_id}")

        if tags_str:
            parts.append(f"**Tags:** {tags_str}")

        parts.append(f"\n{memory.content}")

        return "\n".join(parts)
```

**Step 4: 运行测试**

```bash
pytest tests/test_storage.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add core/storage.py tests/test_storage.py
git commit -m "feat: implement memory storage module"
```

---

## Hook 实现

### Task 6: SessionStart Hook

**文件:**
- Create: `hooks/session-start.sh`
- Test: `tests/test_hooks.py`

**Step 1: 写测试**

```python
# tests/test_hooks.py
import pytest
import json
import subprocess
from pathlib import Path
from unittest.mock import patch
from core.storage import MemoryStorage

def test_session_start_hook_output():
    """测试 SessionStart Hook 输出格式"""
    # 准备测试数据
    storage = MemoryStorage()
    storage.write_daily_note("# Today\n\n- Test work")

    # 调用 hook 脚本
    result = subprocess.run(
        ["bash", "hooks/session-start.sh"],
        input=json.dumps({
            "session_id": "test-123",
            "cwd": str(Path.cwd()),
            "hook_event_name": "SessionStart",
            "source": "startup"
        }),
        capture_output=True,
        text=True,
        cwd=Path.home() / ".claude/memory-system"
    )

    output = json.loads(result.stdout)
    assert "hookSpecificOutput" in output
    assert output["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert "additionalContext" in output["hookSpecificOutput"]
```

**Step 2: 运行测试**

```bash
pytest tests/test_hooks.py::test_session_start_hook_output -v
# Expected: FAIL
```

**Step 3: 实现 SessionStart Hook**

```bash
# hooks/session-start.sh
#!/bin/bash

set -e

# 读取输入
INPUT=$(cat)
SESSION_ID=$(echo "$INPUT" | jq -r '.session_id // empty')
CWD=$(echo "$INPUT" | jq -r '.cwd // empty')
SOURCE=$(echo "$INPUT" | jq -r '.source // "startup"')

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_SYSTEM_HOME="${MEMORY_SYSTEM_HOME:-~/.claude/memory-system}"

# 构建上下文
CONTEXT Parts=()

# 1. 加载今日笔记
TODAY_NOTE=$(python3 -c "
from datetime import date
from pathlib import Path
import sys
sys.path.insert(0, '$MEMORY_SYSTEM_HOME')
from core.storage import MemoryStorage
from core.config import get_config

config = get_config()
storage = MemoryStorage()
content = storage.read_daily_note()
if content:
    print(content)
" 2>/dev/null || echo "")

if [ -n "$TODAY_NOTE" ]; then
    CONTEXT_PARTS+=("## 今日笔记")
    CONTEXT_PARTS+=("$TODAY_NOTE")
    CONTEXT_PARTS+=("")
fi

# 2. 加载项目记忆（如果在项目目录中）
PROJECT_MEMORY=$(python3 -c "
import sys
from pathlib import Path
sys.path.insert(0, '$MEMORY_SYSTEM_HOME')
from core.storage import MemoryStorage

storage = MemoryStorage()
content = storage.load_project_memory(Path('$CWD'))
if content:
    print(content)
" 2>/dev/null || echo "")

if [ -n "$PROJECT_MEMORY" ]; then
    CONTEXT_PARTS+=("## 项目记忆")
    CONTEXT_PARTS+=("$PROJECT_MEMORY")
    CONTEXT_PARTS+=("")
fi

# 3. 加载全局偏好和教训
GLOBAL_PREFERENCES=$(python3 -c "
import sys
from pathlib import Path
sys.path.insert(0, '$MEMORY_SYSTEM_HOME')
from core.storage import MemoryStorage

storage = MemoryStorage()
prefs = storage.read_memory_file('PREFERENCES')
lessons = storage.read_memory_file('LESSONS')
if prefs:
    print('## 偏好')
    print(prefs)
if lessons:
    print('## 经验教训')
    print(lessons)
" 2>/dev/null || echo "")

if [ -n "$GLOBAL_PREFERENCES" ]; then
    CONTEXT_PARTS+=("$GLOBAL_PREFERENCES")
    CONTEXT_PARTS+=("")
fi

# 组合上下文
ADDITIONAL_CONTEXT=""
if [ ${#CONTEXT_PARTS[@]} -gt 0 ]; then
    ADDITIONAL_CONTEXT=$(IFS=$'\n'; echo "${CONTEXT_PARTS[*]}")
fi

# 输出 JSON
jq -n \
    --arg context "$ADDITIONAL_CONTEXT" \
    '{
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: $context
        }
    }'

exit 0
```

**Step 4: 使脚本可执行**

```bash
chmod +x ~/.claude/memory-system/hooks/session-start.sh
```

**Step 5: 运行测试**

```bash
pytest tests/test_hooks.py::test_session_start_hook_output -v
# Expected: PASS
```

**Step 6: Commit**

```bash
git add hooks/session-start.sh tests/test_hooks.py
git commit -m "feat: implement SessionStart hook"
```

---

### Task 7: 注册 Hook 到 Claude Code

**文件:**
- Modify: `~/.claude/settings.json`

**Step 1: 读取现有配置**

```bash
cat ~/.claude/settings.json
```

**Step 2: 添加 Hook 配置**

```bash
# 使用 jq 添加 hooks 配置
jq '.hooks = {
    "SessionStart": [
        {
            "matcher": "startup|resume|clear|compact",
            "hooks": [
                {
                    "type": "command",
                    "command": "~/.claude/memory-system/hooks/session-start.sh",
                    "timeout": 10
                }
            ]
        }
    ]
}' ~/.claude/settings.json > ~/.claude/settings.json.tmp && mv ~/.claude/settings.json.tmp ~/.claude/settings.json
```

**或者手动编辑**，确保 `~/.claude/settings.json` 包含：

```json
{
  "env": {
    ...
  },
  "enabledPlugins": {
    ...
  },
  "permissions": {
    ...
  },
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/memory-system/hooks/session-start.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

**Step 3: 验证配置**

```bash
cat ~/.claude/settings.json | jq .hooks
```

**Step 4: 测试 Hook**

```bash
# 启动新的 Claude Code 会话测试
# 或者直接测试 hook
echo '{"session_id":"test","cwd":"/Users/fengxudong/Desktop/projects/claude-memory","hook_event_name":"SessionStart","source":"startup"}' | bash ~/.claude/memory-system/hooks/session-start.sh
```

**Step 5: Commit**

```bash
cd ~/.claude/memory-system
# 提交配置说明
cat > docs/HOOK_SETUP.md << 'EOF'
# Hook 设置说明

## 手动配置

编辑 `~/.claude/settings.json`，添加以下内容：

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/memory-system/hooks/session-start.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

## 验证

运行以下命令验证 Hook 是否正常工作：

```bash
echo '{"session_id":"test","cwd":"/path/to/project","hook_event_name":"SessionStart","source":"startup"}' | bash ~/.claude/memory-system/hooks/session-start.sh
```

预期输出：
```json
{
  "hookSpecificOutput": {
    "hookEventName": "SessionStart",
    "additionalContext": "..."
  }
}
```
EOF

git add docs/HOOK_SETUP.md
git commit -m "docs: add hook setup instructions"
```

---

## 集成测试

### Task 8: 端到端测试

**文件:**
- Create: `tests/integration/test_e2e.py`

**Step 1: 写集成测试**

```python
# tests/integration/test_e2e.py
import pytest
import subprocess
import json
from pathlib import Path
from datetime import date
from core.storage import MemoryStorage
from core.project import ProjectIdentifier

@pytest.fixture
def setup_memory_env(tmp_path):
    """设置测试环境"""
    # 设置配置
    from core.config import set_config, MemoryConfig
    config = MemoryConfig(memory_dir=tmp_path / "memory")
    set_config(config)

    # 创建今日笔记
    storage = MemoryStorage()
    storage.write_daily_note("# 今日工作\n\n- 实现了用户认证\n- 修复了登录 bug")

    # 创建项目记忆
    project_dir = tmp_path / "test-project"
    project_dir.mkdir()
    memory_dir = project_dir / ".claude-memory"
    memory_dir.mkdir()

    (memory_dir / "PATTERNS.md").write_text("# 开发模式\n\n使用 TypeScript 编写新功能")
    (memory_dir / "LESSONS.md").write_text("# 经验教训\n\n避免在生产环境使用 debug 模式")

    return {
        "project_dir": project_dir,
        "tmp_path": tmp_path
    }

def test_session_start_hook_integration(setup_memory_env):
    """测试 SessionStart Hook 集成"""
    project_dir = setup_memory_env["project_dir"]

    # 准备 Hook 输入
    hook_input = {
        "session_id": "integration-test",
        "cwd": str(project_dir),
        "hook_event_name": "SessionStart",
        "source": "startup"
    }

    # 调用 Hook
    result = subprocess.run(
        ["bash", str(Path.home() / ".claude/memory-system/hooks/session-start.sh")],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True
    )

    assert result.returncode == 0

    output = json.loads(result.stdout)
    context = output["hookSpecificOutput"]["additionalContext"]

    # 验证上下文内容
    assert "今日工作" in context
    assert "用户认证" in context
    assert "开发模式" in context
    assert "TypeScript" in context
    assert "经验教训" in context
    assert "debug 模式" in context

def test_project_identification_integration(setup_memory_env):
    """测试项目识别集成"""
    project_dir = setup_memory_env["project_dir"]

    identifier = ProjectIdentifier()
    project_id = identifier.identify(project_dir)
    assert project_id == "test-project"

    # 检查项目记忆目录
    memory_dir = identifier.get_project_memory_dir(project_dir)
    assert memory_dir.exists()

    # 读取项目记忆
    context = identifier.read_project_context(project_dir)
    assert "TypeScript" in context
    assert "debug 模式" in context

def test_storage_integration(setup_memory_env):
    """测试存储集成"""
    storage = MemoryStorage()

    # 读取今日笔记
    daily_note = storage.read_daily_note()
    assert "用户认证" in daily_note
    assert "登录 bug" in daily_note

    # 读取记忆文件
    from core.config import get_config
    config = get_config()
    memory_file = config.memory_dir / str(date.today().year) / f"{date.today().month:02d}" / f"{date.today().isoformat()}.md"
    assert memory_file.exists()
```

**Step 2: 运行集成测试**

```bash
pytest tests/integration/test_e2e.py -v
# Expected: PASS
```

**Step 3: Commit**

```bash
git add tests/integration/test_e2e.py
git commit -m "test: add end-to-end integration tests"
```

---

## 文档与收尾

### Task 9: 编写使用文档

**文件:**
- Create: `README.md`
- Create: `docs/USER_GUIDE.md`

**Step 1: 创建 README**

```markdown
# Claude Code Memory System

为 Claude Code 实现自动追加的三层记忆能力。

## 特性

- **三层记忆架构**：知识图谱、每日笔记、隐性知识
- **渐进式披露**：需要时才检索和加载相关记忆
- **自动捕获**：通过 Hook 自动在会话开始时加载记忆
- **项目专属**：支持项目级别的记忆隔离

## 安装

```bash
# 克隆项目
cd ~/.claude/memory-system
pip install -r requirements.txt
```

## 配置

### 1. 设置 Hook

编辑 `~/.claude/settings.json`，添加：

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/memory-system/hooks/session-start.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

### 2. 配置 API Key（可选，用于后续阶段）

```bash
export ZHIPU_API_KEY="your-api-key"
```

## 使用

### 自动加载

每次启动 Claude Code 时，相关记忆会自动加载到上下文中。

### 项目记忆

在项目根目录创建 `.claude-memory/` 目录：

```
.claude-memory/
├── CONTEXT.md      # 项目背景
├── PATTERNS.md     # 开发模式
└── LESSONS.md      # 经验教训
```

### 全局记忆

全局记忆存储在 `~/.claude/memory/memory/`：

- `MEMORY.md` - 知识图谱
- `PREFERENCES.md` - 个人偏好
- `LESSONS.md` - 经验教训
- `2026/02/2026-02-03.md` - 每日笔记

## 当前状态

**Phase 1 完成**：
- ✅ 项目识别
- ✅ 每日笔记存储
- ✅ 项目记忆加载
- ✅ SessionStart Hook

**后续阶段**：
- Phase 2: MCP 服务器（交互式工具）
- Phase 3: AI 自动提取
- Phase 4: 向量搜索

## 文档

- [实现设计](IMPLEMENTATION_DESIGN.md)
- [用户指南](docs/USER_GUIDE.md)
- [Hook 设置](docs/HOOK_SETUP.md)
```

**Step 2: 创建用户指南**

```markdown
# 用户指南

## 快速开始

### 1. 验证安装

```bash
echo '{"session_id":"test","cwd":"/path/to/project","hook_event_name":"SessionStart","source":"startup"}' | bash ~/.claude/memory-system/hooks/session-start.sh
```

### 2. 创建项目记忆

在项目根目录：

```bash
mkdir -p .claude-memory
cat > .claude-memory/CONTEXT.md << 'EOF'
# 项目背景

这是一个 Web 应用，使用 React + Node.js。
EOF

cat > .claude-memory/PATTERNS.md << 'EOF'
# 开发模式

- 新功能使用 TypeScript
- 组件使用函数式组件 + Hooks
EOF
```

### 3. 测试

启动新的 Claude Code 会话，记忆会自动加载。

## 记忆文件说明

### 每日笔记

自动创建在 `~/.claude/memory/memory/YYYY/MM/YYYY-MM-DD.md`

格式：
```markdown
# 2026-02-03

## 上午
- 实现了用户认证
- 修复了登录 bug

## 下午
- 重构了 API 层
```

### 项目记忆

存储在项目目录 `.claude-memory/`：

- `CONTEXT.md` - 项目背景、架构
- `PATTERNS.md` - 开发模式、代码风格
- `LESSONS.md` - 经验教训、注意事项

### 全局记忆

存储在 `~/.claude/memory/memory/`：

- `MEMORY.md` - 知识图谱（实体、事件）
- `PREFERENCES.md` - 个人偏好
- `LESSONS.md` - 通用经验教训
```

**Step 3: Commit**

```bash
git add README.md docs/USER_GUIDE.md
git commit -m "docs: add README and user guide"
```

---

## Phase 1 完成检查清单

### Task 10: 验收测试

**Step 1: 运行全部测试**

```bash
cd ~/.claude/memory-system
pytest -v --cov=core --cov=utils --cov-report=html
```

**Step 2: 检查覆盖率**

```bash
# 查看覆盖率报告
open htmlcov/index.html
```

**Step 3: 手动测试**

```bash
# 1. 创建测试项目记忆
cd /tmp/test-project
mkdir -p .claude-memory
echo "# Test Project\n\nThis is a test" > .claude-memory/CONTEXT.md

# 2. 测试 Hook
echo '{"session_id":"test","cwd":"/tmp/test-project","hook_event_name":"SessionStart","source":"startup"}' | bash ~/.claude/memory-system/hooks/session-start.sh

# 3. 验证输出包含项目记忆
```

**Step 4: 功能检查清单**

- [ ] Hook 正确加载今日笔记
- [ ] Hook 正确加载项目记忆
- [ ] Hook 正确加载全局偏好
- [ ] 项目识别正常工作（git remote 或目录名）
- [ ] 记忆文件正确创建
- [ ] 输出格式符合 Claude Code 要求
- [ ] 所有测试通过
- [ ] 代码覆盖率 > 80%

**Step 5: 打标签**

```bash
cd ~/.claude/memory-system
git tag v0.1.0-phase1
git push origin v0.1.0-phase1  # 如果有远程仓库
```

---

**Phase 1 完成！**

下一步：Phase 2 - MCP 服务器实现
