#!/bin/bash
# 小说阅读网站 - 一键启动脚本
# 用法: bash start.sh [dev|stable|prod]

set -e

MODE="${1:-dev}"
cd "$(dirname "$0")"

echo "============================================"
echo "  小说阅读网站 - 启动脚本"
echo "============================================"

# 检查依赖
echo "📦 检查Python依赖..."
python3 -c "import flask, flask_sqlalchemy" 2>/dev/null || {
    echo "⚠️  缺少依赖，正在安装..."
    pip install flask flask_sqlalchemy chardet -q
    echo "✅ 依赖安装完成"
}
echo "✅ 依赖检查通过"

# 初始化数据库（如果不存在）
if [ ! -f "novel.db" ]; then
    echo ""
    echo "🔨 首次运行，初始化数据库..."
    python3 deploy/init_database.py
else
    echo "✅ 数据库文件已存在，跳过初始化"
fi

# 启动应用
echo ""
echo "🚀 启动应用 (模式: $MODE)..."
echo "🌐 访问地址: http://127.0.0.1:5000"
echo ""

python3 run_server.py "$MODE"