# Claude Code Memory System - Phase 2: MCP 服务器

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**目标:** 实现 MCP 服务器，提供交互式记忆操作工具（搜索、记录、删除、列出）。

**架构:** MCP 服务器通过 STDIO 协议与 Claude Code 通信，提供记忆操作的工具接口。核心搜索模块先实现关键词搜索，为 Phase 4 的向量搜索做准备。

**技术栈:** Python MCP SDK, JSON-RPC, 关键词搜索

---

## MCP 服务器框架

### Task 1: MCP 服务器基础

**文件:**
- Create: `server.py`
- Test: `tests/test_server.py`

**Step 1: 写测试**

```python
# tests/test_server.py
import pytest
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@pytest.mark.asyncio
async def test_server_starts():
    """测试服务器启动"""
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 初始化连接
            await session.initialize()
            # 列出可用工具
            tools = await session.list_tools()
            assert tools is not None

@pytest.mark.asyncio
async def test_tools_available():
    """测试工具可用"""
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()

            tool_names = [t.name for t in tools.tools]
            assert "memory_recall" in tool_names
            assert "memory_remember" in tool_names
            assert "memory_forget" in tool_names
            assert "memory_list" in tool_names
```

**Step 2: 运行测试**

```bash
pytest tests/test_server.py -v
# Expected: FAIL
```

**Step 3: 实现 MCP 服务器**

