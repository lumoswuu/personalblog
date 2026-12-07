#!/usr/bin/env bash
set -euo pipefail

# 等待数据库就绪，最多 60 次 * 2s
echo "[entrypoint] waiting for postgres..."
for i in $(seq 1 60); do
  if python -c "import socket,sys,os; s=socket.create_connection((os.environ['DB_HOST'], int(os.environ['DB_PORT'])), timeout=2); s.close()" 2>/dev/null; then
    echo "[entrypoint] postgres is up"
    break
  fi
  if [ "$i" -eq 60 ]; then
    echo "[entrypoint] postgres not reachable after 120s, abort" >&2
    exit 1
  fi
  sleep 2
done

# 首次启动时生成初始迁移；生成后建议把 content/migrations/*.py 提交到仓库
echo "[entrypoint] preparing migrations..."
python manage.py makemigrations content --noinput

echo "[entrypoint] running migrations..."
python manage.py migrate --noinput

echo "[entrypoint] collecting static files..."
python manage.py collectstatic --noinput

exec "$@"
