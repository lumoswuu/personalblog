# Lumos 个人站 · 技术路线与部署手册

| 项 | 内容 |
|---|---|
| 文档版本 | v1.0 · 2026-12-04 |
| 项目根目录 | 本地：`C:\Users\18059\Documents\Trae-CN\temp_20261204_01`<br>服务器：`/opt/lumosblog` |
| 域名 | `www.lumoswu.xyz` / `lumoswu.xyz`（已解析到 `123.56.89.185`） |
| 服务器 | 阿里云 ECS，2 核 2G，北京地域 |
| 当前状态 | 代码骨架完成并通过本地验证，**尚未上服务器** |
| 原站点 | WordPress + Nginx，仅 HTTP（443 未开放），重装系统时一并清除 |

---

## 1. 目标与范围

把 `lumoswu.xyz` 从一个 WordPress 博客，改造成一套自己写的全栈站点，同时满足三件事：

1. **展示**：项目集、技术栈、简历下载，支撑求职。
2. **知识/经验存储**：分类笔记、标签、全文检索。
3. **博客发布**：Markdown 写作、归档、RSS。

技术选型的第一原则是**与简历和毕设同栈**，不是选最新最潮的：

- 毕设已用 Vue 3 + OpenLayers + Django + PostgreSQL → 站点复用同一套，一份投入两处产出。
- 简历里"能独立完成小型系统的开发与部署"目前没有证据 → 自建站 + Docker + HTTPS + CI/CD 就是证据。
- GIS 岗最缺可交互成果 → 后续把渔场适宜性分析做成站内图层 Demo。

**明确不做**：K8s、微服务、Redis、Celery、消息队列。2C2G 单机个人站点用不到，加上去只会拖慢交付。

---

## 2. 技术栈与版本

| 层 | 选型 | 版本 | 选它的理由 |
|---|---|---|---|
| 前端框架 | Nuxt | 4.7.1 | 就是 Vue 3，简历可写 Vue 3；自带 SSR 与 SEO |
| 前端语言 | TypeScript | 5.9 | 简历目前缺这项，站点里真用一遍 |
| 构建 | Vite / Nitro | 随 Nuxt | 产物自带运行时，镜像里不需要 node_modules |
| 后端 | Django | 5.2.20 LTS | 与毕设一致，Admin 直接当 CMS |
| API | Django REST Framework | 3.18.3 | 只读接口，够用 |
| 驱动 | psycopg | 3.3.9 | Django 5 推荐的 PG 驱动 |
| 数据库 | PostgreSQL + PostGIS | 16-3.4 | 与毕设一致；PostGIS 是 GIS 岗硬加分 |
| Markdown | Python-Markdown | 3.11.4 | 服务端渲染，前端不引 XSS 风险 |
| WSGI | Gunicorn | 27.0.1 | 2 worker × 2 thread，适配 2 核 |
| 反向代理 | Nginx | 1.27-alpine | 静态资源 + 反代 + HTTPS 终止 |
| 编排 | Docker Compose | v2 plugin | 单机四容器，足够 |
| 镜像仓库 | 阿里云 ACR | — | 国内拉取快 |
| CI | GitHub Actions | — | 在云端构建，服务器只 pull |

---

## 3. 架构

```
                    访客浏览器
                         │ 80 / 443
                         ▼
        ┌────────────────────────────────────┐
        │  阿里云 ECS · Docker Compose        │
        │                                    │
        │   ┌──────────────────────────┐     │
        │   │ nginx                    │     │
        │   │ HTTPS / 静态 / 反向代理    │     │
        │   └───────┬──────────┬───────┘     │
        │           │ /        │ /api/ /admin│
        │           ▼          ▼             │
        │   ┌───────────┐  ┌──────────────┐  │
        │   │ web:3000  │  │ api:8000     │  │
        │   │ Nuxt SSR  │─▶│ Django + DRF │  │
        │   └───────────┘  └──────┬───────┘  │
        │                         ▼          │
        │                  ┌──────────────┐  │
        │                  │ db:5432      │  │
        │                  │ PostgreSQL   │  │
        │                  │ + PostGIS    │  │
        │                  └──────────────┘  │
        └────────────────────────────────────┘
```

