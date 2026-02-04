# Memory Assistant Plugin - 完整安装指南

## 📋 前置要求

在开始之前，确保你的电脑已安装：

1. **Python 3.8+** - [如何安装 Python](../PYTHON_INSTALLATION_GUIDE.md)
2. **Claude Code CLI** - Claude 的命令行工具

---

## 🚀 快速安装（推荐）

### 方法 1: 从 GitHub 安装（如果已发布）

```bash
# 1. 克隆仓库
git clone https://github.com/yourusername/claude-memory.git
cd claude-memory/memory-assistant

# 2. 运行环境检查和安装
./check_environment.sh
```

### 方法 2: 从本地文件安装

如果你有 `memory-assistant` 文件夹：

```bash
# 1. 进入目录
cd memory-assistant

# 2. 运行环境检查和安装
./check_environment.sh
```

**Windows 用户**:
```cmd
cd memory-assistant
python install_smart.py
```

---

## 📦 详细安装步骤

### Step 1: 检查 Python 环境

```bash
# macOS / Linux
python3 --version

# Windows
python --version
```

**期望输出**: `Python 3.8.0` 或更高版本

**如果没有 Python**: 查看 [Python 安装指南](../PYTHON_INSTALLATION_GUIDE.md)

---

### Step 2: 获取插件文件

#### 选项 A: 从 Git 仓库

```bash
git clone https://github.com/yourusername/claude-memory.git
cd claude-memory
```

#### 选项 B: 从压缩包

```bash
# 解压下载的文件
unzip claude-memory.zip
cd claude-memory
```

#### 选项 C: 从另一台电脑复制

```bash
# 在原电脑上打包
cd /path/to/claude-memory
tar -czf memory-assistant.tar.gz memory-assistant/

# 传输到新电脑后解压
tar -xzf memory-assistant.tar.gz
cd memory-assistant
```

---

### Step 3: 运行安装脚本

#### macOS / Linux

```bash
cd memory-assistant

# 方法 1: 使用环境检查脚本（推荐）
chmod +x check_environment.sh
./check_environment.sh

# 方法 2: 直接安装
python3 install_smart.py
```

#### Windows

```cmd
cd memory-assistant
python install_smart.py
```

---

### Step 4: 验证安装

安装完成后，检查以下文件是否存在：

```bash
# 检查 Plugin 目录
ls ~/.claude/plugins/memory-assistant/

# 检查配置文件
cat ~/.claude/settings.json | grep memory

# 检查 CLAUDE.md
cat ~/.claude/CLAUDE.md | grep "MEMORY_ASSISTANT"
```

**Windows**:
```cmd
dir %APPDATA%\claude\plugins\memory-assistant
```

---

## ✅ 安装成功标志

安装成功后，你应该看到：

```
============================================================
✅ 安装完成！
============================================================

📝 下一步:
   1. 重启 Claude Code
   2. 测试自动触发:
      - 说: '请记住：我喜欢用 Python 开发'
      - 说: '请搜索：Python'

💡 提示:
   - 项目相关记忆保存到: .claude-memory/
   - 全局记忆保存到: ~/.claude/memory-system/global/
   - 查看配置: ~/.claude/settings.json
   - 查看指令: ~/.claude/CLAUDE.md
```

---

## 🧪 测试安装

### 1. 重启 Claude Code

```bash
# 如果 Claude Code 正在运行，先退出
# 然后重新启动
claude
```

### 2. 测试自动保存

在 Claude Code 中输入：

```
请记住：我喜欢用 Python 开发
```

**期望结果**: Claude 自动调用 `memory_remember` 工具并确认保存

### 3. 测试项目记忆

```
请记住：当前项目使用 TypeScript 开发前端
```

**期望结果**: 保存到 `.claude-memory/PATTERNS.md`

### 4. 测试搜索

```
请搜索：Python
```

**期望结果**: 显示搜索结果

### 5. 验证文件

```bash
# 检查项目记忆
cat .claude-memory/PATTERNS.md

# 检查全局记忆
cat ~/.claude/memory-system/global/PREFERENCES.md
```

---

## 🔧 故障排查

### 问题 1: "python: command not found"

