# tests/test_recall_skill.py
from memory_assistant.skills.recall import SearchModeDetector


def test_detect_vector_mode():
    """Test fuzzy query triggers vector mode."""
    detector = SearchModeDetector()
    assert detector.detect_mode("之前说的那个问题") == "vector"
    assert detector.detect_mode("怎么配置API") == "vector"


def test_detect_keyword_mode():
    """Test exact term triggers keyword mode."""
    detector = SearchModeDetector()
    assert detector.detect_mode("TypeScript") == "keyword"
    assert detector.detect_mode("api-key") == "keyword"


def test_detect_hybrid_mode():
    """Test ambiguous query uses hybrid."""
    detector = SearchModeDetector()
    assert detector.detect_mode("前端开发") == "hybrid"


def test_extract_query():
    """Test query extraction from message."""
    from memory_assistant.skills.recall.handler import RecallHandler

    handler = RecallHandler()

    assert handler._extract_query("请搜索：TypeScript") == "TypeScript"
    assert handler._extract_query("找一下：之前说的bug") == "之前说的bug"
    assert handler._extract_query("普通消息") is None