关键设计点：

1. **SSR 走内网**。Nuxt 服务端渲染时直连 `http://api:8000/api`，浏览器端走 Nginx 的 `/api` 反代。同一份代码两端都能取数据，且不暴露内网地址。
2. **静态文件三处分离**。Django 的 `/static/`（Admin 样式）、`/media/`（上传图）、Nuxt 的 `/_nuxt/`（构建产物）都由 Nginx 直接吐，不经过应用进程。
3. **服务器不构建**。2C2G 上跑 `npm run build` 会瞬间吃掉 1GB 以上内存，很可能把 PostgreSQL 挤到 OOM。所有镜像在 GitHub Actions 构建后推到 ACR，服务器只 `pull`。

---

## 4. 已完成工作

### 4.1 编排与部署

| 文件 | 作用 |
|---|---|
| `docker-compose.yml` | 四个服务（db / api / web / nginx）、三个命名卷（pgdata / static / media）、单网络 blognet、全部容器日志轮转 |
| `.env.example` | 全部环境变量模板，含注释 |
| `.gitignore` / `.gitattributes` | 忽略 `.env`、构建产物；强制脚本使用 LF 换行（否则 Linux 上 `bad interpreter`） |
| `deploy/init-server.sh` | 时区、2G swap、BBR、Docker（阿里云源）、git/curl |
| `deploy/deploy.sh` | 拉镜像、滚动重启、健康检查 |
| `deploy/issue-cert.sh` | acme.sh + 阿里云 DNS API 签泛域名证书并安装到 `./certs` |
| `deploy/backup.sh` | `pg_dump` 压缩备份，保留 7 天 |
| `deploy/create-superuser.sh` | 创建后台管理员 |

数据库调参已写进 compose 的 `command` 段（2G 机器必须改默认值）：

```conf
shared_buffers=256MB        effective_cache_size=768MB
work_mem=8MB                maintenance_work_mem=64MB
max_connections=50          random_page_cost=1.1
```

`random_page_cost=1.1` 是因为 ESSD 是 SSD，默认 4.0 会让查询规划器误判索引代价。

### 4.2 后端（`api/`）

| 文件 | 内容 |
|---|---|
| `Dockerfile` | python:3.12-slim + GEOS/PROJ/GDAL（GeoDjango 必需），非 root 无关，入口脚本自动迁移 |
| `entrypoint.sh` | 等数据库 → 生成迁移 → migrate → collectstatic → 启动 Gunicorn |
| `blog/settings.py` | 全环境变量注入；PostGIS 引擎；DRF 分页与权限；反向代理头；安全开关 |
| `blog/urls.py` | `/admin/`、`/api/health/`、内容 API |
| `content/models.py` | `Post`（文章）、`Tag`（标签）、`Project`（项目，含 `PointField` 空间字段） |
| `content/serializers.py` | 列表/详情序列化，正文在服务端渲染成 HTML |
| `content/views.py` | 只读接口，支持 `?tag=` `?q=` `?featured=` |
| `content/admin.py` | 中文后台，slug 预填，标签多选，项目带地图控件 |