```python
# server.py
#!/usr/bin/env python3
"""
Claude Code Memory System - MCP Server

提供记忆操作的 MCP 工具接口。
"""
import asyncio
import json
import sys
from pathlib import Path
from datetime import date
from typing import Any, Optional
from dataclasses import asdict

# MCP imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# 本地模块
sys.path.insert(0, str(Path(__file__).parent))
from core.storage import MemoryStorage, Memory
from core.project import ProjectIdentifier
from core.config import get_config
from utils.logger import setup_logger, get_logger

# 设置日志
setup_logger()
logger = get_logger("server")

# 创建 MCP 服务器
app = Server("memory-system")
storage = MemoryStorage()
config = get_config()

# 工具定义
TOOLS = [
    Tool(
        name="memory_recall",
        description="搜索记忆内容。支持关键词搜索和按类别过滤。",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "搜索关键词"
                },
                "limit": {
                    "type": "number",
                    "description": "返回结果数量限制",
                    "default": 5
                },
                "scope": {
                    "type": "string",
                    "enum": ["all", "global", "project"],
                    "description": "搜索范围",
                    "default": "all"
                },
                "category": {
                    "type": "string",
                    "enum": ["knowledge", "daily", "preference", "lesson", "pattern"],
                    "description": "记忆类别"
                }
            },
            "required": ["query"]
        }
    ),
    Tool(
        name="memory_remember",
        description="手动记录一条新的记忆。",
        inputSchema={
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "记忆内容"
                },
                "category": {
                    "type": "string",
                    "enum": ["knowledge", "preference", "lesson"],
                    "description": "记忆类别"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "标签"
                },
                "project": {
                    "type": "boolean",
                    "description": "是否为项目记忆",
                    "default": false
                }
            },
            "required": ["content", "category"]
        }
    ),
    Tool(
        name="memory_forget",
        description="删除指定的记忆。",
        inputSchema={
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "记忆 ID"
                }
            },
            "required": ["id"]
        }
    ),
    Tool(
        name="memory_list",
        description="列出记忆内容。",
        inputSchema={
            "type": "object",
            "properties": {
                "scope": {
                    "type": "string",
                    "enum": ["all", "global", "project"],
                    "description": "列出范围",
                    "default": "all"
                },
                "category": {
                    "type": "string",
                    "description": "过滤类别"
                }
            }
        }
    )
]

@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出可用工具"""
    return TOOLS

@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """处理工具调用"""
    try:
        if name == "memory_recall":
            return await handle_recall(arguments)
        elif name == "memory_remember":
            return await handle_remember(arguments)
        elif name == "memory_forget":
            return await handle_forget(arguments)
        elif name == "memory_list":
            return await handle_list(arguments)
        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]
    except Exception as e:
        logger.error(f"Tool error: {e}")
        return [TextContent(type="text", text=f"错误: {str(e)}")]

async def handle_recall(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆搜索"""
    query = arguments.get("query", "")
    limit = arguments.get("limit", 5)
    scope = arguments.get("scope", "all")
    category = arguments.get("category")

    logger.info(f"Recall: query={query}, scope={scope}, category={category}")

    # 关键词搜索（Phase 2）
    results = await keyword_search(query, limit, scope, category)

    if not results:
        return [TextContent(type="text", text=f"未找到与 '{query}' 相关的记忆。")]

    output = f"找到 {len(results)} 条相关记忆：\n\n"
    for i, result in enumerate(results, 1):
        output += f"{i}. **{result.get('title', 'N/A')}**\n"
        output += f"   {result.get('content', '')}\n"
        if result.get('source'):
            output += f"   来源: {result['source']}\n"
        output += "\n"

    return [TextContent(type="text", text=output)]

async def handle_remember(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆记录"""
    content = arguments.get("content", "")
    category = arguments.get("category", "knowledge")
    tags = arguments.get("tags", [])
    is_project = arguments.get("project", False)

    if not content:
        return [TextContent(type="text", text="错误: 记忆内容不能为空")]

    # 创建记忆对象
    import uuid
    memory = Memory(
        id=str(uuid.uuid4())[:8],
        content=content,
        category=category,
        file_path=_get_file_name(category),
        tags=tags
    )

    # 存储记忆
    if is_project:
        # 项目记忆（TODO: 需要 context，暂时跳过）
        return [TextContent(type="text", text="项目记忆功能待完善")]
    else:
        storage.write_memory(memory)

    logger.info(f"Remembered: {memory.id}")
    return [TextContent(type="text", text=f"已记录记忆 (ID: {memory.id})")]

async def handle_forget(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆删除"""
    memory_id = arguments.get("id", "")

    if not memory_id:
        return [TextContent(type="text", text="错误: 需要提供记忆 ID")]

    # TODO: 实现删除功能
    logger.info(f"Forget: {memory_id}")
    return [TextContent(type="text", text=f"删除功能待完善 (ID: {memory_id})")]

async def handle_list(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆列表"""
    scope = arguments.get("scope", "all")
    category = arguments.get("category")

    logger.info(f"List: scope={scope}, category={category}")

    # TODO: 实现列表功能
    return [TextContent(type="text", text="列表功能待完善")]

async def keyword_search(query: str, limit: int, scope: str, category: Optional[str]) -> list[dict]:
    """关键词搜索"""
    results = []
    query_lower = query.lower()

    # 搜索每日笔记
    if scope in ["all", "global"]:
        daily_content = storage.read_daily_note()
        if query_lower in daily_content.lower():
            # 提取相关段落
            for line in daily_content.split("\n"):
                if query_lower in line.lower() and len(results) < limit:
                    results.append({
                        "title": "今日笔记",
                        "content": line.strip(),
                        "source": "daily"
                    })

    # 搜索记忆文件
    if category or scope in ["all", "global"]:
        categories = [category] if category else ["MEMORY", "PREFERENCES", "LESSONS"]
        for cat in categories:
            content = storage.read_memory_file(cat)
            if query_lower in content.lower():
                lines = content.split("\n")
                for i, line in enumerate(lines):
                    if query_lower in line.lower() and len(results) < limit:
                        # 包含上下文
                        context = "\n".join(lines[max(0, i-1):min(len(lines), i+2)])
                        results.append({
                            "title": cat,
                            "content": context.strip(),
                            "source": cat.lower()
                        })

    return results[:limit]

def _get_file_name(category: str) -> str:
    """获取类别对应的文件名"""
    mapping = {
        "knowledge": "MEMORY.md",
        "preference": "PREFERENCES.md",
        "lesson": "LESSONS.md"
    }
    return mapping.get(category, "MEMORY.md")

async def main():
    """启动服务器"""
    logger.info("Starting Memory System MCP Server...")
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
```

