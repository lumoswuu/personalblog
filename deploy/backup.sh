#!/usr/bin/env bash
# 每日备份 PostgreSQL，保留 7 天。可加到 crontab：
#   0 3 * * * cd /opt/lumosblog && bash deploy/backup.sh >> backups/backup.log 2>&1
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "缺少 .env" >&2
  exit 1
fi

# shellcheck disable=SC1091
set -a; . ./.env; set +a

STAMP="$(date +%Y%m%d-%H%M%S)"
OUT_DIR="backups"
OUT_FILE="${OUT_DIR}/lumosblog-${STAMP}.sql.gz"

mkdir -p "$OUT_DIR"

echo "[$(date '+%F %T')] 开始备份 -> ${OUT_FILE}"
docker compose exec -T db pg_dump -U "$DB_USER" -d "$DB_NAME" --no-owner | gzip > "$OUT_FILE"

echo "[$(date '+%F %T')] 清理 7 天前的备份"
find "$OUT_DIR" -name 'lumosblog-*.sql.gz' -mtime +7 -delete

echo "[$(date '+%F %T')] 完成，当前备份："
ls -lh "$OUT_DIR"/lumosblog-*.sql.gz | tail -5

# 如需上传到 OSS，安装 ossutil 后取消下面注释：
# ossutil cp "$OUT_FILE" oss://your-bucket/backups/ --update