接口清单：

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health/` | 健康检查，返回 `{"status":"ok"}` |
| GET | `/api/posts/` | 已发布文章，分页，支持 `tag` / `q` |
| GET | `/api/posts/<slug>/` | 文章详情，含 `content_html` |
| GET | `/api/projects/` | 项目列表，支持 `featured=1` |
| GET | `/api/tags/` | 全部标签（不分页） |

### 4.3 前端（`web/`，Nuxt 4 目录结构）

| 文件 | 内容 |
|---|---|
| `Dockerfile` | 两阶段构建，运行阶段只带 `.output` |
| `.npmrc` | 指向 npmmirror，国内安装与构建更快 |
| `nuxt.config.ts` | SSR、运行时配置（内网 API 与公开 API 前缀分离）、站点 head |
| `app/app.vue` | 顶部导航 + 页脚外壳 |
| `app/composables/useApi.ts` | 统一请求封装 + 全部 TS 类型 |
| `app/pages/index.vue` | 首页：简介、推荐项目、最近 5 篇文章 |
| `app/pages/posts/index.vue` | 文章列表 + 标签筛选（随 query 自动重新请求） |
| `app/pages/posts/[slug].vue` | 文章详情，`v-html` 注入服务端渲染的正文 |
| `app/pages/projects.vue` | 项目网格 |
| `app/assets/css/main.css` | CSS 变量 + 深色模式 |
| `public/favicon.svg` | 站点图标 |

### 4.4 CI/CD

`.github/workflows/build.yml`：push 到 `main` 且改动 `api/` 或 `web/` 时，用 buildx 并行构建两个镜像，打 `latest` 与 `github.sha` 双标签推到 ACR，开启 GitHub Actions 层缓存。

### 4.5 已验证项（实际执行过，非推断）

| 验证 | 方式 | 结果 |
|---|---|---|
| Django 配置与模型 | `manage.py check` | `System check identified no issues (0 silenced)` |
| Python 语法 | `python -m compileall api` | 通过 |
| YAML 语法 | `yaml.safe_load` | compose、workflow 均通过 |
| 编排引用完整性 | 自写脚本校验 depends_on / 卷 / 网络 / upstream | 通过 |
| 前端生产构建 | `npm run build` | 成功，Client 236.56 kB / Server 262.18 kB |
| SSR 端到端 | mock API + `node .output/server/index.mjs` | `/`、`/posts`、`/posts/<slug>`、`/projects` 全部 200 且渲染出数据 |

### 4.6 已发现并修复的缺陷

| 问题 | 后果 | 处理 |
|---|---|---|
| `nuxt.config.ts` 首行用 `#` 注释 | 构建直接失败 | 改为 `//` |
| upstream 写在 `blog.conf` 内 | 切 HTTPS 重命名该文件后 Nginx 起不来 | upstream 移到 `nginx.conf` 的 http 块 |
| CSS 放在 `web/assets/` | Nuxt 4 的 `~` 指向 `app/`，样式丢失 | 移到 `web/app/assets/` |
| 生产默认 Secure Cookie | 只有 HTTP 时后台登录不上 | 增加 `DJANGO_HTTPS` 开关 |
| `API_IMAGE` 内含 `:latest` | `deploy.sh` 传 sha 无法生效 | 拆成 `API_IMAGE` + `IMAGE_TAG` |
| CSRF 仅信任 https 源 | 首次 HTTP 部署后台登录 403 | 模板同时写入 http 与 https |

---

## 5. 后续工作

### P0 · 上线必做

| # | 任务 | 验收标准 |
|---|---|---|
| 1 | 初始化 Git 仓库并推到 GitHub | 仓库可访问，`.env` 未被提交 |
| 2 | 在 ACR 创建命名空间与两个仓库 | `blog-api`、`blog-web` 存在 |
| 3 | 配置 4 个 GitHub Secrets | Actions 构建成功，ACR 里能看到镜像 |
| 4 | 重装系统为 Alibaba Cloud Linux 3 | SSH 可登录，WordPress 已清除 |
| 5 | 运行 `init-server.sh` | `docker version` 正常，`swapon --show` 有 2G |
| 6 | 填 `.env` 并首次部署 | `http://<IP>/api/health/` 返回 ok |
| 7 | 创建管理员并发布第一篇文章 | 首页能看到文章 |
| 8 | 签发证书并切换到 HTTPS | 443 可访问，HTTP 自动跳转 |
| 9 | 提交自动生成的迁移文件 | `api/content/migrations/0001_initial.py` 进入仓库 |

