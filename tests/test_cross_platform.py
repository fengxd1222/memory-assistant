# tests/test_cross_platform.py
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
