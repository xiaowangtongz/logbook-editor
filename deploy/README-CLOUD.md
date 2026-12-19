# 航海日志 v2.0 · 云端安全部署手册

> **v2.4.2（2026-12-19）**：主题「千帆竞发」融入 live.js 运行时刊头/实时稿箱饰带、archive.template.html 卷首/时间线/页脚、nav.js 访客目录底部，健康版本2.4.2。仅更新应用模板与版本并重启，未改 Nginx、真实数据、site/index.html/archive 成品或 ICP；生产回归14/14。
>
> **v2.4（2026-12-19）**：已上线公开「航海档案室」`/archive`。应用备份 `/opt/logbook/app-v2.3-backup.tar.gz`；新增 `/opt/logbook/archive`（root:root只读，`manifest.json` 与 `issue-01/02/03/index.html`），由 `desk_server --archive-dir` 默认指向 `/opt/logbook/archive`（即站点目录上一级/archive）。归档内容从 `submission/archive-room` 部署；更新应用或档案无需改 Nginx。真实 `day-01.json` 哈希保持 `af4c96be…72a91e` 未动。
>
> **v2.3（2026-12-19）**：已上线出刊质检徽章与今日战报复制，应用备份 `/opt/logbook/app-v2.2-backup.tar.gz`。`/opt/logbook/site/quality.json` 保存当前第三期真实校验清单（8卡/19条逐字通过/0错0警，引擎标为离线快速模板非大模型）；快速入册自动重写并备份它。**已完成 Spark-X2.6 High 原生精修并替换最终公网第三期**（主题七灯未熄，一艇新来；T09 海豚·浪尖小喵；旧7卡完全原样）；`site/index.html`、`edition.json`、`archive-current.json`、`quality.json` 同步替换，quality 已标 `astudio_spark_x26`。旧模板版留档 `data/editions/archive-03-quick-template.json` 与 `backups/issue03-quick-*`。
>
> **v2.2（2026-12-19）**：已上线一键快速入册；应用备份 `/opt/logbook/app-v2.1-backup.tar.gz`（前一版 `/opt/logbook/app-v2.0-backup.tar.gz`）。`/opt/logbook/site` 归 `logbook:logbook`（目录 755、文件 644）供独立服务原子发布自己的 `index.html` / `edition.json` / `archive-current.json`；`archive-current.json` 初始为第二期源数据。新一期与旧版备份写入 `/opt/logbook/data/editions/`（`archive-NN.json` 与 `backups/`）。真实 `day-01.json` 不属于发布覆盖对象，哈希保持原样。生产默认仍保留 T09 待入册，等待管理员在值班台确认点击「快速入册」。
>
> **v2.1（2026-12-19）**：已上线实时稿箱，云端版本 2.1；`/opt/logbook/site/edition.json` 为第二期入册名单（7张）。实时稿箱只读公开状态，新稿/新队3秒内显示但不公开原文；正式 AI 角色卡仍需 AStudio 出刊更新 H5+edition.json。生产数据 `day-01.json` 哈希更新前后一致，未被部署改动。
>
> **已部署状态（2026-12-18）**：统一公网入口 **https://xiao-wang-tz.cn:8443/**，ECS `8.153.206.89`（Ubuntu 22.04，Python 3.10.12）。独立 systemd 服务 `logbook-desk` → `127.0.0.1:18787`；新增 Nginx `sites-available/logbook` 仅监听8443并复用既有证书，旧 `yideng`/`lingxi` 配置未改。ECS 安全组与服务器 UFW 各新增一条 TCP8443 允许规则。管理员口令只保存在本机 `_cloud_secret/admin-password.txt` 与服务器 `/opt/logbook/logbook.env`（600）。下文保留为维护/重建说明。

> 目标：公网与本地同一套功能；**只新增独立站点，不碰云服务器上已有的两个网站、目录、数据库、端口或证书**。部署前必须先只读检查端口与现有 Web 服务配置。

## 架构

```
手机 / 电脑浏览器
      │ HTTPS 443（已有 Nginx/Caddy 新增一个独立 server_name 或独立端口）
      ▼
127.0.0.1:18787  ← 新建：logbook-desk.service（仅监听回环，不对公网开端口）
      │
      ├─ 公开：/ 第二期样刊 · /submit · /cheer · /api/state · /api/submit · /api/cheer · /nav.js · /admin/login
      └─ 需管理员 Cookie：/hub · /desk · /show · /api/desk · /api/export · /api/teams · /api/qr.png · DELETE /api/submissions/*
```

- 应用目录：`/opt/logbook/app`（只放源码与模板，不含用户数据）
- 数据目录：`/opt/logbook/data`（`day-01.json`，权限 700；独立于其他网站）
- 样刊：`/opt/logbook/site/index.html`（第二期原生版）
- 回环端口：`18787`（部署前用 `ss -lntp` 确认未占用；避开已有站点端口）
- 管理员口令只存在 `/opt/logbook/logbook.env`（权限 600），不写进仓库/命令行。

## 云端 v2.0 安全改动

- `--public-url https://你的域名`：二维码、分享地址、总目录链接统一使用公网地址，不再使用局域网 IP。
- `--public-url` 启用云端模式：即使请求来自本机/反代，`/desk`、`/hub`、`/show`、原文导出、队伍登记、二维码、撤回都必须带管理员会话 Cookie。
- 管理员登录：`/admin/login`，口令经 `hmac.compare_digest` 比较，成功发随机 256-bit 会话（内存保存 12h），Cookie 为 `HttpOnly; SameSite=Strict; Secure`。
- 登出服务端吊销；伪造/过期会话无效。
- 公开访客只看到投稿、应援、样刊与访客版导航；管理员登录后导航自动显示全部 6 项。
- 后端 `--host 127.0.0.1`，公网只通过 HTTPS 反代进入。

## 仍建议加的反滥用措施（公网运行前）

- 在现有 Nginx 对新域名/路径配置 `limit_req`：`/api/submit` 每 IP 约 6–12 次/分钟，`/api/cheer` 约 30–60 次/分钟，`/api/admin/login` 约 5–10 次/分钟，并限制请求体 64KB。
- 管理员口令使用 20+ 位随机值；若站点可能被持续攻击，建议加 Cloudflare 或云厂商 WAF。
- 数据目录定期备份；应用内存会话在重启后失效，需要重新登录（正常行为）。
- 云端 v2.0 仍是单进程 Python 服务；足够单场活动使用，不要当大型多租户 SaaS。

## 部署时只读检查（SSH 恢复后先执行）

```bash
hostname; cat /etc/os-release | head -3; python3 --version
ss -lntp                         # 记录现有两个网站端口，不触碰其进程
ps -eo pid,comm,args | grep -E 'nginx|caddy|apache|httpd' | grep -v grep
nginx -T 2>/dev/null | head -80  # 如使用 Nginx，先备份再新增独立 conf，不重写旧配置
ls -la /etc/nginx/sites-enabled /etc/nginx/conf.d 2>/dev/null
```
