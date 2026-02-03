# tests/test_remember_skill.py
from memory_assistant.skills.remember import check_and_remember


def test_remember_project_memory():
    """Test saving project memory."""
    result = check_and_remember("请记住：当前项目使用TypeScript开发前端")
    assert result is not None
    assert "已保存到项目记忆" in result


def test_remember_global_preference():
    """Test saving global preference."""
    result = check_and_remember("记住：我喜欢用dark mode主题")
    assert result is not None
    assert "已保存到全局" in result or "偏好" in result


def test_no_trigger():
    """Test non-trigger message."""
    result = check_and_remember("帮我写一个函数")
    assert result is None
