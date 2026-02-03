# memory_assistant/skills/recall/handler.py
import asyncio
import logging
import re
from typing import Dict, List, Optional

from memory_assistant.core.platform import PlatformConfig

logger = logging.getLogger(__name__)


class SearchModeDetector:
    """Detect appropriate search mode from query."""

    # Patterns indicating semantic/vector search
    FUZZY_PATTERNS = [
        r"那个.+",
        r"之前.+",
        r"类似的",
        r"相关的",
        r"怎么.+",  # how to
        r"为什么.+",  # why
        r"有说过",
    ]

    # Patterns indicating exact keyword search
    EXACT_PATTERNS = [
        r"^[A-Z][a-z]+([A-Z][a-z]+)*$",  # TypeScript, Python, CamelCase
        r"^[a-z-]+$",  # api-key, config
        r"\.py$", r"\.ts$",  # file extensions
    ]

    def detect_mode(self, query: str) -> str:
        """Detect search mode from query.

        Args:
            query: Search query string

        Returns:
            "vector", "keyword", or "hybrid"
        """
        # Check for fuzzy patterns
        for pattern in self.FUZZY_PATTERNS:
            if re.search(pattern, query):
                return "vector"

        # Check for exact patterns
        for pattern in self.EXACT_PATTERNS:
            if re.search(pattern, query):
                return "keyword"

        # Default to hybrid
        return "hybrid"


class RecallHandler:
    """Handle recall/search triggers."""

    # Class variable to track if sys.path has been modified
    _path_configured = False

    def __init__(self):
        self.mode_detector = SearchModeDetector()
        self.platform = PlatformConfig()
        self.memory_dir = self.platform.get_memory_system_dir()

    def handle(self, message: str) -> Optional[str]:
        """Handle search trigger.

        Args:
            message: User message to process

        Returns:
            Search results or None if not a trigger.
        """
        # Extract query
        query = self._extract_query(message)
        if not query:
            return None

        # Detect search mode
        mode = self.mode_detector.detect_mode(query)
        logger.debug(f"Detected search mode: {mode} for query: {query}")

        # Perform search
        try:
            results = self._search(query, mode)
            return self._format_results(results, mode)
        except Exception as e:
            logger.error(f"Search failed for query '{query}': {e}", exc_info=True)
            # Graceful degradation if memory-system not available
            return f"⚠️ 搜索暂时不可用: {e}"

    def _extract_query(self, message: str) -> Optional[str]:
        """Extract search query from message.

        Args:
            message: User message

        Returns:
            Extracted query or None if not a trigger
        """
        # Trigger phrases
        triggers = ["请搜索：", "搜索：", "找一下：", "我记得有说过：", "找找"]

        for trigger in triggers:
            if trigger in message:
                return message.replace(trigger, "").strip()

        return None

    def _search(self, query: str, mode: str) -> List[Dict]:
        """Perform search using existing search module.

        Args:
            query: Search query
            mode: Search mode (vector/keyword/hybrid)

        Returns:
            List of search results
        """
        import sys

        # Only add path once (class-level caching)
        if not RecallHandler._path_configured:
            sys.path.insert(0, str(self.memory_dir))
            RecallHandler._path_configured = True
            logger.debug(f"Added memory-system to sys.path: {self.memory_dir}")

        try:
            from core.search import MemorySearch

            searcher = MemorySearch()

            if mode == "vector":
                results = asyncio.run(searcher.vector_search(query, limit=5))
            elif mode == "keyword":
                results = searcher.keyword_search(query, limit=5)
            else:  # hybrid
                results = asyncio.run(searcher.hybrid_search(query, limit=5))

            logger.info(f"Search completed: mode={mode}, results={len(results)}")
            return results
        except ImportError as e:
            logger.warning(f"Memory-system not available: {e}")
            # Memory-system not available, return empty
            return []
        except Exception as e:
            logger.error(f"Search execution failed: {e}", exc_info=True)
            return []

    def _format_results(self, results: List[Dict], mode: str) -> str:
        """Format search results for display.

        Args:
            results: List of search results
            mode: Search mode used

        Returns:
            Formatted results string
        """
        if not results:
            return "📭 未找到相关记忆"

        mode_emoji = {"keyword": "🔍", "vector": "🧠", "hybrid": "🔀"}
        output = f"{mode_emoji.get(mode, '')} 找到 {len(results)} 条相关记忆：\n\n"

        for i, result in enumerate(results, 1):
            title = result.get('title', 'N/A')
            content = result.get('content', '')
            similarity = result.get('similarity', '')

            output += f"{i}. **{title}**"
            if similarity:
                output += f" (相似度: {similarity})"
            output += f"\n   {content[:150]}"
            if len(content) > 150:
                output += "..."
            if result.get('source'):
                output += f"\n   来源: {result['source']}"
            output += "\n\n"

        return output


def check_and_recall(message: str) -> Optional[str]:
    """Convenience function to check and recall.

    Args:
        message: User message to process

    Returns:
        Search results or None if not a trigger.
    """
    handler = RecallHandler()
    return handler.handle(message)
