#!/bin/bash
# 启动Web服务

echo "========================================="
echo "  电商商品价格对比工具 - Web服务启动"
echo "========================================="
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查依赖
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 正在安装依赖..."
    pip install -r requirements.txt
    echo ""
fi

echo "🚀 启动Web服务..."
echo "📖 访问地址: http://localhost:5000"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python3 app.py
