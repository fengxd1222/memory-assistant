# memory_assistant/core/auto_save.py
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class MemoryScope(Enum):
    """Memory scope."""
    AUTO = "auto"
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

    SAVE_PATTERNS = [
        "请记住", "记住", "我强调", "重要", "注意",
    ]

    PROJECT_KEYWORDS = [
        "项目", "当前项目", "这个项目",
        "前端", "后端", "技术栈",
        "部署", "架构", "代码",
        "项目使用", "我们用"
    ]

    PREFERENCE_KEYWORDS = [
        "我喜欢", "我偏好", "我习惯",
        "风格", "主题", "配置"
    ]

    def should_save(self, message: str) -> bool:
        """Check if message should trigger auto-save."""
        for pattern in self.SAVE_PATTERNS:
            if pattern in message:
                return True
        return False

    def determine_scope_and_category(
        self, content: str
    ) -> Tuple[MemoryScope, MemoryCategory]:
        """Determine memory scope and category from content."""
        is_project = any(kw in content for kw in self.PROJECT_KEYWORDS)
        is_preference = any(kw in content for kw in self.PREFERENCE_KEYWORDS)

        if is_project:
            return MemoryScope.PROJECT, MemoryCategory.PATTERN
        elif is_preference:
            return MemoryScope.GLOBAL, MemoryCategory.PREFERENCE
        else:
            return MemoryScope.GLOBAL, MemoryCategory.KNOWLEDGE

    def detect(self, message: str) -> Optional[MemoryTrigger]:
        """Detect if message triggers memory save."""
        if not self.should_save(message):
            return None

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


class MemorySaver:
    """Save memory using subagent process."""

    def __init__(self):
        from memory_assistant.core.platform import PlatformConfig
        self.platform = PlatformConfig()
        self.memory_dir = self.platform.get_memory_system_dir()

    def save_to_project(self, content: str, category: str) -> bool:
        """Save to project memory directory."""
        from memory_assistant.core.project_memory import ProjectMemory
        project_mem = ProjectMemory()
        project_mem.save(content, category)
        return True

    def save_to_global(self, content: str, category: str) -> bool:
        """Save to global memory."""
        import sys
        import uuid
        sys.path.insert(0, str(self.memory_dir))
        try:
            from core.storage import Memory
            from core.storage import MemoryStorage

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
        except ImportError:
            # Fallback if memory-system not installed
            return self._fallback_global_save(content, category)

    def _get_file_name(self, category: str) -> str:
        """Get file name for category."""
        mapping = {
            "knowledge": "MEMORY.md",
            "preference": "PREFERENCES.md",
            "lesson": "LESSONS.md",
            "pattern": "PATTERNS.md"
        }
        return mapping.get(category, "MEMORY.md")

    def _fallback_global_save(self, content: str, category: str) -> bool:
        """Fallback save when memory-system not available."""
        memory_dir = self.memory_dir / "global"
        memory_dir.mkdir(parents=True, exist_ok=True)

        file_map = {
            "knowledge": "MEMORY.md",
            "preference": "PREFERENCES.md",
            "lesson": "LESSONS.md",
            "pattern": "PATTERNS.md"
        }
        filename = file_map.get(category, "MEMORY.md")
        filepath = memory_dir / filename

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = f"\n\n## {timestamp}\n\n{content}"

        try:
            if filepath.exists():
                existing = filepath.read_text(encoding="utf-8")
                filepath.write_text(existing + entry, encoding="utf-8")
            else:
                header = f"# {filename.replace('.md', '')}\n\n{entry}"
                filepath.write_text(header, encoding="utf-8")
            return True
        except (OSError, IOError) as e:
            raise RuntimeError(
                f"Failed to write to global memory file {filepath}: {e}"
            ) from e