**Step 4: 更新 requirements.txt**

```bash
cat >> ~/.claude/memory-system/requirements.txt << 'EOF'

# MCP Server
mcp>=0.1.0
EOF
```

**Step 5: 运行测试**

```bash
cd ~/.claude/memory-system
pip install -r requirements.txt
pytest tests/test_server.py -v
# Expected: PASS
```

**Step 6: Commit**

```bash
git add server.py tests/test_server.py requirements.txt
git commit -m "feat: implement MCP server framework"
```

---

## 注册 MCP 服务器

### Task 2: 配置 MCP 到 Claude Code

**文件:**
- Modify: `~/.claude/settings.json`

**Step 1: 添加 MCP 服务器配置**

```bash
# 使用 jq 添加 MCP 服务器配置
jq '.mcpServers.memory = {
    "command": "python3",
    "args": ["~/.claude/memory-system/server.py"],
    "env": {
        "MEMORY_SYSTEM_HOME": "~/.claude/memory-system"
    }
}' ~/.claude/settings.json > ~/.claude/settings.json.tmp && mv ~/.claude/settings.json.tmp ~/.claude/settings.json
```

**或者手动编辑**，确保 `~/.claude/settings.json` 包含：

```json
{
  ...
  "mcpServers": {
    "memory": {
      "command": "python3",
      "args": ["~/.claude/memory-system/server.py"],
      "env": {
        "MEMORY_SYSTEM_HOME": "~/.claude/memory-system"
      }
    }
  }
}
```

**Step 2: 创建符号链接（可选）**

```bash
mkdir -p ~/.claude/mcp-servers/memory
ln -sf ~/.claude/memory-system/server.py ~/.claude/mcp-servers/memory/server.py
```

**Step 3: 验证配置**

```bash
cat ~/.claude/settings.json | jq .mcpServers
```

**Step 4: 测试 MCP 服务器**

```bash
# 手动测试服务器
cd ~/.claude/memory-system
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 server.py
```

**Step 5: 创建配置文档**

```bash
cat > ~/.claude/memory-system/docs/MCP_SETUP.md << 'EOF'
# MCP 服务器配置

## 配置步骤

### 1. 编辑 ~/.claude/settings.json

添加 MCP 服务器配置：

```json
{
  "mcpServers": {
    "memory": {
      "command": "python3",
      "args": ["~/.claude/memory-system/server.py"],
      "env": {
        "MEMORY_SYSTEM_HOME": "~/.claude/memory-system",
        "ZHIPU_API_KEY": "your-api-key"
      }
    }
  }
}
```

### 2. 验证

启动 Claude Code 后，MCP 工具应该可用。

测试命令：
```
请调用 memory_recall 工具搜索"用户认证"
```

## 可用工具

- `memory_recall` - 搜索记忆
- `memory_remember` - 记录记忆
- `memory_forget` - 删除记忆
- `memory_list` - 列出记忆
EOF
```

**Step 6: Commit**

```bash
cd ~/.claude/memory-system
git add docs/MCP_SETUP.md
git commit -m "docs: add MCP setup instructions"
```

---

## 工具实现

### Task 3: 完善 memory_recall 工具

**文件:**
- Modify: `server.py`
- Create: `core/search.py`
- Test: `tests/test_search.py`

**Step 1: 写搜索模块测试**

