#!/usr/bin/env bash
# 首次部署后创建后台超级用户。用法：bash deploy/create-superuser.sh
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose exec api python manage.py createsuperuser
