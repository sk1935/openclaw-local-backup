#!/bin/bash
# API 中转站安全检测 - NAS 部署脚本
# 用法: ./deploy-nas.sh <NAS_HOST> <NAS_USER> <NAS_PASS> <PORT>
# 示例: ./deploy-nas.sh m.laolin.me admin Linjie1998. 18832

set -e

# 参数检查
if [ $# -ne 4 ]; then
    echo "用法: $0 <NAS_HOST> <NAS_USER> <NAS_PASS> <PORT>"
    echo "示例: $0 m.laolin.me admin Linjie1998. 18832"
    exit 1
fi

NAS_HOST=$1
NAS_USER=$2
NAS_PASS=$3
PORT=$4

WEB_DIR="/vol2/docker/relay-audit-web"
CONTAINER_NAME="relay-audit-web"

echo "=========================================="
echo "🚀 API 中转站安全检测 - NAS 部署"
echo "=========================================="
echo "NAS 主机: $NAS_HOST"
echo "端口: $PORT"
echo "目标目录: $WEB_DIR"
echo ""

# 1. 检查 sshpass
if ! command -v sshpass &> /dev/null; then
    echo "❌ sshpass 未安装"
    echo "macOS: brew install sshpass"
    echo "Linux: sudo apt-get install sshpass"
    exit 1
fi

# 2. 在 NAS 创建目录
echo "📁 创建目录..."
sshpass -p "$NAS_PASS" ssh -o StrictHostKeyChecking=no "$NAS_USER@$NAS_HOST" \
    "mkdir -p $WEB_DIR"

# 3. 上传文件
echo "📤 上传文件..."

echo "  - index.html"
cat web/index.html | sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
    "cat > $WEB_DIR/index.html"

echo "  - data-example.json"
cat web/data-example.json | sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
    "cat > $WEB_DIR/data.json"

# 4. 检查容器是否已存在
echo "🐳 检查 Docker 容器..."
CONTAINER_EXISTS=$(sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
    "docker ps -a --filter name=$CONTAINER_NAME --format '{{.Names}}'" || echo "")

if [ "$CONTAINER_EXISTS" == "$CONTAINER_NAME" ]; then
    echo "  - 容器已存在，停止并删除..."
    sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
        "docker stop $CONTAINER_NAME && docker rm $CONTAINER_NAME"
fi

# 5. 创建容器
echo "🚀 创建并启动容器..."
sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
    "docker run -d \
        --name $CONTAINER_NAME \
        -p $PORT:80 \
        -v $WEB_DIR:/usr/share/nginx/html:ro \
        --restart unless-stopped \
        nginx:alpine"

# 6. 检查容器状态
echo "✅ 检查容器状态..."
sleep 2
CONTAINER_STATUS=$(sshpass -p "$NAS_PASS" ssh "$NAS_USER@$NAS_HOST" \
    "docker ps --filter name=$CONTAINER_NAME --format '{{.Status}}'" || echo "")

if [ -z "$CONTAINER_STATUS" ]; then
    echo "❌ 容器启动失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ 部署完成！"
echo "=========================================="
echo "访问地址: http://$NAS_HOST:$PORT"
echo "容器状态: $CONTAINER_STATUS"
echo ""
echo "📝 后续操作："
echo "1. 运行检测：python3 scripts/api-relay-audit.py --key <KEY> --url <URL>"
echo "2. 提取数据：python3 scripts/extract-audit-details.py"
echo "3. 同步数据："
echo "   cat data.json | sshpass -p '$NAS_PASS' ssh $NAS_USER@$NAS_HOST 'cat > $WEB_DIR/data.json'"
echo "   cat report.md | sshpass -p '$NAS_PASS' ssh $NAS_USER@$NAS_HOST 'cat > $WEB_DIR/audit-example.md'"
echo ""
