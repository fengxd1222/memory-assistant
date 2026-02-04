# 系统要求

## 必需

- **Python 3.8+** - 核心运行环境
- **pip** - Python 包管理器
- **Claude Code CLI** - 宿主环境

## 可选

- **Git** - 用于版本控制和更新
- **虚拟环境** - 隔离 Python 依赖（推荐）

---

## 快速检查

运行以下命令检查环境：

```bash
# 检查 Python
python3 --version  # 应显示 3.8 或更高

# 检查 pip
pip3 --version

# 检查 Claude Code
claude --version
```

---

## 如果没有 Python

**请先安装 Python**，然后再安装此插件。

详细安装指南: [PYTHON_INSTALLATION_GUIDE.md](../PYTHON_INSTALLATION_GUIDE.md)

---

## 平台支持

| 平台 | Python 命令 | 状态 |
|------|------------|------|
| macOS | `python3` | ✅ 完全支持 |
| Linux | `python3` | ✅ 完全支持 |
| Windows | `python` | ✅ 完全支持 |

---

## 依赖项

此插件**不需要额外的 Python 包**，只使用标准库：

- `pathlib` - 路径处理
- `json` - JSON 解析
- `re` - 正则表达式
- `difflib` - 相似度计算
- `datetime` - 时间戳

所有依赖都是 Python 标准库的一部分，无需 `pip install`。