```python
# tests/test_search.py
import pytest
from core.search import MemorySearch
from core.storage import MemoryStorage

@pytest.fixture
def storage_with_data(tmp_path):
    """创建带数据的存储"""
    from core.config import set_config, MemoryConfig
    config = MemoryConfig(memory_dir=tmp_path / "memory")
    set_config(config)

    storage = MemoryStorage()
    storage.write_memory(Memory(
        id="test-1",
        content="实现了用户登录功能",
        category="knowledge",
        file_path="MEMORY.md"
    ))
    storage.write_memory(Memory(
        id="test-2",
        content="修复了认证 bug",
        category="knowledge",
        file_path="MEMORY.md"
    ))
    storage.write_daily_note("# 今日工作\n\n- 完成了登录功能")
    return storage

def test_keyword_search(storage_with_data):
    """测试关键词搜索"""
    searcher = MemorySearch()
    results = searcher.keyword_search("登录", limit=5)
    assert len(results) > 0
    assert any("登录" in r["content"] for r in results)

def test_keyword_search_case_insensitive(storage_with_data):
    """测试大小写不敏感"""
    searcher = MemorySearch()
    results1 = searcher.keyword_search("登录")
    results2 = searcher.keyword_search("DENG LU")
    # 应该返回相同结果
    assert len(results1) == len(results2)

def test_keyword_search_with_category(storage_with_data):
    """测试按类别过滤"""
    searcher = MemorySearch()
    results = searcher.keyword_search("登录", category="daily")
    # 应该只返回每日笔记
    assert all(r["source"] == "daily" for r in results)

def test_keyword_search_limit(storage_with_data):
    """测试结果限制"""
    searcher = MemorySearch()
    results = searcher.keyword_search("功能", limit=1)
    assert len(results) <= 1
```

**Step 2: 运行测试**

```bash
pytest tests/test_search.py -v
# Expected: FAIL
```

**Step 3: 实现搜索模块**

```python
# core/search.py
from typing import List, Dict, Optional
from core.storage import MemoryStorage
from core.project import ProjectIdentifier
from pathlib import Path
from utils.logger import get_logger

logger = get_logger("search")

class MemorySearch:
    """记忆搜索"""

    def __init__(self):
        self.storage = MemoryStorage()
        self.project_id = ProjectIdentifier()

    def keyword_search(
        self,
        query: str,
        limit: int = 5,
        scope: str = "all",
        category: Optional[str] = None
    ) -> List[Dict]:
        """
        关键词搜索

        Args:
            query: 搜索关键词
            limit: 返回结果数量限制
            scope: 搜索范围 (all|global|project)
            category: 记忆类别过滤

        Returns:
            搜索结果列表
        """
        results = []
        query_lower = query.lower()

        # 搜索每日笔记
        if scope in ["all", "global"] and (not category or category == "daily"):
            results.extend(self._search_daily(query_lower, limit))

        # 搜索全局记忆文件
        if scope in ["all", "global"]:
            if category:
                results.extend(self._search_category(query_lower, category, limit))
            else:
                for cat in ["MEMORY", "PREFERENCES", "LESSONS"]:
                    results.extend(self._search_category(query_lower, cat, limit))

        # 搜索项目记忆
        if scope in ["all", "project"]:
            # TODO: 需要当前项目上下文
            pass

        return results[:limit]

    def _search_daily(self, query_lower: str, limit: int) -> List[Dict]:
        """搜索每日笔记"""
        results = []
        content = self.storage.read_daily_note()

        if query_lower in content.lower():
            lines = content.split("\n")
            for i, line in enumerate(lines):
                if query_lower in line.lower() and len(results) < limit:
                    # 提取段落上下文
                    context = self._extract_context(lines, i, context_lines=2)
                    results.append({
                        "title": "今日笔记",
                        "content": context,
                        "source": "daily",
                        "category": "daily"
                    })

        return results

    def _search_category(self, query_lower: str, category: str, limit: int) -> List[Dict]:
        """搜索特定类别"""
        results = []
        content = self.storage.read_memory_file(category)

        if not content:
            return results

        lines = content.split("\n")
        for i, line in enumerate(lines):
            if query_lower in line.lower() and len(results) < limit:
                context = self._extract_context(lines, i, context_lines=2)
                results.append({
                    "title": category,
                    "content": context,
                    "source": category.lower(),
                    "category": category.lower()
                })

        return results

    def _extract_context(self, lines: List[str], index: int, context_lines: int = 2) -> str:
        """提取上下文"""
        start = max(0, index - context_lines)
        end = min(len(lines), index + context_lines + 1)
        return "\n".join(lines[start:end]).strip()
```

