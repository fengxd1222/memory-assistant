# memory_assistant/core/project_memory.py
from pathlib import Path
from datetime import datetime
from typing import Optional


class ProjectMemory:
    """Handle project-specific memory operations."""

    def __init__(self):
        from memory_assistant.core.project import ProjectIdentifier
        self.identifier = ProjectIdentifier()

    def save(self, content: str, category: str) -> None:
        """Save memory to project directory with automatic deduplication."""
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

        # Check for exact duplicates
        if file_path.exists():
            existing = file_path.read_text(encoding="utf-8")
            if self._is_exact_duplicate(content, existing):
                # Skip saving duplicate
                return

        # Append content with timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_entry = f"\n\n## {timestamp}\n\n{content}"

        try:
            if file_path.exists():
                existing = file_path.read_text(encoding="utf-8")
                file_path.write_text(existing + new_entry, encoding="utf-8")
            else:
                # Create with header
                header = f"# {target_file.replace('.md', '')}\n\n{new_entry}"
                file_path.write_text(header, encoding="utf-8")
        except (OSError, IOError) as e:
            raise RuntimeError(
                f"Failed to write to project memory file {file_path}: {e}"
            ) from e

    def _is_exact_duplicate(self, content: str, existing_content: str) -> bool:
        """Check if content is an exact duplicate.

        Args:
            content: New content to check
            existing_content: Existing file content

        Returns:
            True if exact duplicate exists
        """
        from memory_assistant.core.deduplication import MemoryDeduplicator
        deduplicator = MemoryDeduplicator()
        return deduplicator.is_exact_duplicate(content, existing_content)

    def get_context(self) -> Optional[str]:
        """Get project context if available."""
        cwd = Path.cwd()
        memory_dir = self.identifier.get_project_memory_dir(cwd)
        context_file = memory_dir / "CONTEXT.md"

        try:
            if context_file.exists():
                return context_file.read_text(encoding="utf-8")
            return None
        except (OSError, IOError) as e:
            raise RuntimeError(
                f"Failed to read project context file {context_file}: {e}"
            ) from e
