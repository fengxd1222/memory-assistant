# tests/test_platform.py
import pytest
import sys
import os
from pathlib import Path
from unittest.mock import patch
from memory_assistant.core.platform import PlatformConfig
from memory_assistant.core.config import MemoryConfig


class TestPlatformConfig:
    """Test suite for PlatformConfig class."""

    def test_detect_windows(self):
        """Test Windows platform detection."""
        original_platform = sys.platform
        try:
            sys.platform = "win32"
            assert PlatformConfig.is_windows() == True
            assert PlatformConfig.is_macos() == False
            assert PlatformConfig.is_linux() == False
        finally:
            sys.platform = original_platform

    def test_detect_macos(self):
        """Test macOS platform detection."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            assert PlatformConfig.is_windows() == False
            assert PlatformConfig.is_macos() == True
            assert PlatformConfig.is_linux() == False
        finally:
            sys.platform = original_platform

    def test_detect_linux(self):
        """Test Linux platform detection."""
        original_platform = sys.platform
        try:
            sys.platform = "linux"
            assert PlatformConfig.is_windows() == False
            assert PlatformConfig.is_macos() == False
            assert PlatformConfig.is_linux() == True
        finally:
            sys.platform = original_platform

    def test_detect_linux_with_version(self):
        """Test Linux platform detection with version suffix."""
        original_platform = sys.platform
        try:
            sys.platform = "linux2"
            assert PlatformConfig.is_linux() == True
        finally:
            sys.platform = original_platform

    def test_claude_dir_macos(self):
        """Test Claude directory on macOS."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            result = PlatformConfig.get_claude_dir()
            assert result == Path.home() / ".claude"
        finally:
            sys.platform = original_platform

    def test_claude_dir_linux(self):
        """Test Claude directory on Linux."""
        original_platform = sys.platform
        try:
            sys.platform = "linux"
            result = PlatformConfig.get_claude_dir()
            assert result == Path.home() / ".claude"
        finally:
            sys.platform = original_platform

    @patch.dict(os.environ, {"APPDATA": "/test/appdata"})
    def test_claude_dir_windows(self):
        """Test Claude directory on Windows."""
        original_platform = sys.platform
        try:
            sys.platform = "win32"
            result = PlatformConfig.get_claude_dir()
            # On Windows, should use APPDATA
            assert "claude" in str(result)
        finally:
            sys.platform = original_platform

    def test_memory_system_dir(self):
        """Test memory system directory path."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            result = PlatformConfig.get_memory_system_dir()
            expected = Path.home() / ".claude" / "memory-system"
            assert result == expected
        finally:
            sys.platform = original_platform

    def test_script_extension_windows(self):
        """Test script extension on Windows."""
        original_platform = sys.platform
        try:
            sys.platform = "win32"
            assert PlatformConfig.get_script_extension() == ".ps1"
        finally:
            sys.platform = original_platform

    def test_script_extension_unix(self):
        """Test script extension on Unix-like systems."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            assert PlatformConfig.get_script_extension() == ".sh"
        finally:
            sys.platform = original_platform

    def test_python_command_windows(self):
        """Test Python command on Windows."""
        original_platform = sys.platform
        try:
            sys.platform = "win32"
            assert PlatformConfig.get_python_command() == "python"
        finally:
            sys.platform = original_platform

    def test_python_command_unix(self):
        """Test Python command on Unix-like systems."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            assert PlatformConfig.get_python_command() == "python3"
        finally:
            sys.platform = original_platform


class TestMemoryConfig:
    """Test suite for MemoryConfig class."""

    def test_load_default_config(self):
        """Test loading default configuration."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            config = MemoryConfig.load()

            assert config.memory_system_home.name == "memory-system"
            assert config.auto_save_enabled == True
            assert config.auto_search_enabled == True
        finally:
            sys.platform = original_platform

    def test_get_project_memory_dir(self):
        """Test getting project-specific memory directory."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            config = MemoryConfig.load()

            result = config.get_project_memory_dir()
            assert ".claude-memory" in str(result)
        finally:
            sys.platform = original_platform

    def test_config_attributes(self):
        """Test MemoryConfig has all required attributes."""
        original_platform = sys.platform
        try:
            sys.platform = "darwin"
            config = MemoryConfig(
                memory_system_home=Path("/test/home"),
                global_memory_dir=Path("/test/global"),
                vector_db_path=Path("/test/vectors.db"),
                auto_save_enabled=False,
                auto_search_enabled=False
            )

            assert config.memory_system_home == Path("/test/home")
            assert config.global_memory_dir == Path("/test/global")
            assert config.vector_db_path == Path("/test/vectors.db")
            assert config.auto_save_enabled == False
            assert config.auto_search_enabled == False
        finally:
            sys.platform = original_platform
