# memory_assistant/skills/remember/handler.py
from typing import Optional
from pathlib import Path
import logging

from memory_assistant.core.auto_save import (
    AutoSaveDetector,
    MemorySaver,
    MemoryScope,
    MemoryCategory
)
from memory_assistant.core.project import ProjectIdentifier

logger = logging.getLogger(__name__)


class RememberHandler:
    """Handle remember skill triggers."""

    def __init__(self):
        self.detector = AutoSaveDetector()
        self.saver = MemorySaver()

    def handle(self, message: str) -> Optional[str]:
        """Handle remember trigger.

        Args:
            message: User message to process

        Returns:
            Response message for user, or None if not a trigger.
        """
        try:
            trigger = self.detector.detect(message)
            if not trigger or not trigger.should_save:
                return None

            content = trigger.content
            category = trigger.category.value

            # Save based on scope using enum comparison
            if trigger.scope == MemoryScope.PROJECT:
                success = self._save_to_project_memory(content, category)
                if success:
                    project_id = self._get_project_id()
                    return f"✅ 已保存到项目记忆 ({project_id})"
                else:
                    logger.error(f"Failed to save project memory: content={content[:50]}..., category={category}")
                    return "❌ 保存失败：无法写入项目记忆"
            else:
                success = self._save_to_global_memory(content, category)
                if success:
                    return f"✅ 已保存到全局{self._category_name(category)}"
                else:
                    logger.error(f"Failed to save global memory: content={content[:50]}..., category={category}")
                    return "❌ 保存失败：无法写入全局记忆"
        except Exception as e:
            logger.exception(f"Error handling remember trigger: {e}")
            return f"❌ 处理记忆时出错: {str(e)}"

    def _get_project_id(self) -> str:
        """Get current project ID."""
        try:
            identifier = ProjectIdentifier()
            return identifier.identify(Path.cwd())
        except Exception as e:
            logger.warning(f"Failed to get project ID: {e}")
            return "unknown"

    def _category_name(self, category: str) -> str:
        """Get human-readable category name.

        Args:
            category: Category value string (e.g., 'knowledge', 'preference')

        Returns:
            Human-readable Chinese name for the category.
        """
        names = {
            "knowledge": "知识库",
            "preference": "偏好",
            "lesson": "经验",
            "pattern": "模式"
        }
        return names.get(category, "记忆")

    def _save_to_project_memory(self, content: str, category: str) -> bool:
        """Save memory to project directory.

        Args:
            content: Memory content to save
            category: Memory category string

        Returns:
            True if save succeeded, False otherwise.
        """
        try:
            return self.saver.save_to_project(content, category)
        except Exception as e:
            logger.error(f"Project memory save error: {e}")
            return False

    def _save_to_global_memory(self, content: str, category: str) -> bool:
        """Save memory to global storage.

        Args:
            content: Memory content to save
            category: Memory category string

        Returns:
            True if save succeeded, False otherwise.
        """
        try:
            return self.saver.save_to_global(content, category)
        except Exception as e:
            logger.error(f"Global memory save error: {e}")
            return False


def check_and_remember(message: str) -> Optional[str]:
    """Convenience function to check and remember.

    Args:
        message: User message to process

    Returns:
        Response message or None if not a trigger.
    """
    handler = RememberHandler()
    return handler.handle(message)
