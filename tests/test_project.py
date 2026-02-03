# tests/test_project.py
import subprocess
import tempfile
from pathlib import Path
from memory_assistant.core.project import ProjectIdentifier


def test_identify_git_project():
    """Test project ID from git remote."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create git repo
        subprocess.run(["git", "init"], cwd=tmppath, capture_output=True, check=True)
        subprocess.run(
            ["git", "config", "remote.origin.url", "https://github.com/user/repo"],
            cwd=tmppath,
            capture_output=True,
            check=True
        )

        identifier = ProjectIdentifier()
        project_id = identifier.identify(tmppath)

        assert project_id is not None
        assert len(project_id) == 8
        assert isinstance(project_id, str)


def test_identify_non_git_project():
    """Test project ID from directory name."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir) / "my-project"
        tmppath.mkdir()

        identifier = ProjectIdentifier()
        project_id = identifier.identify(tmppath)

        assert project_id == "my-project"


def test_get_project_memory_dir():
    """Test project memory directory path."""
    identifier = ProjectIdentifier()
    cwd = Path.cwd()
    memory_dir = identifier.get_project_memory_dir(cwd)

    assert memory_dir == cwd / ".claude-memory"


def test_is_project_dir():
    """Test project directory detection."""
    identifier = ProjectIdentifier()

    # Current directory should be a project (has .git)
    assert identifier.is_project_dir(Path.cwd())
