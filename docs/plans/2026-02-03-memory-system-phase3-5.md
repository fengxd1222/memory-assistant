# Claude Code Memory System - Phase 3-5: 后续阶段

> **For Claude:** Phase 1-2 完成后，使用本计划继续实现剩余功能。

---

## Phase 3: AI 自动提取

### 目标
实现 SessionEnd Hook，自动分析会话记录并提取关键信息存储为记忆。

### 核心任务

#### Task 1: LLM 调用封装

**文件:** `utils/llm.py`

```python
from typing import List, Dict, Optional
import httpx
from loguru import logger

class LLMClient:
    """智谱 AI 调用封装"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://open.bigmodel.cn/api/paas/v4"
        self.client = httpx.AsyncClient(timeout=60.0)

    async def extract_memories(self, transcript: str) -> List[Dict]:
        """从会话记录中提取记忆"""
        prompt = f"""分析以下对话，提取需要记住的信息。

对话记录：
{transcript}

请提取以下类型的记忆：
1. 决策性内容 - 技术选型、架构决定
2. 偏好性内容 - 个人喜好、编程风格
3. 教训性内容 - 遇到的问题、解决方案

以 JSON 格式返回：
[
    {{"content": "...", "category": "knowledge|preference|lesson", "reason": "..."}}
]
"""

        response = await self._call_api(prompt)
        return self._parse_response(response)

    async def _call_api(self, prompt: str) -> str:
        """调用 API"""
        # 实现调用逻辑
        pass

    def _parse_response(self, response: str) -> List[Dict]:
        """解析响应"""
        import json
        try:
            return json.loads(response)
        except:
            logger.error(f"Failed to parse LLM response: {response}")
            return []
```

#### Task 2: 会话记录解析

**文件:** `core/extract.py`

```python
import json
from pathlib import Path
from typing import List
from utils.llm import LLMClient

class MemoryExtractor:
    """记忆提取器"""

    def __init__(self):
        self.llm = LLMClient(api_key=get_config().zhipu_api_key)

    async def extract_from_transcript(self, transcript_path: Path) -> List[Dict]:
        """从会话记录文件提取记忆"""
        # 读取 JSONL 文件
        messages = self._read_transcript(transcript_path)

        # 过滤用户和助手消息
        conversation = self._extract_conversation(messages)

        # 调用 LLM 提取
        memories = await self.llc.extract_memories(conversation)

        return memories

    def _read_transcript(self, path: Path) -> List[Dict]:
        """读取会话记录"""
        messages = []
        with open(path) as f:
            for line in f:
                if line.strip():
                    messages.append(json.loads(line))
        return messages
```

#### Task 3: SessionEnd Hook 实现

**文件:** `hooks/session-end.sh`

```bash
#!/bin/bash
set -e

INPUT=$(cat)
TRANSCRIPT_PATH=$(echo "$INPUT" | jq -r '.transcript_path')
CWD=$(echo "$INPUT" | jq -r '.cwd')

MEMORY_SYSTEM_HOME="${MEMORY_SYSTEM_HOME:-~/.claude/memory-system}"

# 调用 Python 提取记忆
python3 -c "
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, '$MEMORY_SYSTEM_HOME')
from core.extract import MemoryExtractor

async def extract():
    extractor = MemoryExtractor()
    await extractor.extract_from_transcript(Path('$TRANSCRIPT_PATH'))

asyncio.run(extract()
" 2>&1 | logger -t memory-system

exit 0
```

---

## Phase 4: 向量搜索

### 目标
实现向量语义搜索，提供更智能的记忆检索能力。

### 核心任务

#### Task 1: 嵌入 API 集成

**文件:** `core/embeddings.py`

```python
import httpx
from typing import List

class EmbeddingClient:
    """向量嵌入客户端"""

    async def embed(self, texts: List[str]) -> List[List[float]]:
        """获取文本的向量嵌入"""
        # 调用智谱嵌入 API
        pass
```

#### Task 2: 向量存储

**文件:** `core/vector_store.py`

```python
import sqlite3
import json
from typing import List, Tuple

class VectorStore:
    """向量存储"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_vec
            USING vec0(embedding_float32(1024))
        """)
        conn.commit()
        conn.close()

    def insert(self, memory_id: str, embedding: List[float]):
        """插入向量"""
        pass

    def search(self, query_embedding: List[float], limit: int = 5) -> List[Tuple[str, float]]:
        """搜索最相似的向量"""
        pass
```

#### Task 3: 向量搜索集成

**文件:** `core/search.py` (扩展)

```python
from core.embeddings import EmbeddingClient
from core.vector_store import VectorStore

class MemorySearch:
    def __init__(self):
        # 现有代码...
        self.embedding_client = EmbeddingClient()
        self.vector_store = VectorStore("~/.claude/memory-system.db")

    async def vector_search(self, query: str, limit: int = 5) -> List[Dict]:
        """向量语义搜索"""
        # 1. 获取查询向量
        query_embedding = await self.embedding_client.embed([query])
        # 2. 搜索相似向量
        results = self.vector_store.search(query_embedding[0], limit)
        # 3. 获取对应记忆内容
        return self._fetch_memories_by_ids([r[0] for r in results])
```

---

## Phase 5: 优化与完善

### 目标
性能优化、错误处理完善、文档补充。

### 核心任务

#### Task 1: 性能优化

- 记忆去重（基于内容相似度）
- 向量索引批量更新
- 常用记忆缓存

#### Task 2: 错误处理

- API 调用失败降级
- Hook 超时处理
- 文件损坏恢复

#### Task 3: 文档

- API 文档
- 贡献指南
- 故障排除指南

---

## 实施建议

### 执行顺序

1. **先完成 Phase 1-2**（当前计划）
2. **评估效果**，收集反馈
3. **按需实施 Phase 3**（AI 提取）
4. **按需实施 Phase 4**（向量搜索）
5. **持续优化 Phase 5**

### 关键决策点

**Phase 3 实施条件:**
- [ ] Phase 1-2 运行稳定
- [ ] 有足够的 API 额度
- [ ] 记忆量达到一定规模

**Phase 4 实施条件:**
- [ ] 关键词搜索不够用
- [ ] 愿意承担 API 成本
- [ ] 需要语义理解能力

### 降级方案

如果某些阶段无法实施：
- Phase 3 可降级为手动记忆
- Phase 4 可保持关键词搜索
- 核心价值在 Phase 1-2

---

**计划完成！**

根据需要选择实施阶段。
