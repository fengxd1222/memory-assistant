#!/usr/bin/env python3
"""
Smart installer for Memory Assistant Plugin.
One-click installation with automatic configuration.
"""
import sys
import shutil
from pathlib import Path


def main():
    """Main installation routine."""
    print("=" * 60)
    print("🧠 Memory Assistant Plugin - Smart Installer")
    print("=" * 60)
    print()

    try:
        # Import after adding to path
        sys.path.insert(0, str(Path(__file__).parent))
        try:
            from memory_assistant.core.installer import Installer
            from memory_assistant.core.platform import PlatformConfig
        except ImportError:
            from core.installer import Installer
            from core.platform import PlatformConfig

        platform = PlatformConfig()
        installer = Installer()

        # Step 1: Detect platform
        print("📍 Step 1: 检测平台")
        if platform.is_windows():
            print("   平台: Windows")
        elif platform.is_macos():
            print("   平台: macOS")
        elif platform.is_linux():
            print("   平台: Linux")
        print()

        # Step 2: Verify MCP server
        print("📍 Step 2: 验证 MCP Server")
        if not installer.verify_mcp_server():
            print()
            print("⚠️  请先安装 MCP server，然后重新运行此脚本")
            sys.exit(1)
        print()

        # Step 3: Copy plugin files
        print("📍 Step 3: 安装 Plugin 文件")
        current_dir = Path(__file__).parent
        plugin_dir = installer.plugin_dir

        if plugin_dir.exists():
            print(f"   删除旧版本: {plugin_dir}")
            shutil.rmtree(plugin_dir)

        plugin_dir.parent.mkdir(parents=True, exist_ok=True)
        print(f"   复制文件到: {plugin_dir}")
        shutil.copytree(current_dir, plugin_dir)
        print("   ✅ Plugin 文件已安装")
        print()

        # Step 4: Create plugin manifest
        print("📍 Step 4: 创建 Plugin Manifest")
        installer.create_plugin_manifest()
        print()

        # Step 5: Inject CLAUDE.md instructions
        print("📍 Step 5: 注入 CLAUDE.md 指令")
        installer.inject_claude_md_instructions()
        print()

        # Step 6: Configure settings.json
        print("📍 Step 6: 配置 settings.json")
        installer.configure_settings_json()
        print()

        # Step 7: Verify installation
        print("📍 Step 7: 验证安装")
        checks = installer.verify_installation()
        all_passed = True
        for check, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"   {status} {check}")
            if not passed:
                all_passed = False
        print()

        if not all_passed:
            print("⚠️  部分检查未通过，但安装可能仍然可用")
            print()

        # Success message
        print("=" * 60)
        print("✅ 安装完成！")
        print("=" * 60)
        print()
        print("📝 下一步:")
        print("   1. 重启 Claude Code")
        print("   2. 测试自动触发:")
        print("      - 说: '请记住：我喜欢用 Python 开发'")
        print("      - 说: '请搜索：Python'")
        print()
        print("💡 提示:")
        print("   - 项目相关记忆保存到: .claude-memory/")
        print("   - 全局记忆保存到: ~/.claude/memory-system/global/")
        print("   - 查看配置: ~/.claude/settings.json")
        print("   - 查看指令: ~/.claude/CLAUDE.md")
        print()

        sys.exit(0)

    except KeyboardInterrupt:
        print()
        print("⚠️  安装已取消")
        sys.exit(130)

    except Exception as e:
        print()
        print(f"❌ 安装失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