### P1 · 上线后两周内

| 任务 | 说明 |
|---|---|
| WebGIS 交互 Demo | 新增 `/demo/fishery` 页，OpenLayers 加载毕设图层，替代"只能看截图" |
| 文章分页 | 列表目前固定 20 条，加页码或"加载更多" |
| 图片上传 | 目前封面只能填 URL；接 OSS 或 Django 文件字段 |
| SEO | `sitemap.xml`、`robots.txt`、RSS、OG 图 |
| 404 页面 | Nuxt 错误页 |
| Admin 写作体验 | Markdown 预览（`django-mdeditor` 或自写预览） |
| 监控 | 阿里云云监控 + 外网拨测 `/api/health/` |
| 自动部署 | Actions 增加 SSH 步骤，或保留手工 `deploy.sh`（更安全） |

### P2 · 有余力再做

- 知识库双链（笔记之间 `[[引用]]`）
- 全文检索升级（`tsvector` → Meilisearch）
- 评论（Waline，自托管）
- 阅读量统计
- 文章目录（TOC）前端联动

### 已知限制（当前版本）

1. **迁移文件未提交**，首次启动由 entrypoint 自动 `makemigrations`。生成后必须提交，否则后续改动会与线上表结构漂移。
2. **无自动化测试**。至少补 `Post` 的 slug 唯一性与 API 返回结构测试。
3. **中文 slug** 会被 URL 编码，可读性差但可用。介意就改拼音。
4. **无图片 CDN**，图片体积大时页面会慢；计划走 OSS。
5. **单点部署**，ECS 挂了站点就挂了，个人站可接受。

---

## 6. 部署详细步骤

> 以下命令在阿里云 ECS 上以 `root` 执行。假设仓库地址为 `git@github.com:<你的账号>/lumosblog.git`。

### 步骤 0：重装系统

ECS 控制台 → 实例 → **停止** → 更多 → 云盘和镜像 → 更换操作系统：

- 镜像：**公共镜像 → Alibaba Cloud Linux 3.2104 LTS 64 位**
- 系统盘：40G ESSD PL0（保持不变）
- 登录凭证：设置 root 密码或绑定密钥对（**请记下来，后面要用**）

> 注意：这是**重装系统**，不是释放实例。释放再买会换 IP，可能触发备案信息变更。重装后 IP 仍是 `123.56.89.185`。

### 步骤 1：安全组

入方向放行：

| 端口 | 授权对象 | 用途 |
|---|---|---|
| 22 | 你的公网 IP/32 | SSH（不要开 0.0.0.0/0） |
| 80 | 0.0.0.0/0 | HTTP / 证书验证 |
| 443 | 0.0.0.0/0 | HTTPS |

出方向默认全部允许即可。

### 步骤 2：登录并初始化

```bash
ssh root@123.56.89.185

# 拉代码（init-server.sh 会装 git，如果还没装先手动装）
dnf install -y git

git clone <仓库地址> /opt/lumosblog
cd /opt/lumosblog

bash deploy/init-server.sh
```

脚本会做四件事：设时区为 Asia/Shanghai、建 2G swap、开 BBR 与 `vm.swappiness=10`、装 Docker 并配镜像加速。

验证：

```bash
docker version
docker compose version
swapon --show          # 应看到 /swapfile 2G
sysctl net.ipv4.tcp_congestion_control   # 应为 bbr
```

### 步骤 3：创建 ACR 仓库

阿里云控制台 → 容器镜像服务 ACR → 个人实例（免费）。

