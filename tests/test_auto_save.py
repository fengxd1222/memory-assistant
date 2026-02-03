# tests/test_auto_save.py
from memory_assistant.core.auto_save import (
    AutoSaveDetector, MemoryScope,
    MemoryCategory
)


def test_detect_remember_pattern():
    """Test detection of '请记住' pattern."""
    detector = AutoSaveDetector()
    assert detector.should_save("请记住：我喜欢用Python开发")
    assert detector.should_save("记住这个配置很重要")
    assert not detector.should_save("帮我写一个函数")
    assert not detector.should_save("这是什么意思？")


def test_detect_emphasis_pattern():
    """Test detection of emphasis patterns."""
    detector = AutoSaveDetector()
    assert detector.should_save("我强调一下：这部分很关键")
    assert detector.should_save("注意：这个bug很隐蔽")
    assert detector.should_save("重要：API密钥不要泄露")


def test_determine_scope():
    """Test scope determination (project vs global)."""
    detector = AutoSaveDetector()
    scope, _ = detector.determine_scope_and_category("当前项目使用TypeScript开发前端")
    assert scope == MemoryScope.PROJECT
    scope, _ = detector.determine_scope_and_category("我喜欢用dark mode主题")
    assert scope == MemoryScope.GLOBAL


def test_determine_category():
    """Test category determination."""
    detector = AutoSaveDetector()
    _, category = detector.determine_scope_and_category("我喜欢用dark mode主题")
    assert category == MemoryCategory.PREFERENCE

    _, category = detector.determine_scope_and_category("当前项目使用TypeScript开发前端")
    assert category == MemoryCategory.PATTERN

    _, category = detector.determine_scope_and_category("记住这个知识")
    assert category == MemoryCategory.KNOWLEDGE


def test_detect_memory_trigger():
    """Test full detection of memory trigger."""
    detector = AutoSaveDetector()
    trigger = detector.detect("请记住：我喜欢用Python开发")

    assert trigger is not None
    assert trigger.should_save
    assert trigger.scope == MemoryScope.GLOBAL
    assert trigger.category == MemoryCategory.PREFERENCE
    assert "我喜欢用Python开发" in trigger.content
    assert trigger.confidence == 0.9


def test_detect_no_trigger():
    """Test detection when no trigger present."""
    detector = AutoSaveDetector()
    trigger = detector.detect("帮我写一个函数")

    assert trigger is None


def test_detect_project_memory():
    """Test detection of project-specific memory."""
    detector = AutoSaveDetector()
    trigger = detector.detect("记住：项目使用React作为前端框架")

    assert trigger is not None
    assert trigger.scope == MemoryScope.PROJECT
    assert trigger.category == MemoryCategory.PATTERN
    assert "项目使用React作为前端框架" in trigger.content


def test_multiple_patterns():
    """Test that multiple save patterns are detected."""
    detector = AutoSaveDetector()

    patterns = [
        "请记住这个配置",
        "记住这个设置",
        "我强调一下重要",
        "注意这个细节",
        "重要信息需要保存"
    ]

    for pattern in patterns:
        assert detector.should_save(pattern), f"Failed to detect: {pattern}"
