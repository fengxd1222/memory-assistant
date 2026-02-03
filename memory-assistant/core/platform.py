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
