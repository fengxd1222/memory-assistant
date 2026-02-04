"""
Memory cleanup commands.

Provides commands to clean up duplicate memories.
"""
from pathlib import Path
from typing import Dict, List
import sys


def cleanup_memories(
    scope: str = "all",  # "all", "project", "global"
    interactive: bool = True,
    threshold: float = 0.9,
    keep_strategy: str = "latest"
) -> Dict[str, int]:
    """Clean up duplicate memories.

    Args:
        scope: Scope to clean ("all", "project", "global")
        interactive: Whether to ask for confirmation
        threshold: Similarity threshold (0-1)
        keep_strategy: Strategy for keeping entries ("latest", "oldest", "longest")

    Returns:
        Dictionary with cleanup statistics
    """
    try:
        from memory_assistant.core.deduplication import MemoryDeduplicator
    except ImportError:
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from core.deduplication import MemoryDeduplicator

    deduplicator = MemoryDeduplicator(threshold)
    results = {
        'files_processed': 0,
        'duplicates_found': 0,
        'entries_removed': 0,
        'files_cleaned': []
    }

    # Collect files to process
    files_to_process = []

    if scope in ["all", "project"]:
        project_dir = Path.cwd() / ".claude-memory"
        if project_dir.exists():
            files_to_process.extend(project_dir.glob("*.md"))

    if scope in ["all", "global"]:
        try:
            from memory_assistant.core.platform import PlatformConfig
        except ImportError:
            from core.platform import PlatformConfig

        global_dir = PlatformConfig.get_memory_system_dir() / "global"
        if global_dir.exists():
            files_to_process.extend(global_dir.glob("*.md"))

    if not files_to_process:
        print("📭 未找到记忆文件")
        return results

    print(f"🔍 扫描记忆文件...")
    print(f"   范围: {scope}")
    print(f"   文件数: {len(files_to_process)}")
    print()

    # Process each file
    all_duplicates = []

    for file_path in files_to_process:
        entries = deduplicator.parse_memory_file(file_path)
        duplicates = deduplicator.find_duplicates(entries)

        if duplicates:
            all_duplicates.append((file_path, duplicates))
            results['files_processed'] += 1
            results['duplicates_found'] += len(duplicates)

    if not all_duplicates:
        print("✅ 未发现重复记忆")
        return results

    # Display duplicates
    print(f"📊 发现 {results['duplicates_found']} 组重复记忆：")
    print()

    for file_path, duplicates in all_duplicates:
        print(f"📁 {file_path.name}")
        print(f"   发现 {len(duplicates)} 组重复\n")

        for i, group in enumerate(duplicates, 1):
            print(f"   {i}. 相似度: {group.similarity:.0%} ({group.recommended_action})")

            for entry in group.entries:
                content_preview = entry.content.strip()[:60]
                if len(entry.content) > 60:
                    content_preview += "..."
                print(f"      ├─ [{entry.timestamp}] {content_preview}")

            # Show recommendation
            if group.recommended_action == "keep_latest":
                print(f"      └─ 建议: 保留最新的一条，删除 {len(group.entries)-1} 条旧记录")
            elif group.recommended_action == "merge":
                print(f"      └─ 建议: 合并为一条")
            else:
                print(f"      └─ 建议: 手动确认")
            print()

    # Ask for confirmation
    if interactive:
        print("清理选项:")
        print("  [1] 全部清理")
        print("  [2] 取消")
        print()

        try:
            choice = input("请选择 [1-2]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n❌ 已取消")
            return results

        if choice != "1":
            print("❌ 已取消")
            return results

    # Clean up duplicates
    print()
    print("🧹 清理中...")
    print()

    for file_path, duplicates in all_duplicates:
        removed = deduplicator.remove_duplicates(
            file_path,
            duplicates,
            keep_strategy
        )
        results['entries_removed'] += removed
        results['files_cleaned'].append(str(file_path))
        print(f"   ✅ {file_path.name}: 删除 {removed} 条重复记忆")

    print()
    print("=" * 60)
    print("✅ 清理完成！")
    print("=" * 60)
    print()
    print(f"📊 统计:")
    print(f"   处理文件: {results['files_processed']} 个")
    print(f"   发现重复: {results['duplicates_found']} 组")
    print(f"   删除条目: {results['entries_removed']} 条")
    print()

    return results


def cleanup_project_memories(interactive: bool = True) -> Dict[str, int]:
    """Clean up project memories only.

    Args:
        interactive: Whether to ask for confirmation

    Returns:
        Cleanup statistics
    """
    return cleanup_memories(scope="project", interactive=interactive)


def cleanup_global_memories(interactive: bool = True) -> Dict[str, int]:
    """Clean up global memories only.

    Args:
        interactive: Whether to ask for confirmation

    Returns:
        Cleanup statistics
    """
    return cleanup_memories(scope="global", interactive=interactive)


if __name__ == "__main__":
    # Command-line interface
    import argparse

    parser = argparse.ArgumentParser(description="Clean up duplicate memories")
    parser.add_argument(
        "--scope",
        choices=["all", "project", "global"],
        default="all",
        help="Scope to clean"
    )
    parser.add_argument(
        "--no-interactive",
        action="store_true",
        help="Skip confirmation prompts"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.9,
        help="Similarity threshold (0-1)"
    )
    parser.add_argument(
        "--keep",
        choices=["latest", "oldest", "longest"],
        default="latest",
        help="Strategy for keeping entries"
    )

    args = parser.parse_args()

    cleanup_memories(
        scope=args.scope,
        interactive=not args.no_interactive,
        threshold=args.threshold,
        keep_strategy=args.keep
    )