1. 创建命名空间，例如 `lumoswuu`（全小写）。
2. 创建镜像仓库是**两屏向导**：
   - 第一屏：地域选 **华北2（北京）**（必须与 ECS 同地域）、命名空间、仓库名称 `blog-api`、类型 **私有**，点下一步。
   - 第二屏 **「代码源配置」必须选「本地仓库」**，不要选 GitHub。选 GitHub 会启用 ACR 自身构建，与 GitHub Actions 重复。选完点「创建镜像仓库」。
3. 同样方式创建 `blog-web`。
4. 进仓库详情页复制 **公网地址**。注意个人版实例给的是**专属域名**，形如 `crpi-xxxxxxxx.cn-beijing.personal.cr.aliyuncs.com/lumoswuu/blog-api`；`registry.cn-beijing.aliyuncs.com` 是旧版公共域名，不要把两者混用。
5. 左侧「访问凭证」设置**固定密码**，记下用户名（阿里云账号全名）与密码。

> 若误绑了 GitHub：绑定只多一条自动构建规则，不影响 `docker push`，到仓库设置里停掉规则即可。

### 步骤 4：配置环境变量

```bash
cp .env.example .env
vim .env
```

必须填的项：

| 变量 | 取值 |
|---|---|
| `API_IMAGE` | 步骤 3 复制到的 `blog-api` 公网地址（不带 tag） |
| `WEB_IMAGE` | 步骤 3 复制到的 `blog-web` 公网地址（不带 tag） |
| `DB_PASSWORD` | 强密码，别用默认 |
| `DJANGO_SECRET_KEY` | `openssl rand -base64 48` 的输出 |
| `DJANGO_ALLOWED_HOSTS` | 保持默认（已含两个域名与内网地址） |

其余保持默认即可。**`.env` 不要提交到 Git**，`.gitignore` 已忽略。

### 步骤 5：配置 GitHub Secrets

仓库 → Settings → Secrets and variables → Actions → New repository secret：

| Secret | 值 |
|---|---|
| `ACR_REGISTRY` | 你的 ACR 实例专属域名，如 `crpi-clxp7a2242xidcoi.cn-beijing.personal.cr.aliyuncs.com`（不带 `https://`，不带结尾 `/`） |
| `ACR_NAMESPACE` | `lumoswuu` |
| `ACR_USERNAME` | ACR 访问凭证里的用户名 |
| `ACR_PASSWORD` | ACR 访问凭证的固定密码 |

然后推送代码触发构建：

```bash
git add .
git commit -m "chore: init project skeleton"
git push origin main
```

到仓库 Actions 页看 `build-and-push` 是否绿。成功后 ACR 里应有两个仓库，各有 `latest` 与一条 sha 标签。

> 首次构建约 3–6 分钟，Django 镜像要装 GDAL/GEOS，体积较大属正常。

### 步骤 6：服务器登录 ACR 并启动

```bash
ssh root@123.56.89.185
cd /opt/lumosblog

docker login --username=<阿里云账号全名> crpi-clxp7a2242xidcoi.cn-beijing.personal.cr.aliyuncs.com
# 密码填步骤 4 的固定密码

bash deploy/deploy.sh
```

`deploy.sh` 会 `pull` → `up -d` → 等 5 秒 → 请求一次健康检查。

### 步骤 7：验证

```bash
docker compose ps
# 四个服务都应为 running，db 为 healthy

docker compose logs --tail=50 api
# 应看到 migrate、collectstatic 成功，gunicorn 已启动

curl http://127.0.0.1/api/health/
# {"status": "ok"}
```

外网访问 `http://www.lumoswu.xyz`，应看到首页。

### 步骤 8：创建管理员并发布第一篇文章

```bash
cd /opt/lumosblog
bash deploy/create-superuser.sh
```

访问 `http://www.lumoswu.xyz/admin/` 登录，在「文章」里新建：

- 标题：随便写
- Slug：**留空**，保存时自动生成
- 摘要：一句话
- 正文：Markdown
- 状态：**已发布**
- 发布时间：选当前时间

