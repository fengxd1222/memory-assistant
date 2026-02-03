# Memory Assistant Plugin - Architecture Documentation

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Core Components](#core-components)
4. [Skills System](#skills-system)
5. [Hooks Integration](#hooks-integration)
6. [Data Flow](#data-flow)
7. [Cross-Platform Design](#cross-platform-design)
8. [Storage Layer](#storage-layer)
9. [Search Architecture](#search-architecture)
10. [Extension Points](#extension-points)

## Overview

The Memory Assistant Plugin is a modular, cross-platform plugin for Claude Code that provides automatic memory capture and intelligent search capabilities. It uses a skill-based architecture with hooks integration for automatic initialization.

### Design Principles

1. **Zero Configuration**: Works out of the box with sensible defaults
2. **Cross-Platform**: Unified behavior across macOS, Linux, and Windows
3. **Fail-Safe**: Graceful degradation when dependencies are missing
4. **Explicit over Implicit**: Clear data flow and dependencies
5. **Testability**: Each component is independently testable

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Claude Code                            │
├─────────────────────────────────────────────────────────────┤
│  SessionStart Hook → Load Skills → Initialize Plugin        │
│  User Input → Skill Trigger → Memory Operation → Response   │
│  SessionEnd Hook → Cleanup                                  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Memory Assistant Plugin                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Remember   │  │   Recall    │  │  Platform Utilities │ │
│  │   Skill     │  │   Skill     │  │  (platform.py)      │ │
│  └──────┬──────┘  └──────┬──────┘  └─────────────────────┘ │
│         │                │                                  │
│         ▼                ▼                                  │
│  ┌─────────────┐  ┌─────────────┐                          │
│  │ Auto-Save   │  │  Search     │                          │
│  │  Detector   │  │  Handler    │                          │
│  └──────┬──────┘  └──────┬──────┘                          │
│         │                │                                  │
│         └────────┬───────┘                                  │
│                  ▼                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           Storage Abstraction Layer                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      Storage Layer                          │
├─────────────────────────────────────────────────────────────┤
│  Project Memory: .claude-memory/ (CONTEXT.md, PATTERNS.md)  │
│  Global Memory:  ~/.claude/memory-system/ (MEMORY.md, etc)  │
│  Vector Index:   ~/.claude/memory-system/vectors.db         │
└─────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Platform Configuration (`core/platform.py`)

Provides cross-platform utilities for path resolution and platform detection.

**Key Classes:**

```python
class PlatformConfig:
    """Cross-platform configuration utilities."""

    @staticmethod
    def is_windows() -> bool
    @staticmethod
    def is_macos() -> bool
    @staticmethod
    def is_linux() -> bool
    @staticmethod
    def get_claude_dir() -> Path
    @staticmethod
    def get_memory_system_dir() -> Path
    @staticmethod
    def get_script_extension() -> str
    @staticmethod
    def get_python_command() -> str
```

**Design Decisions:**
- Static methods for stateless operation
- Path objects for cross-platform path handling
- Environment variable expansion for Windows paths

### 2. Auto-Save Detector (`core/auto_save.py`)

Detects when user wants to save memory and determines scope/category.

**Key Classes:**

```python
class MemoryScope(Enum):
    AUTO = "auto"
    PROJECT = "project"
    GLOBAL = "global"

class MemoryCategory(Enum):
    KNOWLEDGE = "knowledge"
    PREFERENCE = "preference"
    LESSON = "lesson"
    PATTERN = "pattern"

@dataclass
class MemoryTrigger:
    should_save: bool
    scope: MemoryScope
    category: MemoryCategory
    content: str
    confidence: float

class AutoSaveDetector:
    SAVE_PATTERNS = ["请记住", "记住", "我强调", "重要", "注意"]
    PROJECT_KEYWORDS = ["项目", "当前项目", "前端", "后端", ...]
    PREFERENCE_KEYWORDS = ["我喜欢", "我偏好", "我习惯", ...]

    def should_save(self, message: str) -> bool
    def determine_scope_and_category(self, content: str) -> Tuple[MemoryScope, MemoryCategory]
    def detect(self, message: str) -> Optional[MemoryTrigger]
```

**Detection Logic:**

1. Check for trigger patterns (SAVE_PATTERNS)
2. Extract content after trigger phrase
3. Analyze content for scope keywords
4. Determine category based on keywords
5. Return MemoryTrigger with confidence score

### 3. Memory Saver (`core/auto_save.py`)

Saves memories to appropriate location with fallback handling.

```python
class MemorySaver:
    def __init__(self)
    def save_to_project(self, content: str, category: str) -> bool
    def save_to_global(self, content: str, category: str) -> bool
    def _get_file_name(self, category: str) -> str
    def _fallback_global_save(self, content: str, category: str) -> bool
```

**Save Flow:**

```
Save Request
    │
    ▼
Determine Scope (project/global)
    │
    ├─→ Project: Save to .claude-memory/{CATEGORY}.md
    │
    └─→ Global:
        │
        ├─→ Try memory-system API
        │   └─→ Success: Return
        │   └─→ Failure: Use fallback
        │
        └─→ Fallback: Direct Markdown write
```

### 4. Project Identifier (`core/project.py`)

Identifies projects and manages project memory directories.

```python
class ProjectIdentifier:
    def identify(self, cwd: Path) -> str
    def get_project_memory_dir(self, cwd: Path) -> Path
    def is_project_dir(self, cwd: Path) -> bool
```

**Project Identification Strategy:**

1. Check for `.git` directory
2. If git repo, hash remote origin URL → 8-character ID
3. Otherwise, use directory name (lowercase, hyphenated)
4. Memory directory always: `{project_root}/.claude-memory/`

### 5. Project Memory (`core/project_memory.py`)

Handles project-specific memory operations.

```python
class ProjectMemory:
    def __init__(self)
    def save(self, content: str, category: str) -> None
    def get_context(self) -> Optional[str]
```

**File Mapping:**

| Category | File |
|----------|------|
| knowledge | CONTEXT.md |
| pattern | PATTERNS.md |
| lesson | LESSONS.md |
| preference | PATTERNS.md |

## Skills System

The plugin uses Claude Code's skill system to define behaviors.

### Skill Definition Format

Skills are defined in Markdown files with structured sections:

**Remember Skill** (`skills/remember/SKILL.md`):

```markdown
# Remember Skill

## Trigger Patterns
- "请记住：[内容]"
- "记住：[内容]"
- ...

## Behavior
When triggered:
1. Extract content after trigger phrase
2. Determine if project-related or global
3. Save to appropriate location
4. Confirm with user

## Scope Detection
[Detailed rules for scope detection]

## Example
[Concrete examples]

## Implementation
Use `memory_assistant.skills.remember.handler.RememberHandler`
```

**Recall Skill** (`skills/recall/SKILL.md`):

```markdown
# Recall Skill

## Trigger Patterns
- "请搜索：[关键词]"
- "搜索：[关键词]"
- ...

## Smart Search Mode
[Rules for automatic mode selection]

## Scope
Searches both project and global memories

## Example
[Search examples with expected output]

## Implementation
Use `memory_assistant.skills.recall.handler.RecallHandler`
```

### Skill Handlers

Python modules that implement skill behavior:

```python
# skills/remember/handler.py
class RememberHandler:
    def handle(self, message: str) -> str

# skills/recall/handler.py
class RecallHandler:
    def handle(self, query: str) -> str
```

## Hooks Integration

The plugin uses Claude Code's hooks system for automatic initialization.

### SessionStart Hook

**macOS/Linux** (`hooks/session-start.sh`):

```bash
#!/bin/bash
set -e

# Load project memory if exists
if [ -f ".claude-memory/CONTEXT.md" ]; then
    echo "📚 Project Context:"
    cat ".claude-memory/CONTEXT.md"
fi

# Set environment variables
export MEMORY_SYSTEM_HOME="$HOME/.claude/memory-system"
export MEMORY_ASSISTANT_ENABLED="true"

echo "🧠 Memory Assistant Plugin 已启用"
```

**Windows** (`hooks/session-start.ps1`):

```powershell
# Load project memory if exists
if (Test-Path ".claude-memory\CONTEXT.md") {
    Write-Host "📚 Project Context:"
    Get-Content ".claude-memory\CONTEXT.md"
}

# Set environment variables
$env:MEMORY_SYSTEM_HOME = "$env:APPDATA\claude\memory-system"
$env:MEMORY_ASSISTANT_ENABLED = "true"

Write-Host "🧠 Memory Assistant Plugin 已启用"
```

### SessionEnd Hook

Performs cleanup at session end:

```bash
#!/bin/bash
# Cleanup tasks (placeholder for future use)
echo "🧠 Memory Assistant: Session ended"
```

### Hook Installation

The `hooks/install.py` script:

1. Detects platform (macOS/Linux/Windows)
2. Copies appropriate hook scripts to `.claude/hooks/`
3. Marks scripts as executable (Unix)
4. Provides configuration instructions

```python
def install_hooks(platform: PlatformConfig) -> None:
    """Install hooks for current platform."""
    hooks_dir = platform.get_claude_dir() / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)

    ext = platform.get_script_extension()
    source = Path(__file__).parent / f"session-start.{ext}"
    target = hooks_dir / f"session-start-memory-assistant.{ext}"

    shutil.copy(source, target)

    if not platform.is_windows():
        target.chmod(0o755)
```

## Data Flow

### Memory Save Flow

```
User: "请记住：当前项目使用TypeScript"
    │
    ▼
[Hook Loaded: Remember Skill]
    │
    ▼
[RememberHandler.handle()]
    │
    ├─→ [AutoSaveDetector.detect()]
    │   ├─→ Match trigger: "请记住"
    │   ├─→ Extract content: "当前项目使用TypeScript"
    │   ├─→ Detect scope: "项目" → PROJECT
    │   └─→ Detect category: "TypeScript" → PATTERN
    │
    ├─→ [MemorySaver.save_to_project()]
    │   ├─→ [ProjectIdentifier.get_project_memory_dir()]
    │   ├─→ [ProjectMemory.save()]
    │   │   ├─→ Map category: PATTERN → PATTERNS.md
    │   │   ├─→ Create directory: .claude-memory/
    │   │   ├─→ Append with timestamp
    │   │   └─→ Write file
    │   └─→ Success
    │
    └─→ Response: "✅ 已保存到项目记忆 (PATTERNS.md)"
```

### Memory Search Flow

```
User: "请搜索：前端框架"
    │
    ▼
[Hook Loaded: Recall Skill]
    │
    ▼
[RecallHandler.handle()]
    │
    ├─→ [Analyze Query Type]
    │   ├─→ "之前说的" → Fuzzy → Vector Search
    │   ├─→ "TypeScript" → Exact → Keyword Search
    │   └─→ Default → Hybrid Search
    │
    ├─→ [Execute Search]
    │   ├─→ Project Memories: .claude-memory/*.md
    │   ├─→ Global Memories: ~/.claude/memory-system/global/*.md
    │   └─→ Vector Index: ~/.claude/memory-system/vectors.db
    │
    ├─→ [Rank Results]
    │   ├─→ Calculate similarity scores
    │   ├─→ Deduplicate
    │   └─→ Sort by relevance
    │
    └─→ Response: "🧠 找到 3 条相关记忆：..."
```

## Cross-Platform Design

### Platform Detection Strategy

```python
# platform.py
@staticmethod
def is_windows() -> bool:
    return sys.platform == "win32"

@staticmethod
def is_macos() -> bool:
    return sys.platform == "darwin"

@staticmethod
def is_linux() -> bool:
    return sys.platform.startswith("linux")
```

### Path Resolution

**macOS/Linux:**
- Claude Config: `~/.claude/`
- Memory System: `~/.claude/memory-system/`
- Hooks: `~/.claude/hooks/`

**Windows:**
- Claude Config: `%APPDATA%\claude\` (e.g., `C:\Users\Username\AppData\Roaming\claude\`)
- Memory System: `%APPDATA%\claude\memory-system\`
- Hooks: `%APPDATA%\claude\hooks\`

### Script Extensions

- macOS/Linux: `.sh` (Bash)
- Windows: `.ps1` (PowerShell)

### Python Commands

- macOS/Linux: `python3`
- Windows: `python`

### File Permissions

Unix systems require executable permission for hooks:

```python
if not platform.is_windows():
    target.chmod(0o755)  # rwxr-xr-x
```

## Storage Layer

### Project Memory Structure

```
{project_root}/.claude-memory/
├── CONTEXT.md      # Project context and background
├── PATTERNS.md     # Code patterns and technical decisions
└── LESSONS.md      # Lessons learned
```

**File Format:**

```markdown
# PATTERNS

## 2025-01-15 14:30

Frontend built with TypeScript and React.

## 2025-01-16 09:15

Backend uses FastAPI with PostgreSQL.
```

### Global Memory Structure

```
~/.claude/memory-system/
├── global/
│   ├── MEMORY.md         # General knowledge
│   ├── PREFERENCES.md    # User preferences
│   ├── LESSONS.md        # Lessons learned
│   └── PATTERNS.md       # Code patterns
└── vectors.db           # Vector search index
```

### Vector Database

Uses SQLite with vector embeddings:

```sql
-- Schema (simplified)
CREATE TABLE memories (
    id TEXT PRIMARY KEY,
    content TEXT,
    category TEXT,
    file_path TEXT,
    tags TEXT,
    embedding BLOB,
    created_at TIMESTAMP
);

CREATE INDEX idx_embeddings ON memories USING ivfflat(embedding);
```

**Vector Search:**
- Embeddings: 384-dimensional (sentence-transformers/all-MiniLM-L6-v2)
- Similarity: Cosine distance
- Index: IVFFlat for approximate nearest neighbor

## Search Architecture

### Search Mode Selection

```python
def detect_search_mode(query: str) -> SearchMode:
    """Automatically determine search mode from query."""

    # Fuzzy indicators → Vector Search
    fuzzy_patterns = ["之前", "那个", "类似", "关于", "怎么", "为什么"]
    if any(p in query for p in fuzzy_patterns):
        return SearchMode.VECTOR

    # Exact term → Keyword Search
    if len(query.split()) == 1 and query.isalnum():
        return SearchMode.KEYWORD

    # Default → Hybrid
    return SearchMode.HYBRID
```

### Search Modes

**Vector Search:**
```python
results = vector_store.search(
    query_embedding=embed(query),
    top_k=5,
    threshold=0.7
)
```

**Keyword Search:**
```python
results = keyword_store.search(
    query=query,
    fields=["content", "tags"],
    match_type="exact"
)
```

**Hybrid Search:**
```python
vector_results = vector_store.search(query, top_k=10)
keyword_results = keyword_store.search(query, top_k=10)
results = merge_and_rerank(vector_results, keyword_results)
```

### Result Ranking

```python
def rank_results(results: List[SearchResult]) -> List[SearchResult]:
    """Rank and deduplicate results."""
    # 1. Deduplicate by content hash
    # 2. Sort by combined score
    # 3. Boost recent memories
    # 4. Boost project-specific memories
    return sorted(results, key=score_function, reverse=True)
```

## Extension Points

### Adding New Trigger Patterns

Edit `core/auto_save.py`:

```python
class AutoSaveDetector:
    SAVE_PATTERNS = [
        "请记住", "记住", "我强调", "重要", "注意",
        "新增触发词",  # Add new trigger
    ]
```

### Adding New Categories

```python
class MemoryCategory(Enum):
    KNOWLEDGE = "knowledge"
    PREFERENCE = "preference"
    LESSON = "lesson"
    PATTERN = "pattern"
    CUSTOM = "custom"  # Add new category
```

### Custom Scope Detection

```python
def determine_scope_and_category(self, content: str):
    # Add custom logic
    if "企业关键词" in content:
        return MemoryScope.ENTERPRISE, MemoryCategory.CUSTOM
    # ... existing logic
```

### Platform-Specific Behavior

```python
# In platform.py
@staticmethod
def get_custom_path() -> Path:
    if PlatformConfig.is_windows():
        return Path("C:/Custom/Path")
    else:
        return Path("/custom/path")
```

### Custom Search Modes

Extend in `skills/recall/handler.py`:

```python
class CustomSearchMode(SearchMode):
    def search(self, query: str) -> List[SearchResult]:
        # Custom search logic
        pass
```

## Testing Strategy

### Unit Tests

- Platform detection: `tests/test_platform.py`
- Auto-save detection: `tests/test_auto_save.py`
- Project identification: `tests/test_project.py`

### Integration Tests

- Hook execution: `tests/test_hooks.py`
- End-to-end save: `tests/test_save_flow.py`
- End-to-end search: `tests/test_search_flow.py`

### Cross-Platform Tests

```python
@pytest.mark.parametrize("platform", ["darwin", "linux", "win32"])
def test_cross_platform_save(platform):
    # Test save works on all platforms
    pass
```

## Performance Considerations

1. **Lazy Loading**: Skills only load when triggered
2. **Async Operations**: File I/O doesn't block main thread
3. **Caching**: Vector embeddings cached for repeated queries
4. **Indexing**: Incremental updates to vector index

## Security Considerations

1. **Path Traversal Protection**: All paths resolved using `pathlib.Path`
2. **Input Sanitization**: Content sanitized before writing to files
3. **Permission Checks**: Verify write access before operations
4. **Fallback Mode**: Graceful degradation on permission errors

## Future Enhancements

1. **Sync Support**: Cloud sync for global memories
2. **Encryption**: Encrypt sensitive memories
3. **Collaboration**: Share project memories with team
4. **Analytics**: Memory usage statistics
5. **AI Enhancement**: LLM-powered memory summarization

## API Reference

### Public API

```python
# Auto-save detection
from memory_assistant.core.auto_save import AutoSaveDetector

detector = AutoSaveDetector()
trigger = detector.detect("请记住：important info")

# Memory saving
from memory_assistant.core.auto_save import MemorySaver

saver = MemorySaver()
saver.save_to_project("content", "pattern")

# Project identification
from memory_assistant.core.project import ProjectIdentifier

identifier = ProjectIdentifier()
project_id = identifier.identify(Path.cwd())
memory_dir = identifier.get_project_memory_dir(Path.cwd())

# Platform utilities
from memory_assistant.core.platform import PlatformConfig

platform = PlatformConfig()
claude_dir = platform.get_claude_dir()
```

### Internal API

```python
# Project memory operations
from memory_assistant.core.project_memory import ProjectMemory

project_mem = ProjectMemory()
project_mem.save("content", "knowledge")
context = project_mem.get_context()
```

## Contributing

See project README for contribution guidelines.

## License

MIT License - See LICENSE file for details.
