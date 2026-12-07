#!/usr/bin/env bash
# 阿里云 ECS 首次初始化：Alibaba Cloud Linux 3 / 2C2G
# 用法：sudo bash deploy/init-server.sh
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "请用 root 或 sudo 执行" >&2
  exit 1
fi

echo "==> 设置时区"
timedatectl set-timezone Asia/Shanghai

echo "==> 创建 2GB swap（2C2G 必备，防止构建与数据库被 OOM 杀死）"
if [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=2048
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
else
  echo "swapfile 已存在，跳过"
fi

echo "==> 开启 BBR 与内存相关内核参数"
cat > /etc/sysctl.d/99-lumosblog.conf <<'EOF'
net.core.default_qdisc = fq
net.ipv4.tcp_congestion_control = bbr
vm.swappiness = 10
vm.overcommit_memory = 1
EOF
sysctl --system >/dev/null

echo "==> 安装 Docker（阿里云镜像源）"
dnf install -y dnf-utils git curl >/dev/null
dnf config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo
dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

mkdir -p /etc/docker
cat > /etc/docker/daemon.json <<'EOF'
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "10m", "max-file": "3" },
  "registry-mirrors": ["https://docker.m.daocloud.io"]
}
EOF

systemctl daemon-reload
systemctl enable --now docker

echo "==> 准备应用目录"
mkdir -p /opt/lumosblog

cat <<'EOF'

完成。后续步骤：
  1. git clone <仓库地址> /opt/lumosblog  (目录为空，可以直接 clone)
  2. cd /opt/lumosblog && cp .env.example .env，填写真实值
  3. 安全组放行 22 / 80 / 443
  4. docker login --username=<阿里云账号> registry.cn-beijing.aliyuncs.com
  5. bash deploy/deploy.sh
  6. bash deploy/issue-cert.sh 签发证书

EOF
