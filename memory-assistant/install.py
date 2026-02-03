#!/usr/bin/env python3
"""
Memory Assistant Plugin Installer

Installs the plugin to Claude Code configuration.
"""
from __future__ import annotations

import os
import sys
import shutil
import subprocess
from pathlib import Path
from typing import NoReturn


class InstallationError(Exception):
    """Raised when installation fails."""


def check_permissions(target_dir: Path) -> None:
    """Check if we have write permissions to target directory."""
    parent = target_dir.parent
    if parent.exists() and not os.access(parent, os.W_OK):
        raise InstallationError(
            f"Permission denied: Cannot write to {parent}\n"
            f"Try running with sudo or check directory permissions."
        )


def cleanup_partial_installation(plugin_dir: Path) -> None:
    """Remove partially installed plugin directory."""
    if plugin_dir.exists():
        try:
            shutil.rmtree(plugin_dir)
        except Exception:
            pass  # Best effort cleanup


def install_hooks(hooks_installer: Path) -> None:
    """Install git hooks."""
    try:
        subprocess.run(
            [sys.executable, str(hooks_installer)],
            check=True,
            capture_output=True,
            text=True
        )
    except subprocess.CalledProcessError as e:
        raise InstallationError(
            f"Failed to install hooks:\n"
            f"stdout: {e.stdout}\n"
            f"stderr: {e.stderr}"
        )


def install_dependencies(requirements: Path) -> None:
    """Install Python dependencies."""
    try:
        requirements_text = requirements.read_text().strip()
        if requirements_text:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
                check=True,
                capture_output=True,
                text=True
            )
    except subprocess.CalledProcessError as e:
        raise InstallationError(
            f"Failed to install dependencies:\n"
            f"stdout: {e.stdout}\n"
            f"stderr: {e.stderr}"
        )


def main() -> NoReturn:
    """Main installation routine.

    Returns:
        Never returns normally. Calls sys.exit() with appropriate exit code.
    """
    plugin_dir: Path | None = None

    try:
        from memory_assistant.core.platform import PlatformConfig

        platform = PlatformConfig()
        claude_dir = platform.get_claude_dir()
        plugin_dir = claude_dir / "plugins" / "memory-assistant"

        # Check permissions before starting
        check_permissions(plugin_dir)

        # Get current plugin directory (where install.py is located)
        current_dir = Path(__file__).parent.parent

        print(f"📦 安装 Memory Assistant Plugin...")
        print(f"   目标目录: {plugin_dir}")

        # Remove existing installation
        if plugin_dir.exists():
            print(f"🗑️  删除旧版本...")
            shutil.rmtree(plugin_dir)

        # Create parent directory if needed
        plugin_dir.parent.mkdir(parents=True, exist_ok=True)

        # Copy plugin directory
        print(f"📋 复制文件...")
        shutil.copytree(current_dir, plugin_dir)

        # Install hooks
        print(f"🔗 安装 hooks...")
        hooks_installer = plugin_dir / "hooks" / "install.py"
        if hooks_installer.exists():
            install_hooks(hooks_installer)

        # Install dependencies
        print(f"📚 安装依赖...")
        requirements = plugin_dir / "requirements.txt"
        if requirements.exists():
            install_dependencies(requirements)
        else:
            print(f"   无需额外依赖")

        print(f"\n✅ 安装完成！")
        print(f"\n📝 下一步：")
        print(f"   1. 在 ~/.claude/settings.json 中配置 hooks (见上方提示)")
        print(f"   2. 重启 Claude Code")
        print(f"   3. 尝试: '请记住：我喜欢用 Python 开发'")

        sys.exit(0)

    except InstallationError as e:
        print(f"\n❌ Installation failed: {e}", file=sys.stderr)
        if plugin_dir:
            cleanup_partial_installation(plugin_dir)
        sys.exit(1)

    except KeyboardInterrupt:
        print(f"\n\n⚠️  Installation cancelled by user.", file=sys.stderr)
        if plugin_dir:
            cleanup_partial_installation(plugin_dir)
        sys.exit(130)

    except Exception as e:
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        if plugin_dir:
            cleanup_partial_installation(plugin_dir)
        sys.exit(1)


if __name__ == "__main__":
    main()