保存后回首页刷新，文章应出现在「最近文章」。若没有，检查状态是否为「已发布」。

### 步骤 9：启用 HTTPS

1. 阿里云 RAM → 创建用户 → 只授予 `AliyunDNSFullAccess` → 创建 AccessKey。
2. 写进 `.env`：

```bash
ALI_KEY=<AccessKey ID>
ALI_SECRET=<AccessKey Secret>
ACME_EMAIL=你的邮箱
```

3. 签发并安装证书：

```bash
cd /opt/lumosblog
bash deploy/issue-cert.sh
```

4. 切换配置（脚本结束会再提示一次）：

```bash
mv nginx/conf.d/blog.conf nginx/conf.d/blog.http.bak
cp nginx/conf.d/blog.ssl.conf.example nginx/conf.d/blog.ssl.conf
docker restart lumos-nginx
```

5. 打开 `.env`，把 `DJANGO_HTTPS=1`，然后：

```bash
docker compose up -d api
```

6. 验证：

```bash
curl -I https://www.lumoswu.xyz     # 200
curl -I http://www.lumoswu.xyz      # 301 到 https
```

> 443 打不开时先查两处：安全组是否放行、容器是否 `running`。两处是独立的开关。
>
> 证书续期由 acme.sh 自动接管，不用手动换。

### 步骤 10：配置备份

```bash
crontab -e
```

加入：

```cron
0 3 * * * cd /opt/lumosblog && bash deploy/backup.sh >> backups/backup.log 2>&1
```

手动跑一次验证：

```bash
bash deploy/backup.sh
ls -lh backups/
```

恢复方式：

```bash
gunzip -c backups/lumosblog-YYYYmmdd-HHMMSS.sql.gz | \
  docker compose exec -T db psql -U lumos -d lumosblog
```

---

## 7. 上线检查清单

- [ ] 域名 A 记录仍指向 `123.56.89.185`
- [ ] 安全组只开 22/80/443
- [ ] `swapon --show` 有 2G
- [ ] `docker compose ps` 四服务全 running
- [ ] `curl http://127.0.0.1/api/health/` 返回 ok
- [ ] 首页、文章列表、详情、项目四页可访问
- [ ] 后台能登录，能发文章
- [ ] HTTPS 生效，HTTP 301 跳转
- [ ] `backups/` 有当天的 `.sql.gz`
- [ ] 迁移文件已提交到仓库
- [ ] `.env` 未出现在 Git 历史里

---

## 8. 排障手册

| 症状 | 先查 | 处理 |
|---|---|---|
| 站点 502 | `docker compose ps` | web 或 api 没起来；`logs web` / `logs api` |
| 首页 500，日志报 ECONNREFUSED | `logs web` | api 未 healthy，等 db 初始化完或看 api 日志 |
| 后台样式全丢 | `/static/admin/` 是否 404 | `docker compose exec api python manage.py collectstatic --noinput` |
| 后台登录后跳回登录页 | `DJANGO_HTTPS` 是否为 0 | 无 HTTPS 时必须为 0；有 HTTPS 时设为 1 并重启 api |
| 后台提交报 CSRF 403 | `DJANGO_CSRF_TRUSTED_ORIGINS` | 必须包含当前访问的协议与域名 |
| 迁移报 relation 不存在 | 迁移文件是否已提交 | 首次部署等 entrypoint 跑完；或手动 `exec api python manage.py makemigrations content` |
| 拉镜像超时 | `docker info` 看 registry mirrors | 配 `daemon.json` 的镜像加速，或换 ACR 同地域 |
| 容器被 OOM killed | `dmesg -T \| grep -i oom` | 确认 swap 已开；确认没有在服务器上构建前端 |
| Nuxt 页面中文乱码 | 响应头 charset | 已由 Nginx 透传，若改过配置检查 `charset utf-8` |

常用命令：