**Step 4: 更新 server.py 使用搜索模块**

```python
# 在 server.py 中更新
from core.search import MemorySearch

# 创建搜索实例
searcher = MemorySearch()

# 更新 handle_recall 函数
async def handle_recall(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆搜索"""
    query = arguments.get("query", "")
    limit = arguments.get("limit", 5)
    scope = arguments.get("scope", "all")
    category = arguments.get("category")

    logger.info(f"Recall: query={query}, scope={scope}, category={category}")

    # 使用搜索模块
    results = searcher.keyword_search(query, limit, scope, category)

    if not results:
        return [TextContent(type="text", text=f"未找到与 '{query}' 相关的记忆。")]

    output = f"找到 {len(results)} 条相关记忆：\n\n"
    for i, result in enumerate(results, 1):
        output += f"**{result.get('title', 'N/A')}**\n"
        output += f"{result.get('content', '')}\n"
        if result.get('category'):
            output += f"_类别: {result['category']}_\n"
        output += "\n"

    return [TextContent(type="text", text=output)]
```

**Step 5: 运行测试**

```bash
pytest tests/test_search.py -v
# Expected: PASS
```

**Step 6: Commit**

```bash
git add core/search.py tests/test_search.py server.py
git commit -m "feat: implement keyword search module"
```

---

### Task 4: 实现 memory_remember 工具

**文件:**
- Modify: `server.py`
- Test: `tests/test_remember.py`

**Step 1: 写测试**

```python
# tests/test_remember.py
import pytest
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@pytest.mark.asyncio
async def test_memory_remember_tool():
    """测试记忆记录工具"""
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
        env={"MEMORY_SYSTEM_HOME": "/tmp/test-memory"}
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 调用 memory_remember
            result = await session.call_tool(
                "memory_remember",
                arguments={
                    "content": "测试记忆内容",
                    "category": "knowledge",
                    "tags": ["test", "demo"]
                }
            )

            assert result
            assert "已记录记忆" in result[0].text

@pytest.mark.asyncio
async def test_memory_remember_validation():
    """测试记忆记录验证"""
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 空内容应该失败
            result = await session.call_tool(
                "memory_remember",
                arguments={"content": "", "category": "knowledge"}
            )

            assert "错误" in result[0].text
```

**Step 2: 运行测试**

```bash
pytest tests/test_remember.py -v
# Expected: FAIL (部分功能未实现)
```

**Step 3: 更新 server.py 中的 handle_remember**

```python
async def handle_remember(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆记录"""
    content = arguments.get("content", "")
    category = arguments.get("category", "knowledge")
    tags = arguments.get("tags", [])
    is_project = arguments.get("project", False)

    if not content.strip():
        return [TextContent(type="text", text="错误: 记忆内容不能为空")]

    import uuid
    memory = Memory(
        id=str(uuid.uuid4())[:8],
        content=content,
        category=category,
        file_path=_get_file_name(category),
        tags=tags
    )

    try:
        if is_project:
            # TODO: 项目记忆需要知道当前项目
            return [TextContent(type="text", text="项目记忆功能需要项目上下文，将在后续版本完善")]
        else:
            storage.write_memory(memory)

        logger.info(f"Remembered: {memory.id} - {content[:50]}...")
        return [TextContent(
            type="text",
            text=f"✅ 已记录记忆 (ID: {memory.id}, 类别: {category})"
        )]
    except Exception as e:
        logger.error(f"Remember error: {e}")
        return [TextContent(type="text", text=f"❌ 记录失败: {str(e)}")]
```

