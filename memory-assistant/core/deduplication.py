"""
Memory deduplication module.

Provides functionality to detect and remove duplicate memory entries.
"""
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
from difflib import SequenceMatcher
import re


@dataclass
class MemoryEntry:
    """Memory entry with metadata."""
    content: str
    timestamp: str
    line_start: int
    line_end: int
    file_path: Path


@dataclass
class DuplicateGroup:
    """Group of duplicate entries."""
    entries: List[MemoryEntry]
    similarity: float
    recommended_action: str  # "keep_latest", "merge", "manual"


class MemoryDeduplicator:
    """Deduplicate memory entries."""

    def __init__(self, similarity_threshold: float = 0.9):
        """Initialize deduplicator.

        Args:
            similarity_threshold: Minimum similarity (0-1) to consider as duplicate
        """
        self.threshold = similarity_threshold

    def parse_memory_file(self, file_path: Path) -> List[MemoryEntry]:
        """Parse memory file into entries.

        Args:
            file_path: Path to memory markdown file

        Returns:
            List of memory entries
        """
        entries = []

        if not file_path.exists():
            return entries

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_entry = None
        content_lines = []

        for i, line in enumerate(lines):
            # Detect timestamp header: ## 2026-02-03 22:38
            if line.startswith('## ') and self._is_timestamp(line.strip()):
                # Save previous entry
                if current_entry:
                    current_entry.content = ''.join(content_lines).strip()
                    current_entry.line_end = i - 1
                    entries.append(current_entry)

                # Start new entry
                timestamp = line.strip('# \n')
                current_entry = MemoryEntry(
                    content='',
                    timestamp=timestamp,
                    line_start=i,
                    line_end=i,
                    file_path=file_path
                )
                content_lines = []
            elif current_entry is not None:
                # Accumulate content lines
                content_lines.append(line)

        # Save last entry
        if current_entry:
            current_entry.content = ''.join(content_lines).strip()
            current_entry.line_end = len(lines) - 1
            entries.append(current_entry)

        return entries

    def find_duplicates(
        self,
        entries: List[MemoryEntry]
    ) -> List[DuplicateGroup]:
        """Find duplicate groups.

        Args:
            entries: List of memory entries

        Returns:
            List of duplicate groups
        """
        duplicates = []
        processed = set()

        for i, entry1 in enumerate(entries):
            if i in processed:
                continue

            group = [entry1]
            max_similarity = 0.0

            for j, entry2 in enumerate(entries[i+1:], i+1):
                if j in processed:
                    continue

                similarity = self._calculate_similarity(
                    entry1.content,
                    entry2.content
                )

                if similarity >= self.threshold:
                    group.append(entry2)
                    processed.add(j)
                    max_similarity = max(max_similarity, similarity)

            if len(group) > 1:
                # Determine recommended action
                if all(self._calculate_similarity(group[0].content, e.content) >= 0.99
                       for e in group[1:]):
                    action = "keep_latest"
                elif max_similarity >= 0.95:
                    action = "merge"
                else:
                    action = "manual"

                duplicates.append(DuplicateGroup(
                    entries=group,
                    similarity=max_similarity,
                    recommended_action=action
                ))
                processed.add(i)

        return duplicates

    def remove_duplicates(
        self,
        file_path: Path,
        groups: List[DuplicateGroup],
        keep_strategy: str = "latest"  # "latest", "oldest", "longest"
    ) -> int:
        """Remove duplicate entries from file.

        Args:
            file_path: Path to memory file
            groups: List of duplicate groups to remove
            keep_strategy: Strategy for choosing which entry to keep

        Returns:
            Number of entries removed
        """
        # Read all lines
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Collect line ranges to remove
        lines_to_remove = set()
        entries_removed = 0

        for group in groups:
            # Sort by timestamp
            sorted_entries = sorted(
                group.entries,
                key=lambda e: e.timestamp
            )

            # Choose which entry to keep
            if keep_strategy == "latest":
                keep = sorted_entries[-1]
            elif keep_strategy == "oldest":
                keep = sorted_entries[0]
            else:  # longest
                keep = max(sorted_entries, key=lambda e: len(e.content))

            # Mark others for removal
            for entry in group.entries:
                if entry != keep:
                    # Remove entry (timestamp line + content lines)
                    lines_to_remove.update(range(entry.line_start, entry.line_end + 1))
                    entries_removed += 1

        # Write back without removed lines
        new_lines = [
            line for i, line in enumerate(lines)
            if i not in lines_to_remove
        ]

        # Remove excessive blank lines
        cleaned_lines = self._clean_blank_lines(new_lines)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(cleaned_lines)

        return entries_removed

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity ratio between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity ratio (0-1)
        """
        return SequenceMatcher(
            None,
            text1.strip().lower(),
            text2.strip().lower()
        ).ratio()

    def _is_timestamp(self, line: str) -> bool:
        """Check if line is a timestamp header.

        Args:
            line: Line to check

        Returns:
            True if line is a timestamp header
        """
        pattern = r'## \d{4}-\d{2}-\d{2} \d{2}:\d{2}'
        return bool(re.match(pattern, line))

    def _clean_blank_lines(self, lines: List[str]) -> List[str]:
        """Remove excessive blank lines.

        Args:
            lines: List of lines

        Returns:
            Cleaned list of lines
        """
        cleaned = []
        blank_count = 0

        for line in lines:
            if line.strip() == '':
                blank_count += 1
                if blank_count <= 2:  # Keep max 2 consecutive blank lines
                    cleaned.append(line)
            else:
                blank_count = 0
                cleaned.append(line)

        return cleaned

    def is_exact_duplicate(self, content: str, existing_content: str) -> bool:
        """Check if content is an exact duplicate of existing content.

        Args:
            content: New content to check
            existing_content: Existing file content

        Returns:
            True if exact duplicate exists
        """
        normalized_content = content.strip().lower()

        # Extract all entries from existing content
        entries = re.split(r'\n## \d{4}-\d{2}-\d{2} \d{2}:\d{2}\n', existing_content)

        for entry in entries:
            entry_content = entry.strip().lower()
            if normalized_content == entry_content:
                return True

        return False
