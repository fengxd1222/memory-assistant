# memory_assistant/core/config.py
from pathlib import Path
from dataclasses import dataclass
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

    def get_project_memory_dir(self) -> Path:
        """Get memory directory for the current project.

        Note: Uses Path.cwd() which returns the current working directory
        at the time this method is called. This is typically the directory
        from which the Python interpreter was launched, and may differ from
        the script's location directory.
        """
        return Path.cwd() / ".claude-memory"