**Step 4: 运行测试**

```bash
pytest tests/test_remember.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add server.py tests/test_remember.py
git commit -m "feat: implement memory_remember tool"
```

---

### Task 5: 实现 memory_list 和 memory_forget

**文件:**
- Modify: `server.py`, `core/storage.py`
- Test: `tests/test_list_forget.py`

**Step 1: 扩展存储模块**

```python
# 在 core/storage.py 中添加
from typing import List, Optional
import re

def list_memories(self, category: Optional[str] = None, limit: int = 20) -> List[dict]:
    """列出记忆"""
    memories = []

    # 列出每日笔记
    if not category or category == "daily":
        content = self.read_daily_note()
        if content:
            memories.append({
                "id": "daily",
                "title": "今日笔记",
                "content": content[:200] + "..." if len(content) > 200 else content,
                "category": "daily",
                "source": "daily"
            })

    # 列出记忆文件
    categories = [category] if category else ["MEMORY", "PREFERENCES", "LESSONS"]
    for cat in categories:
        content = self.read_memory_file(cat)
        if content:
            # 解析记忆条目
            entries = self._parse_memory_entries(content, cat)
            memories.extend(entries[:limit])

    return memories[:limit]

def _parse_memory_entries(self, content: str, category: str) -> List[dict]:
    """解析记忆条目"""
    entries = []
    # 按三级标题分割
    parts = re.split(r'\n### ', content)
    for part in parts[1:]:  # 跳过第一个空部分
        lines = part.split('\n')
        if lines:
            entry_id = lines[0].strip()
            # 获取内容
            content_lines = []
            for line in lines[1:]:
                if line.strip() and not line.startswith('**'):
                    content_lines.append(line)
            entries.append({
                "id": entry_id,
                "title": entry_id,
                "content": '\n'.join(content_lines[:100]),
                "category": category.lower(),
                "source": category.lower()
            })
    return entries

def delete_memory(self, memory_id: str) -> bool:
    """删除记忆（标记为已删除）"""
    # 简单实现：在各文件中查找并标记
    for category in ["MEMORY", "PREFERENCES", "LESSONS"]:
        content = self.read_memory_file(category)
        if memory_id in content:
            # 标记为删除
            new_content = content.replace(
                f"### {memory_id}",
                f"### {memory_id} ~~(已删除)~~"
            )
            memory_path = self.config.get_memory_file_path(category)
            write_markdown_file(memory_path, new_content)
            logger.info(f"Deleted memory: {memory_id} from {category}")
            return True
    return False
```

**Step 2: 更新 server.py**

```python
async def handle_list(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆列表"""
    scope = arguments.get("scope", "all")
    category = arguments.get("category")

    logger.info(f"List: scope={scope}, category={category}")

    memories = storage.list_memories(category=category)

    if not memories:
        return [TextContent(type="text", text="没有找到记忆。")]

    output = f"共 {len(memories)} 条记忆：\n\n"
    for mem in memories:
        output += f"**{mem.get('title', mem['id'])}** "
        if mem.get('category'):
            output += f"`{mem['category']}` "
        output += f"\n{mem.get('content', '')[:100]}...\n\n"

    return [TextContent(type="text", text=output)]

async def handle_forget(arguments: dict[str, Any]) -> list[TextContent]:
    """处理记忆删除"""
    memory_id = arguments.get("id", "")

    if not memory_id:
        return [TextContent(type="text", text="错误: 需要提供记忆 ID")]

    # 尝试删除
    deleted = storage.delete_memory(memory_id)

    if deleted:
        logger.info(f"Forgot: {memory_id}")
        return [TextContent(type="text", text=f"✅ 已删除记忆 (ID: {memory_id})")]
    else:
        return [TextContent(type="text", text=f"❌ 未找到记忆 (ID: {memory_id})")]
```

**Step 3: 写测试**

