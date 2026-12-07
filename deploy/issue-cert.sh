#!/usr/bin/env bash
# 用 acme.sh 通过阿里云 DNS API 签发泛域名证书，并复制到 ./certs 供 Nginx 使用。
# 用法：bash deploy/issue-cert.sh
#
# 前置：在阿里云 RAM 创建 AccessKey，并授予 AliyunDNSFullAccess 权限。
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "缺少 .env" >&2
  exit 1
fi

# shellcheck disable=SC1091
set -a; . ./.env; set +a

: "${DOMAIN:=lumoswu.xyz}"
: "${ACME_EMAIL:?请在 .env 中设置 ACME_EMAIL}"
: "${ALI_KEY:?请在 .env 中设置 ALI_KEY}"
: "${ALI_SECRET:?请在 .env 中设置 ALI_SECRET}"

if [ ! -d "$HOME/.acme.sh" ]; then
  echo "==> 安装 acme.sh"
  curl -fsSL https://get.acme.sh | sh -s email="$ACME_EMAIL"
fi

export Ali_Key="$ALI_KEY"
export Ali_Secret="$ALI_SECRET"

echo "==> 签发证书（DNS 验证，无需开放 80 端口）"
"$HOME/.acme.sh/acme.sh" --issue --dns dns_ali \
  -d "$DOMAIN" -d "www.$DOMAIN" --keylength ec-256 --force

echo "==> 安装证书到 ./certs"
mkdir -p certs
"$HOME/.acme.sh/acme.sh" --install-cert -d "$DOMAIN" --ecc \
  --fullchain-file "$PWD/certs/fullchain.pem" \
  --key-file "$PWD/certs/privkey.pem" \
  --reloadcmd "docker restart lumos-nginx"

cat <<'EOF'

证书已就绪。启用 HTTPS：
  1. mv nginx/conf.d/blog.conf nginx/conf.d/blog.http.bak
  2. cp nginx/conf.d/blog.ssl.conf.example nginx/conf.d/blog.ssl.conf
  3. docker restart lumos-nginx
  4. 确认安全组已放行 443

EOF
