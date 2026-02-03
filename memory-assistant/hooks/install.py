#!/usr/bin/env python3
"""
Hook installer for Memory Assistant Plugin.
"""
import sys
import shutil
import stat
from pathlib import Path
from typing import Optional


def verify_hook_file(file_path: Path) -> bool:
    """Verify that a hook file exists and is readable.

    Args:
        file_path: Path to the hook file to verify.

    Returns:
        True if the file exists and is readable, False otherwise.
    """
    if not file_path.exists():
        print(f"❌ Error: Hook file does not exist: {file_path}")
        return False

    if not file_path.is_file():
        print(f"❌ Error: Path is not a file: {file_path}")
        return False

    try:
        with open(file_path, 'r') as f:
            f.read(1)
    except Exception as e:
        print(f"❌ Error: Cannot read hook file {file_path}: {e}")
        return False

    return True


def install_hooks() -> bool:
    """Install hooks to Claude Code configuration.

    Returns:
        True if installation succeeded, False otherwise.

    Raises:
        OSError: If hook directory cannot be created.
        IOError: If source files cannot be read.
        RuntimeError: If platform detection fails.
    """
    from memory_assistant.core.platform import PlatformConfig

    try:
        platform = PlatformConfig()
    except Exception as e:
        raise RuntimeError(f"Failed to initialize platform configuration: {e}")

    claude_dir = platform.get_claude_dir()
    hooks_dir = claude_dir / "hooks"

    # Ensure hooks directory exists
    try:
        hooks_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"❌ Error: Failed to create hooks directory {hooks_dir}: {e}")
        raise

    # Get script extension
    ext = platform.get_script_extension()

    # Copy session-start hook
    src_start = Path(__file__).parent / f"session-start{ext}"
    dst_start = hooks_dir / f"session-start-memory-assistant{ext}"

    try:
        shutil.copy(src_start, dst_start)
        print(f"✅ Installed session-start hook to {dst_start}")
    except (OSError, IOError) as e:
        print(f"❌ Error: Failed to copy session-start hook: {e}")
        raise RuntimeError(f"Failed to copy {src_start} to {dst_start}: {e}")

    # Verify copied file
    if not verify_hook_file(dst_start):
        raise RuntimeError(f"Session-start hook installation verification failed: {dst_start}")

    # Make hook executable on Unix platforms
    if not platform.is_windows():
        try:
            dst_start.chmod(dst_start.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        except OSError as e:
            print(f"⚠️  Warning: Failed to make session-start hook executable: {e}")

    # Copy session-end hook
    src_end = Path(__file__).parent / f"session-end{ext}"
    dst_end = hooks_dir / f"session-end-memory-assistant{ext}"

    try:
        shutil.copy(src_end, dst_end)
        print(f"✅ Installed session-end hook to {dst_end}")
    except (OSError, IOError) as e:
        print(f"❌ Error: Failed to copy session-end hook: {e}")
        raise RuntimeError(f"Failed to copy {src_end} to {dst_end}: {e}")

    # Verify copied file
    if not verify_hook_file(dst_end):
        raise RuntimeError(f"Session-end hook installation verification failed: {dst_end}")

    # Make hook executable on Unix platforms
    if not platform.is_windows():
        try:
            dst_end.chmod(dst_end.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        except OSError as e:
            print(f"⚠️  Warning: Failed to make session-end hook executable: {e}")

    # Note: User needs to configure these in settings.json
    print("\n⚠️  请在 ~/.claude/settings.json 中添加以下配置：")
    if platform.is_windows():
        print("""
{
  "hooks": {
    "SessionStart": [
      "powershell -File ~/AppData/Roaming/claude/hooks/session-start-memory-assistant.ps1"
    ],
    "SessionEnd": [
      "powershell -File ~/AppData/Roaming/claude/hooks/session-end-memory-assistant.ps1"
    ]
  }
}
""")
    else:
        print("""
{
  "hooks": {
    "SessionStart": [
      "bash ~/.claude/hooks/session-start-memory-assistant.sh"
    ],
    "SessionEnd": [
      "bash ~/.claude/hooks/session-end-memory-assistant.sh"
    ]
  }
}
""")

    return True

if __name__ == "__main__":
    install_hooks()