```python
# tests/test_list_forget.py
import pytest
from core.storage import MemoryStorage, Memory

def test_list_memories(tmp_path):
    """测试列出记忆"""
    from core.config import set_config, MemoryConfig
    config = MemoryConfig(memory_dir=tmp_path / "memory")
    set_config(config)

    storage = MemoryStorage()
    storage.write_memory(Memory(
        id="test-1",
        content="测试记忆",
        category="knowledge",
        file_path="MEMORY.md"
    ))

    memories = storage.list_memories()
    assert len(memories) > 0
    assert any(m["id"] == "test-1" for m in memories)

def test_delete_memory(tmp_path):
    """测试删除记忆"""
    from core.config import set_config, MemoryConfig
    config = MemoryConfig(memory_dir=tmp_path / "memory")
    set_config(config)

    storage = MemoryStorage()
    storage.write_memory(Memory(
        id="test-delete",
        content="将被删除",
        category="knowledge",
        file_path="MEMORY.md"
    ))

    # 删除
    result = storage.delete_memory("test-delete")
    assert result is True

    # 验证已标记
    content = storage.read_memory_file("MEMORY")
    assert "已删除" in content
```

**Step 4: 运行测试**

```bash
pytest tests/test_list_forget.py -v
# Expected: PASS
```

**Step 5: Commit**

```bash
git add core/storage.py server.py tests/test_list_forget.py
git commit -m "feat: implement memory_list and memory_forget tools"
```

---

## 集成测试

### Task 6: MCP 集成测试

**文件:**
- Create: `tests/integration/test_mcp.py`

**Step 1: 写集成测试**

```python
# tests/integration/test_mcp.py
import pytest
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@pytest.mark.asyncio
async def test_full_mcp_workflow():
    """测试完整 MCP 工作流"""
    server_params = StdioServerParameters(
        command="python3",
        args=["server.py"],
        env={"MEMORY_SYSTEM_HOME": "/tmp/test-mcp"}
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. 列出工具
            tools = await session.list_tools()
            tool_names = [t.name for t in tools.tools]
            assert "memory_recall" in tool_names
            assert "memory_remember" in tool_names

            # 2. 记忆一条
            result = await session.call_tool(
                "memory_remember",
                {
                    "content": "集成测试记忆",
                    "category": "knowledge",
                    "tags": ["integration-test"]
                }
            )
            assert "已记录记忆" in result[0].text

            # 3. 搜索记忆
            result = await session.call_tool(
                "memory_recall",
                {"query": "集成测试", "limit": 5}
            )
            assert "找到" in result[0].text

            # 4. 列出记忆
            result = await session.call_tool("memory_list", {})
            assert "记忆" in result[0].text
```

**Step 2: 运行测试**

```bash
pytest tests/integration/test_mcp.py -v
# Expected: PASS
```

**Step 3: Commit**

```bash
git add tests/integration/test_mcp.py
git commit -m "test: add MCP integration tests"
```

---

## Phase 2 完成检查

### Task 7: 验收

**Step 1: 运行全部测试**

```bash
cd ~/.claude/memory-system
pytest -v --cov=core --cov=server --cov-report=html
```

**Step 2: 手动测试 MCP 工具**

在 Claude Code 中测试：
```
请使用 memory_remember 记录：我喜欢用 Python 写脚本
请使用 memory_recall 搜索"Python"
请使用 memory_list 列出所有记忆
```

**Step 3: 检查清单**

- [ ] MCP 服务器正常启动
- [ ] memory_recall 工具正常工作
- [ ] memory_remember 工具正常工作
- [ ] memory_forget 工具正常工作
- [ ] memory_list 工具正常工作
- [ ] 关键词搜索准确
- [ ] 所有测试通过
- [ ] 代码覆盖率 > 80%

**Step 4: 打标签**

```bash
git tag v0.2.0-phase2
```

---

**Phase 2 完成！**

下一步：Phase 3 - AI 自动提取
