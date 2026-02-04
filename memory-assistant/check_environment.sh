#!/bin/bash
# Memory Assistant Plugin - Pre-installation Check

echo "🔍 检查系统环境..."
echo ""

# Check Python
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    PYTHON_VERSION=$(python3 --version 2>&1)
    echo "✅ Python 已安装: $PYTHON_VERSION"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    PYTHON_VERSION=$(python --version 2>&1)
    echo "✅ Python 已安装: $PYTHON_VERSION"
else
    echo "❌ 未检测到 Python"
    echo ""
    echo "Memory Assistant Plugin 需要 Python 3.8+ 才能运行。"
    echo ""
    echo "请先安装 Python："
    echo ""

    # Detect OS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macOS 安装方法："
        echo "  1. 使用 Homebrew (推荐):"
        echo "     brew install python3"
        echo ""
        echo "  2. 从官网下载:"
        echo "     https://www.python.org/downloads/macos/"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "Linux 安装方法："
        echo "  Ubuntu/Debian:"
        echo "     sudo apt update && sudo apt install python3 python3-pip"
        echo ""
        echo "  Fedora/RHEL:"
        echo "     sudo dnf install python3 python3-pip"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        echo "Windows 安装方法："
        echo "  1. 从官网下载安装包:"
        echo "     https://www.python.org/downloads/windows/"
        echo ""
        echo "  2. 使用 winget:"
        echo "     winget install Python.Python.3.12"
        echo ""
        echo "  3. 使用 Chocolatey:"
        echo "     choco install python"
    fi

    echo ""
    echo "安装完成后，请重新运行此脚本。"
    exit 1
fi

# Check Python version
PYTHON_VERSION_NUM=$($PYTHON_CMD -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION_NUM" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python 版本过低: $PYTHON_VERSION_NUM (需要 3.8+)"
    echo ""
    echo "请升级 Python 到 3.8 或更高版本。"
    exit 1
fi

echo "✅ Python 版本符合要求: $PYTHON_VERSION_NUM"
echo ""

# Check pip
if $PYTHON_CMD -m pip --version &> /dev/null; then
    echo "✅ pip 已安装"
else
    echo "⚠️  pip 未安装，某些功能可能不可用"
fi

echo ""
echo "✅ 环境检查通过！"
echo ""
echo "继续安装 Memory Assistant Plugin..."
echo ""

# Continue with installation
exec "$(dirname "$0")/install_smart.py"
