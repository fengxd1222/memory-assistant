# Remember Skill

Automatically saves important information to memory.

## Trigger Patterns

This skill activates when user says:
- "请记住：[内容]"
- "记住：[内容]"
- "我强调：[内容]"
- "重要：[内容]"
- "注意：[内容]"

## Behavior

When triggered:
1. Extract content after trigger phrase
2. Determine if project-related or global
3. Save to appropriate location
4. Confirm with user

## Scope Detection

**Project Memory** (saves to `.claude-memory/`):
- Contains: "项目", "当前项目", "前端", "后端", "架构", "技术栈"
- Category: "pattern" → PATTERNS.md
- Category: "knowledge" → CONTEXT.md

**Global Memory** (saves to `~/.claude/memory-system/`):
- Contains: "我喜欢", "我偏好", "我习惯"
- Category: "preference" → PREFERENCES.md
- Default: "knowledge" → MEMORY.md

## Example

User: "请记住：当前项目使用TypeScript开发前端"

Action:
1. Detect "项目" keyword → project memory
2. Detect "TypeScript", "前端" → pattern category
3. Save to `.claude-memory/PATTERNS.md`
4. Respond: "✅ 已保存到项目记忆 (PATTERNS.md)"

## Implementation

Use `memory_assistant.skills.remember.handler.RememberHandler`
