# memory_assistant/core/project.py
from pathlib import Path


class ProjectIdentifier:
    """Identify and manage project memory directories."""

    def identify(self, cwd: Path) -> str:
        """Generate unique project ID."""
        return cwd.name.lower().replace(" ", "-")

    def get_project_memory_dir(self, cwd: Path) -> Path:
        """Get memory directory for project."""
        return cwd / ".claude-memory"

    def is_project_dir(self, cwd: Path) -> bool:
        """Check if directory is a project root."""
        indicators = [".git", "package.json", "pyproject.toml"]
        return any((cwd / indicator).exists() for indicator in indicators)