```bash
cd /opt/lumosblog
docker compose logs -f --tail=100 api
docker compose restart web
docker compose exec db psql -U lumos -d lumosblog   # 进数据库
docker stats --no-stream                            # 看内存占用
```

---

## 9. 日常运维流程

### 改前端或后端

```bash
# 本地
git add . && git commit -m "feat: xxx" && git push

# 等 Actions 构建完成，然后服务器
ssh root@123.56.89.185
cd /opt/lumosblog
bash deploy/deploy.sh <新的 sha 前 7 位>
```

### 只改内容（发文章）

不用发布，直接在 `/admin/` 里写，即时生效。

### 回滚

```bash
bash deploy/deploy.sh <上一个可用的 sha>
```

镜像按 sha 打标签就是为了这个，`latest` 只是给手工部署用的。

### 改 Nginx 配置

```bash
vim nginx/conf.d/blog.conf
docker compose exec nginx nginx -t     # 先测语法
docker compose restart nginx
```

---

## 10. 简历可用的表述

> 以下三条是**做完并上线后**才能写的，不要提前写。

1. 独立设计并开发个人技术站点（lumoswu.xyz）：Vue 3 + TypeScript + Nuxt 前端，Django REST Framework + PostgreSQL/PostGIS 后端，支撑项目展示、知识库检索与 Markdown 博客发布。
2. 基于 Docker Compose 编排 Nginx / Gunicorn / PostgreSQL，配置 HTTPS 与反向代理，通过 GitHub Actions 构建镜像并推送阿里云 ACR，实现单机 ECS 上的持续交付。
3. 将 WebGIS 渔场适宜性分析封装为站内交互 Demo（OpenLayers 图层管理与渲染），支撑毕设成果的在线展示。

面试时能讲清楚的技术细节（这些才是区分度）：

- 为什么 2C2G 要把构建放到 CI：内存竞争与 OOM。
- 为什么 `random_page_cost=1.1`：SSD 随机读代价低。
- 为什么正文在服务端渲染 Markdown：避免前端引入 XSS 面。
- 为什么 SSR 走内网地址：不暴露内部服务，且省一次公网往返。

---

## 附录 A：环境变量说明

| 变量 | 必填 | 说明 |
|---|---|---|
| `API_IMAGE` / `WEB_IMAGE` | 是 | ACR 仓库地址，**不带 tag** |
| `IMAGE_TAG` | 否 | 默认 `latest`，部署时可用 sha |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | 是 | PostgreSQL 初始化参数，改后需重建卷 |
| `DJANGO_SECRET_KEY` | 是 | 泄露等于会话可伪造 |
| `DJANGO_DEBUG` | 是 | 生产必须 `0` |
| `DJANGO_ALLOWED_HOSTS` | 是 | 逗号分隔 |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | 是 | 必须含当前访问协议 |
| `DJANGO_HTTPS` | 是 | 无证书 `0`，有证书 `1` |
| `CERT_DIR` | 否 | 宿主机证书目录，默认 `./certs` |
| `DOMAIN` / `ACME_EMAIL` / `ALI_KEY` / `ALI_SECRET` | 签证书时 | ACME 与阿里云 DNS |

## 附录 B：端口与路径对照

| 位置 | 端口/路径 | 说明 |
|---|---|---|
| 宿主机 | 22 / 80 / 443 | 安全组需放行 |
| nginx 容器 | 80 / 443 | 对外入口 |
| web 容器 | 3000 | 仅内网 |
| api 容器 | 8000 | 仅内网 |
| db 容器 | 5432 | 仅内网 |
| Nginx | `/static/` → `/var/www/static` | Django 静态 |
| Nginx | `/media/` → `/var/www/media` | 上传文件 |
| Nginx | `/api/` → `api:8000` | 接口 |
| Nginx | `/admin/` → `api:8000` | 后台 |
| Nginx | `/` → `web:3000` | 页面 |
