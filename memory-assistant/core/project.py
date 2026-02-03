# memory_assistant/core/project.py
from pathlib import Path
import hashlib
import subprocess
import logging

logger = logging.getLogger(__name__)


class ProjectIdentifier:
    """Identify and manage project memory directories."""

    def identify(self, cwd: Path) -> str:
        """Generate unique project ID.

        Args:
            cwd: Current working directory path

        Returns:
            Project ID (8-character hash from git remote, or directory name)
        """
        # Try git remote URL
        git_dir = cwd / ".git"
        if git_dir.exists():
            try:
                result = subprocess.run(
                    ["git", "config", "--get", "remote.origin.url"],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    check=False
                )

                remote_url = result.stdout.strip()

                if remote_url:
                    # Hash URL to get consistent ID (using SHA-256 for better security)
                    hash_obj = hashlib.sha256(remote_url.encode())
                    return hash_obj.hexdigest()[:8]
            except (subprocess.SubprocessError, OSError) as e:
                logger.debug(f"Git command failed: {e}")

        # Fallback to directory name
        dir_name = cwd.name
        if not dir_name:
            # Handle edge case of empty directory name (e.g., root path)
            dir_name = "root-project"
        return dir_name.lower().replace(" ", "-")

    def get_project_memory_dir(self, cwd: Path) -> Path:
        """Get memory directory for project.

        Args:
            cwd: Current working directory path

        Returns:
            Path to project's .claude-memory directory
        """
        return cwd / ".claude-memory"

    def is_project_dir(self, cwd: Path) -> bool:
        """Check if directory is a project root.

        Args:
            cwd: Directory path to check

        Returns:
            True if directory appears to be a project root
        """
        # Has .git or common project files
        indicators = [
            ".git",
            "package.json",
            "pyproject.toml",
            "Cargo.toml",
            "go.mod",
            "pom.xml",
            "build.gradle",
            "requirements.txt",
            "Gemfile"
        ]
        return any((cwd / indicator).exists() for indicator in indicators)
