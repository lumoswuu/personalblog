#!/usr/bin/env bash
# 拉取镜像并滚动重启。服务器上不构建镜像，避免 2C2G 内存被打爆。
# 用法：bash deploy/deploy.sh [镜像标签]
set -euo pipefail

cd "$(dirname "$0")/.."

TAG="${1:-latest}"

if [ ! -f .env ]; then
  echo "缺少 .env，请先复制 .env.example 并填写" >&2
  exit 1
fi

echo "==> 拉取镜像 tag=${TAG}"
IMAGE_TAG="$TAG" docker compose pull

echo "==> 启动/更新容器"
IMAGE_TAG="$TAG" docker compose up -d --remove-orphans

echo "==> 清理旧镜像"
docker image prune -f >/dev/null

echo "==> 当前状态"
docker compose ps

echo "==> 健康检查"
sleep 5
curl -fsS http://127.0.0.1/api/health/ && echo "" || {
  echo "接口健康检查失败，查看日志：docker compose logs --tail=80 api" >&2
  exit 1
}