**原因**: Python 未安装

**解决**:
```bash
# macOS
brew install python3

# Ubuntu/Debian
sudo apt install python3

# Windows
# 从 https://www.python.org/downloads/ 下载安装
```

### 问题 2: "Permission denied"

**原因**: 脚本没有执行权限

**解决**:
```bash
chmod +x check_environment.sh
chmod +x install_smart.py
```

### 问题 3: "MCP server 未找到"

**原因**: memory-system 未安装

**解决**:
```bash
# 需要先安装 memory-system
# 这是 Memory Assistant 的依赖
```

### 问题 4: Claude 不自动调用工具

**原因**:
- 未重启 Claude Code
- CLAUDE.md 指令未生效

**解决**:
```bash
# 1. 检查 CLAUDE.md
cat ~/.claude/CLAUDE.md | grep "MEMORY_ASSISTANT"

# 2. 重启 Claude Code

# 3. 手动测试 MCP 工具
```

### 问题 5: Windows 上 PowerShell 执行策略

**原因**: PowerShell 默认不允许执行脚本

**解决**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📁 安装后的文件结构

```
~/.claude/
├── CLAUDE.md                     ✅ 已注入指令
├── settings.json                 ✅ 已配置
├── memory-system/
│   ├── server.py                 ✅ MCP server
│   └── global/
│       ├── MEMORY.md
│       └── PREFERENCES.md
└── plugins/
    └── memory-assistant/
        ├── .claude-plugin/
        │   └── plugin.json
        ├── core/
        │   ├── deduplication.py
        │   ├── platform.py
        │   ├── auto_save.py
        │   └── project_memory.py
        ├── commands/
        │   └── cleanup.py
        ├── skills/
        │   ├── remember/SKILL.md
        │   └── recall/SKILL.md
        └── hooks/
            ├── session-start.sh
            └── session-end.sh

项目目录/
└── .claude-memory/
    ├── PATTERNS.md
    ├── CONTEXT.md
    └── LESSONS.md
```

---

## 🔄 更新插件

如果需要更新到新版本：

```bash
# 1. 备份配置（可选）
cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.backup
cp ~/.claude/settings.json ~/.claude/settings.json.backup

# 2. 获取新版本
cd claude-memory
git pull origin main

# 3. 重新安装
cd memory-assistant
./check_environment.sh

# 4. 重启 Claude Code
```

---

## 🗑️ 卸载插件

如果需要卸载：

```bash
# 1. 删除 Plugin 目录
rm -rf ~/.claude/plugins/memory-assistant

# 2. 从 CLAUDE.md 中删除指令
# 手动编辑 ~/.claude/CLAUDE.md
# 删除 <!-- MEMORY_ASSISTANT_v1.0 --> 之间的内容

# 3. 从 settings.json 中删除配置
# 手动编辑 ~/.claude/settings.json
# 删除 hooks 中的 memory-assistant 相关配置

# 4. 重启 Claude Code
```

---

## 📚 相关文档

- [Python 安装指南](../PYTHON_INSTALLATION_GUIDE.md)
- [系统要求](REQUIREMENTS.md)
- [使用指南](README.md)
- [故障排查](../FINAL_SUMMARY.md)

---

## 💡 快速参考

### 一键安装命令

```bash
# macOS / Linux
git clone https://github.com/yourusername/claude-memory.git && \
cd claude-memory/memory-assistant && \
./check_environment.sh

# Windows
git clone https://github.com/yourusername/claude-memory.git
cd claude-memory\memory-assistant
python install_smart.py
```

### 验证安装

```bash
# 检查文件
ls ~/.claude/plugins/memory-assistant/

# 测试功能
# 在 Claude Code 中说: "请记住：测试记忆"
```

---

## 🆘 获取帮助

如果遇到问题：

1. 查看 [故障排查](#故障排查) 部分
2. 检查 [Python 安装指南](../PYTHON_INSTALLATION_GUIDE.md)
3. 查看 [系统要求](REQUIREMENTS.md)
4. 提交 Issue 到 GitHub

---

**更新时间**: 2026-02-04
**版本**: 1.0.0
**适用平台**: macOS, Linux, Windows
