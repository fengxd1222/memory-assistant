# Recall Skill

Searches memories with automatic mode detection.

## Trigger Patterns

This skill activates when user says:
- "请搜索：[关键词]"
- "搜索：[关键词]"
- "找一下：[关键词]"
- "我记得有说过：[关键词]"

## Smart Search Mode

Automatically determines search mode based on query:

**Vector Search** (semantic):
- Fuzzy descriptions: "那个bug", "之前说的", "类似的"
- Questions about meaning: "怎么配置", "为什么"
- Examples: "之前提到的部署问题", "那个关于API的讨论"

**Keyword Search** (exact):
- Specific terms: "TypeScript", "API", "前端"
- Tech stack names
- File names, command names

**Hybrid Search** (default):
- Combines both for comprehensive results

## Scope

Searches both:
1. Project memories (`.claude-memory/`)
2. Global memories (`~/.claude/memory-system/`)

## Example

User: "请搜索：之前说的前端框架"

Action:
1. Detect "之前说的" → fuzzy query → vector search
2. Search both project and global memories
3. Return top 5 results with similarity scores

Response format:
```
🧠 找到 3 条相关记忆：

1. **前端技术栈** (相似度: 0.89)
   当前项目使用TypeScript开发前端
   来源: 项目记忆

2. **框架选择** (相似度: 0.75)
   ...
```

## Implementation

Use `memory_assistant.skills.recall.handler.RecallHandler`
