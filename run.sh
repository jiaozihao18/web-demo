#!/bin/bash
# 启动脚本

echo "正在启动商品推荐系统 Demo..."
echo ""

# 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "错误: 未找到 config.yaml 配置文件"
    echo "请先创建并配置 config.yaml 文件"
    exit 1
fi

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo "错误: 未找到 Python"
    exit 1
fi

# 运行应用
echo "启动 FastAPI 服务器..."
python -m backend.main

