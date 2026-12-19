# 航海日志 · Logbook Editor

> 给每支熬夜的队伍，写一张会被转发的角色卡。现在它不止会「出刊」——还会现场收稿。

> **HackFlows S1 参赛提交包**：读官方《选手赛题与攻略精选版》后的对齐结论、一页案例卡、无剪辑录屏脚本、AStudio 原生实跑手册在 [`submission/`](submission/)。**主线：Agent 赛道 · 开放选题；立刻在 AStudio 原生实跑并保留轨迹，12/19 18:30 硬截止前按攻略先交保底版。** 不再继续堆本地小功能。
>
> **最新实跑**：已在 AStudio 桌面端选用 `Spark-X2.6 High` 原生加载 `logbook-editor`，把真实试投 T08 写入第二期：**7 张角色卡、18 条引文逐字通过、0 错误 0 提醒**。新一期已公开发布并验证：[航海日志 · 第二期（公开访问）](https://astudio-site-prod.xfyun.cn/artifact/proj_01a28841d0601f98d753/index.html)。证据与产物在 [`submission/native-run/`](submission/native-run/) 与 [`submission/evidence/`](submission/evidence/)。

**v2.3 更新：出刊质检徽章＋值班台「▤ 复制今日战报」。** 公开样刊实时稿箱的「此刻在刊」下方现在显示真实校验结果徽章：最终公网第三期已由 **Spark-X2.6 High 原生精修**，徽章实际显示 `出刊质检：8 张角色卡 · 19 条高光引语逐字通过 · 0 错误 / 0 提醒 · Spark-X2.6 · AStudio 原生精修`；离线模板的「非大模型」标识仅保留给快速入册兜底，不冒充 AI。质检清单来自真实 `validate_archive.py` 输出，存 `quality.json`，`/api/state` 的 `edition.quality` 只读下发；每次快速入册自动重算、写入并备份旧清单，不匹配当前期号则忽略。值班台「来稿流水」右上新增 **▤ 复制今日战报**：一键生成不含原文的纯文本战报（时间、报名/交稿/覆盖、待催队伍、在刊期号与角色、出刊质检与引擎、人气灯塔榜前3、最新来稿回执、样刊与投稿链接），可直接发群或留作复盘。

**v2.2 更新：值班台「✦ 快速入册」一键功能已上线。** 管理员登录后，待入册新队所在行（如现在的 T09）出现金色「✦ 快速入册」按钮。点击后确认框明确说明：使用**离线化身谱＋确定性模板**生成完整角色卡（不是 Spark/AI 创作），高光引语会公开原文片段请先审核授权。确认后服务端在锁内完成：沿用上一期全部旧卡原样不变 → 为新队选海洋化身/呼号/座右铭/标签/趣味六维 → 高光只从该队投稿原文逐字摘取 → 生成下一期 archive（期号+1，meta/卡片标记 `quick_template` 并在故事/主编手记明确说明模板脑补）→ 真实验证器校验并构建新 H5（同时自动写 edition.json）→ 备份旧线上文件与新 archive 到数据目录 `editions/` → 同目录原子替换公网样刊、edition 与当前 archive。成功后实时稿箱的「待入册」自动清空、在刊卡数+1、值班台徽标/按钮消失；同一队重复点击被拒不会重复加卡，非管理员调用401，失败不会半发布。**当前生产仍保留第二期与 T09 待入册，等主人在控制台亲手点按钮体验。**

**v2.1 更新：公网样刊实时同步「实时稿箱」已上线。** 公网首页 `https://xiao-wang-tz.cn:8443/` 现在每 3 秒读取云端公开状态：右下角悬浮入口显示「新入港 · 待入册 N」；点击滚动到「新入港的船，先在这里亮个相」实时稿箱，显示已报名/已交稿/稿件数、当前在刊期号与已入册卡数、**待入册新队**（队号、队名、已收稿数、最后来稿时间）、最新抵达稿件回执（稿号/队号/队名/时间）。**只公开回执信息，不展示未入刊原文、选题或模型生成内容**。在刊角色名单来自样刊同目录 `edition.json`（`build_page.py` 出刊时自动同步写入）；新交稿或新队出现时自动更新并发光提醒，无需刷新；模块滚入视野时悬浮入口自动收起避免遮挡。编辑部值班台同步给已交稿但尚未入册的新队加 `✦ 待入册 · 新队` 徽标，便于决定下一期入册。角色卡本身仍需编辑部正式出刊，不会未经审核自动生成/公开。截图见 `preview/v21-live-top.webp`、`preview/v21-live-inbox.webp`。

**v2.0 已上线云服务器：统一公网入口 https://xiao-wang-tz.cn:8443/ 。** 手机流量/任意网络可访问同一套 v2.0：公开访客看第二期样刊、投稿、应援；管理员登录 `/admin/login` 后可用总目录、值班台、投屏、原文/导出、二维码、加队、撤回。二维码与分享链接已自动使用该 HTTPS 地址。旧的 AStudio 静态第二期保留为历史快照；完整的动态功能以本云端地址为准。部署在阿里云 ECS（Ubuntu22.04，独立 systemd 服务 `logbook-desk` 仅监听127.0.0.1:18787，由 Nginx 新增独立端口8443反代）；旧站 `yideng`/`lingxi` 配置校验和未变、仍200。 新增 `--public-url https://你的域名`、`--admin-password`（或 `LOGBOOK_ADMIN_PASSWORD` 环境变量）。设置公网地址后，二维码/分享链接/总入口全部改用公网地址；`/desk`、`/hub`、`/show`、`/api/desk`、`/api/export`、`/api/teams`、`/api/qr.png`、稿件撤回全部要求管理员登录，不再因反向代理来自回环而误放行。`/admin/login` 使用口令常数时间比较 + 随机会话 Cookie（HttpOnly、SameSite=Strict、HTTPS 下 Secure、12 小时过期、登出服务端吊销）。投稿、应援、样刊、状态保持公开；管理员登录后统一目录自动切到完整 6 项管理视图。**未设置 `--public-url` 时仍是原来的本机/局域网模式**，行为不变。本地已把根样刊切到第二期原生版 `submission/native-run/site/index.html`，与公网发布内容一致；部署步骤见 [`deploy/README-CLOUD.md`](deploy/README-CLOUD.md)。

**v2.3 质检与战报验证：**
- 本地 v2.3：快速入册第三期自动写 `quality.json`（8卡/19引文/0错误0提醒，引擎如实为非大模型模板），`/api/state.edition.quality`公开可读；继续投测试队并一键入册第四期后质检自动更新为9卡、旧第三期质检备份为 `backups/issue03-quality.json`；测试共13/13通过。`desk` 前端脚本语法检查通过，战报生成只读已加载的desk快照，**不读取/输出raw_text原文**，只含回执队号队名稿号时间。
- 已部署生产 v2.3，application备份 `/opt/logbook/app-v2.2-backup.tar.gz`；`site/quality.json` 依据真实validator独立复验生成（8卡、19条逐字通过、0错0警告），与既有H5/edition/archive分开保存。仅重启`logbook-desk`；部署前后生产数据哈希同为`af4c96be…72a91e`（今日真实数据已因主人点入册/点灯早于部署更新），未被部署改动。公网回归11/11通过：v2.3、第三期8卡、quality字段准确、live.js含徽章渲染、管理员值班台含复制战报/一键入册，旧站仍200。
- **Spark-X2.6 原生精修第三期（P0，已完成并上线 13:48）**：主人重开 AStudio 后，在真实界面确认模型为 **Spark-X2.6 / High / 完全访问** 并提交仅本机的精修任务，约4分钟后 AStudio 原生产出归档、H5、edition（产物面板3项，截图见 `submission/evidence/astudio-v23-refine-t09.webp`）。最终第三期主题 **「七灯未熄，一艇新来」**；T09 被 Spark 重新创作为 **海豚（dolphin）· 呼号「浪尖小喵」· 称号「跃浪小甜心」**，座右铭「浪再急，也要把心动的人带回港。」，六维 续航66/手速92/脑洞88/稳健56/整活94/团魂86，勋章「逐浪心动勋章」、第三章《心动先靠岸，再谈远航》、明日悬念俱全，`generated_by=astudio_spark_x2.6`、`editorial_engine=Spark-X2.6 · AStudio 原生精修`，完全移除模板标记；高光引语使用 S08 原文中更得体的逐字子串「让王子晨当我的男朋友」，source_id=S08，不新增事实，剧情明确为浪漫化脑补。**原七张卡与新卡对照 archive-02、模板版逐字段完全相等（零改动）**；独立复验 `8张角色卡、19条逐字通过、0错误0提醒`，H5静态自包含2段内联脚本无外链。检查过程中发现第一次CUA截图空白是自有Chrome旧标签未刷新/过渡态，重新无缓存导航实拍正常，DOM确认显示新主题、T09新卡与质检徽章，不是产物故障。
- 已原子替换生产 `site/index.html`、`edition.json`、`archive-current.json`、`quality.json`（owner logbook:logbook 644），并归档 `data/editions/archive-03.json`；旧模板版完整留档 `data/editions/archive-03-quick-template.json` 与 `backups/issue03-quick-{index.html,edition.json,archive.json,quality.json}`。仅替换本次自己的四个静态产物，未重启服务/未改 Nginx/旧站/真实数据；生产 `day-01.json` 哈希前后同为 `af4c96be…72a91e`，仍9队/8稿/10灯。公网回归13/13通过；真实 Chrome 实拍 `preview/v23-live-quality-spark.webp` 与 `preview/v23-spark-top.webp`，实时稿箱显示第三期8卡、Spark质检徽章、待入册清空「均已入册」。最终产物副本在 `submission/refined-03/`；真实导出/中间件在已忽略的 `refine/`，不会进公开仓库。

**v2.2 一键快速入册验证：**
- 纯引擎用云端真实最新数据离线试生成：上期 archive-02 → 第03期「第三期」共8卡；T09「小男娘喵喵喵」被稳定选为**章鱼 · 八腕新星 · 八爪全能王**，高光引文逐字取自 S08、`generated_by=quick_template_v1`，旧7卡完全不变；validator **8张卡、19条引文逐字通过、0错误0提醒**；`build_page.py` 自动写 edition；其 HTML 与既有第二期重构建输出字节一致回归通过。
- 在云端生产数据的**独立副本**上跑完整接口（真实云端 day-01 哈希不变）：管理员登录后 `POST /api/editor/quick-induct {team_id:"T09"}` → 200 `{mode:"quick_template",issue_no:3,issue_label:"第三期",added:[T09章鱼],card_count:8,verified_quotes:19,warnings:0}`；公开 state 立即变第三期、8卡含T09、待入册清空；原 stats 9队/8稿/9灯不变、原 day-01.json SHA-256 完全一致；旧卡7张严格相等；新 H5 含新卡、edition.json同步8人；`data/editions/archive-03.json` 与旧版3份备份生成。非法队伍（已入册T01、未知T99、未交稿T07、缺失/类型错误）全部400且保持第二期不变；匿名401；重复点击400不再生成新期。真实 Chrome 通过 CUA 实拍按钮与确认框，按确定后状态变第三期8卡。测试发现并修复 Windows 临时目录权限兼容（工作目录改在数据目录内、产物校验后清理）。
- 已部署云端 v2.2：只更新 `/opt/logbook/app`（备份 `app-v2.1-backup.tar.gz`），将 `/opt/logbook/site` 所有权交给专用 `logbook` 服务账号以便原子发布它自己的 index/edition/archive（核验全部 W_OK）；`archive-current.json` 初始为第二期数据。仅重启 `logbook-desk`，Nginx/UFW/安全组/旧站未动；生产公网回归10/10：health v2.2、仍第二期7卡待入册T09、访客调接口401、登录值班台 HTML 含按钮和确认文案、旧站仍200。生产真实数据哈希更新前后仍 `07789269…41731`。**生产尚未替主人点击入册**，T09 当前仍等待，主人登录点一下即可。

**v2.1 实时稿箱验证：**
- 本地用云端生产数据的副本回归 **16/16**：v2.1；`/api/state`、`/api/desk` 带 edition（第02期/7张，名单 T01–T06、T08），生产记录的待入册集合精确等于 T09；公开状态无 raw_text；`/live.js` 仅注入根样刊且在 nav 前一次，不注入 submit/cheer/hub/desk/show；脚本只读公开字段，不读取原文/项目/不含外链。
- 真实 Chrome（via CUA）验收：在测试副本上 POST 新队「轻舟测试队」→ 返回 S09/T10；已打开的样刊无需刷新，3 秒轮询内实时横幅从 9/8/8变10/9/9，待入册由1变2，新稿出现在最新抵达首位；原文只在值班台可见，未出现在公网样刊 DOM/公开状态中。抓到并修复了第一次渲染时悬浮按钮节点引用范围错误（导致误报离线）和 IntersectionObserver 在首页误隐藏入口的问题，最终首页悬浮入口正常显示、滚到稿箱时自动收起。值班台长队名被新徽标挤压的问题也修复（pending 行自动两行布局）。
- 已上传 v2.1 仅更新 `/opt/logbook/app`（保留旧版 `/opt/logbook/app-v2.0-backup.tar.gz`），新增 `/opt/logbook/site/edition.json` 只读元数据；**只重启 `logbook-desk`**，Nginx 与旧站未动。生产 `/opt/logbook/data/day-01.json` SHA-256 更新前后完全相同 `07789269…41731`：仍9队/8已交/8稿/9灯。公网 `https://xiao-wang-tz.cn:8443/` 生产实拍确认实时稿箱显示 T09「小男娘喵喵喵」待入册、9/8/8、S08 回执时间，不含任何原文；页面静态源本身不内嵌 T09（完全动态注入）。旧站两个仍200。公网回归19项中1条初测误把“7 位航海者”当作静态字符串（它由原有前端脚本拼出），其余全部通过，内容与交互已由真实浏览器确认。

**v2.0 云端部署验证：**

- 公网独立 HTTPS 实测：`https://xiao-wang-tz.cn:8443/api/health` → 200 v2.0；`/` → 200、第二期原生 H5（含初航鲸、如我所书解集、S07 原话与访客流导航，无管理员标记）；`/submit`、`/cheer`、`/nav.js`、`/admin/login` 均 200。证书为既有 `xiao-wang-tz.cn` 证书，TLS 校验通过。
- 安全边界实测（42项中唯一初测差异只是把 341 字节的合法 PNG 错按 >500 字节断言；实际 Pillow 解码=PNG 264×264 P）：匿名访问 `/hub`、`/desk`、`/show` → 302 登录页；匿名 `/api/desk`、`/api/export`、`/api/qr.png`、`POST /api/teams`、`DELETE /api/submissions/S07` → 401；错误口令401；正确口令后 Cookie 同时含 HttpOnly/SameSite=Strict/Secure/Max-Age=43200，值为随机会话不含口令；管理员访问各页200且注入 organizer 目录标记；`/api/desk`、`/api/export` 均恰好7条真实投稿；二维码为合法 PNG；登出后旧 Cookie 遭服务端吊销401。
- 生产数据：云端 `/opt/logbook/data/day-01.json` 是部署时本机真实数据副本，8队/7稿/1待交、T08+T01–T04 共5盏灯；旧站及其他实例无改动。ECS 新增安全组入方向允许 TCP8443 来源0.0.0.0/0 描述 `Logbook HTTPS 8443 only`；服务器 UFW 仅新增 `8443/tcp ALLOW IN # Logbook-HTTPS-8443`（v4/v6），既有规则保持。`/etc/nginx/nginx.conf`、`sites-available/yideng`、`sites-available/lingxi` 的SHA-256前后逐字节一致；旧站 `https://xiao-wang-tz.cn/` 仍200「一灯」、`http://8.153.206.89/` 仍200「灵犀数码」。只 `reload` Nginx，无重启机器；新增 systemd 服务 enabled+active。
- 管理口令保存于本机忽略提交的 `_cloud_secret/admin-password.txt` 与服务器 `/opt/logbook/logbook.env`（600，logbook用户），不在文档/聊天/源码回显。云端为单机 Python 会话，重启服务后需重新登录。

**v1.6 更新：统一工作台目录 `/hub` ＋ 全站侧边抽屉。** 新增本机总览页 `/hub`：实时概况（队伍/已交/灯塔/覆盖率）+ 五张入口卡（值班台、投屏、应援墙、投稿页、样刊）。本地服务通过 `/nav.js` 自动为所有页面注入同一套 **Shadow DOM 侧边目录**（不污染原页面样式）：左下角「☰ 目录」或 `Alt+H` 呼出，Esc/点遮罩关闭，当前页高亮；投屏页用低干扰半透明按钮；手机局域网访客看到金色「入口」且只列 **写队志／点亮灯塔／看样刊** 三项，不会看到仅本机的管理入口。样刊源文件保持自包含不被改写，注入仅发生在本地 HTTP 响应层。

**v1.5 更新：现场人气应援「点亮灯塔」。** 新增手机应援墙 `/cheer`（局域网公开）：可给喜欢的每支队伍各点一盏灯，点亮后按钮变「已点亮」、金色火光反馈、计数实时更新，浏览器记住已点过的队；投屏页 `/show` 底部新增实时「人气灯塔榜」，显示前三名、各队灯数、全场总灯数，新灯到来会闪光；值班台每队显示 ✦ 灯数并新增「应援墙 ↗」入口。点灯数据独立存于 `day-01.json` 的 `cheers`，不污染投稿、校验、导出与稿号；旧数据自动兼容。**这是现场人气互动，不是专业评审投票**：仅客户端 localStorage 做每浏览器每队一次，无账号/防刷，不应用于正式评奖。

**v1.4 更新：现场投屏、稿件检索与撤回。** 新增本机投屏页 `/show`：巨大离线二维码 + 实时统计（每 2 秒刷新）+ 最新来稿滚动 + 全屏投影，可直接把笔记本接投影仪。值班台顶部加「投屏展示 ↗」；来稿流水加关键词搜索（队名/队号/稿号/项目/原文）与「只看每队最新主线」；每份稿件可「撤回」（仅本机、需确认、软删除到 `deleted_submissions`、稿号不复用、导出实时排除）。

**v1.3 更新：现场收稿有了离线二维码。** 值班台入口右侧直接显示手机投稿二维码缩略图，点开大图弹层，可复制链接或下载 PNG；每支队伍右侧另有「QR」按钮，生成已自动预填该队队名的专属二维码/链接，方便单独催稿或投给大屏。二维码由随技能内置的纯 Python `segno 1.6.6`（BSD-3-Clause）在本机 `/api/qr.png` 实时生成——不装包、不调用外网二维码服务、不在线也要能用。主持人电脑仍需在能跑收稿台的笔记本上；打不开时先查同一 WiFi 与 Windows 防火墙。

**v1.2 更新：投稿不再翻下拉名单，直接输入队名。** 输入框聚焦/键入会联想已报名队伍（队号、项目、已交/待交）；同名老队实时绿色识别、自动归队；全新队名即时提示将现场报名领队号。队名匹配忽略大小写、全半角、空格、标点、emoji，显示与归档保留第一次报名的正式队名。独立投稿页与样刊弹层同步升级，「再交一条」自动预填、回执区分「新队已报名 / 已自动归队」，离线投稿单也会本地识别并署正式队名。

**v1.1 起的整套投稿闭环**：队伍用手机交稿 → 本机值班台看进度、催稿、导出来稿 → Agent 写角色卡并逐字核验 → 刷新样刊看到自己的角色 → 点样刊里的「投一稿」继续补充。零生图、零外链，样刊离线可用；收稿台核心只用 Python 标准库，二维码组件已内置随包分发。

## 先看成品（虚构示例数据）

| 输入队名，聚焦/键入即联想已报名队伍 | 键入「三点水！」实时识别为 T04，项目沿用提示同步出现 |
|---|---|
| ![队名联想](preview/v12-suggest.webp) | ![自动归队](preview/v12-recognized.webp) |

| 全新队名：提示将以新队名现场报名，项目框切换为「给新队写…」 | 手机宽度：`?team=T07` 预填并识别待交稿队伍 |
|---|---|
| ![新队提示](preview/v12-new-team.webp) | ![手机识别](preview/v12-mobile-input.png) |

更多实拍：`preview/v12-submit-empty.webp`（桌面初始表单）、`preview/v12-receipt-existing.webp`（带空格标点队名交稿 → 回执「已按队名自动归队到 T03」）、`preview/v12-receipt-new.webp`（真实键入新队名交稿 → 回执「新队伍已现场报名 T06」）、`preview/desk-overview.webp`（v1.4 值班台：顶部有投屏展示入口、入口显示离线二维码缩略图、支持 `?team=队伍名` 预填）、`preview/v12-offline-draft.png`（离线 `#submit` 输入带空格标点的队名仍识别 T01，投稿单署正式队名）。v1.1 的图鉴墙 / 大屏巡礼 / 手机阅读 / 值班台详情截图仍保留：`preview/desktop-home.jpg`、`desktop-cards.jpg`、`spotlight-03.jpg`、`mobile-reading.png`、`desk-roster-feed.webp` 等；更早的 `submit-top.webp`、`submit-filled.webp`、`submit-success.webp`、`mobile-submit.png`、`offline-draft.webp` 为 v1.1 下拉名单界面留档。

**直接体验出刊成品**：双击 [demo/index.html](demo/index.html)（自包含单文件，无网络请求）。点任意角色卡或「▶ 大屏巡礼」；点「✍ 投一稿」在离线样刊里会走零上传的离线投稿单。

**直接体验收稿台**（任何 Python 3.10+ 的终端，不装包）：

```bash
python skill/logbook-editor/scripts/desk_server.py \
  --data-dir demo/desk-data --day 01 --event "HACKFLOWS S1" \
  --date 2026-12-18 --day-label "DAY 01 · OPEN" \
  --site demo/index.html --host 0.0.0.0 --port 8787
```

然后：本机打开 `http://127.0.0.1:8787/desk` 看值班台，`http://127.0.0.1:8787/show` 看投屏页，`http://127.0.0.1:8787/submit` 预览投稿页；同一 WiFi 的手机访问启动信息里打印的 `http://<局域网IP>:8787/submit`，想为队伍应援则打开 `http://<局域网IP>:8787/cheer`。按 `Ctrl+C` 停止。**演示数据为虚构示例**：初始是 7 支报名队（6 支已交 6 稿、1 支待交）；当前工作区的 `demo/desk-data/day-01.json` 保留了一条在本机投稿页真实试投的记录——T08「如我所书解集」（项目：航海日志）的 S07，所以现在统计为 8 支报名、7 支已交 7 稿、1 支待交；v1.5 实拍时又给 T08 点了一盏真实演示灯（`cheers:{"T08":1}`）。它属于试用记录，不要当真实赛果发布。

**推荐从总目录开始**：本机打开 `http://127.0.0.1:8787/hub`，五张入口卡一目了然；进入任意页面后左下角仍有「☰ 目录」侧边栏（`Alt+H` 也行）。

| v1.6 工作台总览 `/hub`：实时概况 + 五张入口卡 | 统一侧边目录：当前页高亮，六个入口一屏可见 |
|---|---|
| ![工作台总览](preview/v16-hub.webp) | ![管理员侧边目录](preview/v16-hub-drawer.webp) |

| 手机访客（局域网 IP）：只显示三个现场入口 | 本地样刊原有 H5 正常，只多一个「入口」抽屉 |
|---|---|
| ![手机访客目录](preview/v16-guest-drawer.webp) | ![样刊上的访客入口](preview/v16-sample-guest-nav.webp) |

值班台入口右侧会出现二维码缩略图；点它看大图，点任意队伍行的「QR」看该队专属码：

| 入口二维码大图弹层（离线本机生成，可复制链接/下载 PNG） | 队伍专属二维码：链接已带 `?team=海底观测站` 自动预填 |
|---|---|
| ![入口二维码弹层](preview/qr-entry-modal.webp) | ![队伍专属二维码](preview/qr-team-modal.webp) |

投屏展示页 `/show`（同样虚构演示数据；此图拍自保存了你试投 S07 后的演示状态）与筛选后的来稿流水：

| 投屏页 `/show`：大二维码、实时统计、最新来稿滚动 | 值班台搜索「开发」→ 筛出 1 / 7 份，可撤回/复制 |
|---|---|
| ![投屏页](preview/show-live.webp) | ![搜索筛选](preview/desk-search.webp) |

v1.5 人气应援（手机端布局在大屏 Chrome 中以居中窄栏呈现；实拍中已为 T08 点了一盏真实演示灯）：

| 应援墙 `/cheer`：手机打开，给喜欢的队伍点灯 | 点灯成功：✦ 已点亮、灯数 +1、回执显示第 1 盏 |
|---|---|
| ![应援墙队伍卡](preview/v15-cheer-list.png) | ![点亮成功](preview/v15-cheer-lit.png) |

## 这个包有什么

```
logbook_editor/
├─ README.md                         ← 本文件：怎么跑、功能、验证与边界
├─ logbook-editor.zip                ← 完整 Skill 包（含内置二维码组件，安装/上传用）
├─ demo/
│  ├─ index.html                     ← 自包含 H5 样刊（v1.2，含输入队名的内嵌投稿弹层）
│  ├─ archive-01.json                ← 生成它的样刊数据（可照抄格式）
│  ├─ digest-01.md                   ← 上期续写摘要示例
│  ├─ exported-submissions-01.json  ← 从运行中的收稿台 /api/export 实际导出，直接通过校验
│  └─ desk-data/day-01.json          ← 收稿台落盘数据（7 队/6 已交/1 待交，虚构）
├─ preview/                          ← 真 Chrome + CUA 实拍截图
└─ skill/logbook-editor/
   ├─ SKILL.md                       ← 给 Agent 的主流程（收稿/出刊/续刊都在这）
   ├─ assets/
   │  ├─ rolebook.json               ← 12 种海洋化身 + 六维定义
   │  ├─ archive.schema.json         ← 样刊 JSON Schema（2020-12）
   │  └─ sample-submissions.json / sample-archive.json  ← 6 队虚构演示
   ├─ references/rolebook.md / style-guide.md   ← 选角、事实边界、写法与排错
   ├─ vendor/                        ★v1.3：内置 segno 1.6.6 纯 Python 源码（BSD-3-Clause）与许可证
   ├─ scripts/
   │  ├─ desk_server.py              ★收稿台（手机投稿 + 值班台 + 导出 API + 离线二维码）
   │  ├─ validate_archive.py         ← 结构 + 逐字引文 + 续刊连续性校验
   │  ├─ digest.py                   ← 上期样刊 → 一页续写摘要（外置记忆）
   │  └─ build_page.py               ← 样刊 + 化身谱 → 单文件 H5
   └─ templates/
      ├─ index.template.html         ← H5：图鉴墙/雷达/纹章/大屏巡游/内嵌投稿
      ├─ submit.template.html        ★新增：独立手机投稿页
      ├─ desk.template.html          ★本机收稿值班台（搜索、撤回、投屏入口、二维码）
      ├─ show.template.html          ★v1.4：投屏页（巨大二维码 + 实时统计 + v1.5 人气灯塔榜）
      ├─ cheer.template.html         ★v1.5：手机应援墙（点亮灯塔）
      ├─ hub.template.html           ★v1.6 新增：本机工作台总览（实时概况 + 全部入口卡）
      ├─ nav.js                      ★v1.6：全站统一侧边目录（Shadow DOM，无外链）
      └─ admin-login.template.html   ★v2.0 新增：云端管理员登录页（口令+HttpOnly 会话）
```

## 现场怎么跑：收稿 → 出刊 → 再投稿

### 1）先开收稿台，没印初稿也能先收

```bash
python SCRIPTS/desk_server.py --data-dir work/desk --day 01 \
  --event "HACKFLOWS S1" --date 2026-12-18 --day-label "DAY 01 · OPEN" \
  --site work/site/index.html --host 0.0.0.0 --port 8787
```

（`SCRIPTS` = `skill/logbook-editor/scripts/`；在能跑 Python 的笔记本终端启动，不必等样刊已存在。）

- `--site` 指定的 H5 不存在时，首页提示「等待出刊」，但 `/submit`、`/desk` 照常工作。
- 启动输出会打印手机入口。把它发到选手群（或借值班台「复制入口」）。链接末尾可加 `?team=队伍名`（如 `?team=报错收容所`，也兼容队号 `?team=T03`）自动预填输入框；值班台每行右侧的 🔗 会复制带该队队名的专属链接，催稿直接点名。
- 启动时若漏了 `--host 0.0.0.0`，值班台顶部会亮橙色提示，只监听 127.0.0.1，手机无法访问。

### 2）队伍在手机上怎么投稿

打开 `/submit`：深色海面 + 奶白稿纸的单页表单。

- **直接输入队名**，不再从下拉菜单里找。聚焦时弹出联想面板（最多 8 支队，显示队号、队名、项目、已交条数/今日待交），继续键入任意片段实时筛选；支持鼠标/触摸点选、↑↓ 键移动高亮、Enter 选中、Esc/Tab 收起。也可以完全不点联想，直接提交自己键入的队名。
- 输入时下方即时判断并变色的提示：命中老队是绿色「已识别 T03 · 队名 · 项目 · 今天已交 N 条」；部分是/没有同名会显示琥珀色提醒，并列出可能相关的联想，避免手滑建重复队；全新队名提示将现场报名领 `Txx`；纯标点/emoji 提示无效。项目框始终可见、选填：老队留空沿用原项目（提示会变「当前：…」），填写则更新；新队可顺手填一句话项目。
- **归队规则（服务端权威）**：`team_key = NFKC 归一化 → 小写 → 只保留文字与数字`。所以「工具 比 人多！」「工具比人多」「工具，比人多🚀」都归 T03；「Ｂ－ＰＬＡＮ！」归 `B-Plan`；显示/导出始终用第一次报名的正式队名，绝不把错别字、多余空格写进档案。登记队伍与投稿使用同一套匹配键，重复报名只会返回已有队。
- 写「今天发生了什么」：0–3000 字，最少 8 字，实时计数；四个开头提示按钮（一个成果/一次踩坑/一句原话/明天想攻）会在光标处插入开头，不会替队伍编内容。
- 提交前客户端与服务器双重校验：队名为空、只有标点/emoji、过长，队志太短、纯标点、过长等给出中文错误并定位字段。服务端保留 `raw_text` 原文，只去首尾空白与不可见控制字符；队名按归一化键归档到正式名，不把错别字/多余空格写进档案。
- 成功后出现「收稿成功」印章回执：稿号（如 S07）、队号队名、收稿时间，并按服务端 `resolution` 显示不同说明：「新队伍『…』已现场报名，队号 Txx」或「已按队名自动归队到 T03 · …」；可「再交一条」（自动预填上次正式队名，仍可编辑成别的队）或回样刊。**同一队可多次投稿**，值班台把最新一条标为「最新主线」。
- 稿件落盘为 `work/desk/day-01.json`：带锁写入、原子替换，多个手机同时交稿不会撞号丢稿。重启服务数据仍在。

### 3）主编在本机看值班台

浏览器开 `http://127.0.0.1:8787/desk`（只接受本机回环访问）：

- 顶部：场次/日期、实时时钟、**手机投稿入口**一键复制与预览；`--host 0.0.0.0` 时右侧还显示**离线生成的手机投稿二维码缩略图**（点开是大图弹层：复制链接、下载 PNG）。二维码直接编码 `http://<局域网IP>:<端口>/submit`，不经外网服务。
- 四张统计卡：已报名队伍、今日已交稿、还在憋大招（待交）、收到稿件份数；下方覆盖率进度条。
- **队伍进度**：每队一行，已交亮绿并显示几稿/最新时间，待交金色虚线；局域网模式下每行有 🔗（复制带正式队名的专属投稿链接）和 **QR**（打开专属二维码弹层，编码 `?team=<队名>` 的预填链接，可下载为 `logbook-qr-Txx.png`），适合针对某队催稿或给大屏投屏。
- **现场人气应援（v1.5）**：顶部「应援墙 ↗」打开 `/cheer`，每队已收到的灯数显示在状态旁的 `✦ N 灯` 徽标。观众用手机打开 `http://<局域网IP>:8787/cheer`，点「点一盏灯」即可应援；`/show` 底部同步显示前三名与总灯数。灯数只保存在活动数据 `cheers` 对象里，不是投稿、不进导出、不影响校验。无中场重置接口；如需清零，停止服务后由主持人手动将 `cheers` 改为 `{}`（先备份数据）。
- **统一入口与侧边目录（v1.6）**：推荐先开 `/hub` 总览，卡片直达全部页面并实时显示队伍/已交/灯塔/覆盖率；在任何本地页面按左下角「☰ 目录」或 `Alt+H` 打开同一侧边抽屉，当前页金色高亮，Esc/点遮罩/× 关闭。抽屉用 Shadow DOM 与 SVG 绘制、无外部资源，不修改页面 HTML 文件；`/show` 的按钮自动变低干扰半透明。访客从局域网 IP 打开时显示「入口」，只列投稿、应援、看样刊三项；管理员入口只在 `127.0.0.1/localhost` 显示。
- **待催稿名单**：公布还差哪几队，一键复制带投稿入口的催稿文案；全员交齐会显示 🎉。另有「预登记/现场加队」表单。
- **来稿流水**：最新在上，每份一张稿纸卡片：稿号、队名/队号、项目、收稿时间、原文逐字、字数、「最新主线」标记、「复制原话」。
- 每 5 秒自动刷新；可手动刷新；「⇩ 导出 submissions.json」直接下载导出文件。

### 4）把稿件交给 Agent 出刊

导出有两种方式：值班台按钮下载；或本机 `GET http://127.0.0.1:8787/api/export`（加 `?download=1` 带附件头）；或直接读落盘的 `work/desk/day-01.json` 里的 `submissions`。导出格式与 `assets/sample-submissions.json` 相同，可直接作为 `submissions-01.json` 给校验器与主编流程。之后照旧：

```bash
python SCRIPTS/validate_archive.py work/archive-01.json --submissions work/submissions-01.json
python SCRIPTS/build_page.py work/archive-01.json -o work/site/index.html
```

**收稿台托管的 `/` 每次请求都重新读取 --site 文件**：重新 build 覆盖后，队伍刷新即可看到新一期，不用重启服务。收稿台运行时，值班台发现新一期里的角色也会立即展示。首稿尚未入册的新队（例如值班台待交/刚交）要等下一次出刊才会出现在图鉴，回执文案也明确写了「等编辑部更新」。

### 5）出刊后继续收稿

新版 `index.html` 顶部有「✍ 投一稿」、右下有悬浮按钮。点击时：

- **在线模式**：若页面由收稿台同源托管（`http://127.0.0.1:8787/` 或局域网 IP 首页），弹层通过 `/api/health` + `/api/state` 识别收稿台，显示「收稿台在线 · 今日已收 N 稿」；队名输入框与独立投稿页同款实时联想、即时归队/新队提示，POST `/api/submit` 用 `team_name` 判定并给对应回执，与独立投稿页写同一份数据。`?team=队名` 在线上与离线都会预填。
- **离线降级**：若样刊是本地文件、公网 Artifact、或收稿台没开，弹层显示琥珀色「离线样刊」提示；仍可输入队名，页面用同一套归一化键对照当期在册角色：命中老队会显示「已识别 Txx · 正式队名。离线投稿单会署上这个队名」，未知名字提示「离线不会登记新队」。提交后**不上传**，生成一段署名正式队名（命中时含队号）/项目/日期/原文的投稿单，尝试复制到剪贴板并提示发给主编。`demo/index.html#submit` 可直接深链打开弹层演示这两种状态。
- 收稿台提供的 `/submit` 仍是独立的手机优先页面（首次收稿、未出刊时也能用）；两条入口并存。

## 接口与边界（给 Operator / Agent 看）

| 方法与路径 | 谁能访问 | 作用 |
|---|---|---|
| `GET /` | 所有人 | 最新样刊 H5（每次现读 `--site` 文件） |
| `GET /hub` | **仅本机回环**（远端 403） | v1.6 工作台总览：实时概况 + 值班台/投屏/应援/投稿/样刊五张入口卡 |
| `GET /nav.js` | 所有人 | v1.6 统一目录脚本（纯本地静态 JS，无外链、无业务数据）；由本地服务在返回的 HTML 中自动引用 |
| `GET /submit` | 所有人 | 独立投稿页 |
| `GET /cheer` | 局域网公开 | v1.5 手机应援墙；读取 `/api/state` 并调用 `/api/cheer`，不含稿件原文 |
| `GET /desk` | **仅本机回环**（远端 403） | 值班台页面 |
| `GET /show` | **仅本机回环**（远端 403） | 投屏展示页：巨大二维码、实时统计、最新来稿；每 2 秒读取 `/api/state` |
| `GET /api/health` | 所有人 | `{ok, service:"logbook-desk", version}` 判活 |
| `GET /api/state` | 所有人 | 公开统计、队名/项目/是否已交/条数/最近时间，**不含原文** |
| `POST /api/submit` | 局域网公开 | 投稿；推荐 JSON `{team_name, project?, raw_text}`，按归一化队名自动归队或新建；返回 201 与 `submission/team/stats/resolution`（`existing_by_name` / `created_new`；旧 `team_id` 方式仍兼容，返回 `existing_by_id`） |
| `POST /api/cheer` | 局域网公开 | v1.5 应援点灯；JSON `{team_id:"T08"}`，成功 201 返回 `{team_id, team_name, cheer_count, cheer_total}`；未知/非法队伍 400。每调用一次 +1，单浏览器一次限制在 `/cheer` 的 localStorage，不是服务端反作弊 |
| `GET /api/desk` | 仅本机 | 值班台用完整快照（含 raw_text，最新在上） |
| `GET /api/export` | 仅本机 | 导出 `{event, submission_rule, exported_at, submissions}`；含原文 |
| `GET /api/qr.png?text=...&scale=4..16&download=1` | 仅本机 | 用内置 segno 离线生成标准二维码 PNG（内容 1–1024 字符）；可选附件下载 `logbook-qr.png`；缺参/过长 400 |
| `DELETE /api/submissions/<稿号>` | 仅本机 | 软撤回一份稿件：从活动列表/导出/统计移除，原文与撤回时间移入 `deleted_submissions`，稿号不复用；成功 200，重复/不存在 404，非法稿号 400 |
| `POST /api/teams` | 仅本机 | 预登记/加队；幂等，重复队名返回已有队 |

- 队名匹配键：`unicodedata.normalize("NFKC", name) → casefold → 只保留 isalnum 字符`；前端用等效 JS 规则即时预判，最终以服务端响应为准。只输入标点/emoji/空白的 `team_name` 返回 400 + `field:"team_name"`。`project` 为空沿用老队已有项目，非空则更新；归档里的 `submission.team_name` 永远是正式队名，原文 `raw_text` 不改写。
- 应援数据：`day-NN.json` 的 `cheers` 为 `{队号: 灯数}`，例如 `{"T08":1}`；`/api/state`、`/api/desk` 每队附 `cheer_count`，顶层附 `cheer_total`；`/api/export` 的 submissions/格式不变。旧数据文件没有 `cheers` 时自动视为全 0。应援 POST 公开到局域网且无账号/IP 频控，只适合可信现场氛围互动；不要用它决定正式名次或奖品。
- 请求体上限 64KB；`raw_text` 8–3000 字，`team_name` 1–30 字，`project` 0–80 字；JSON 错误/字段错误均有中文消息与 `field`。使用标准库 `ThreadingHTTPServer` + `RLock` + 原子写；无外呼。
- **依赖说明**：全部业务脚本只用 Python 标准库；唯一第三方组件是内置在 `skill/logbook-editor/vendor/segno/` 的纯 Python `segno 1.6.6`（BSD-3-Clause，源码未修改，许可证 `vendor/LICENSE-segno.txt`），仅用于离线生成二维码 PNG，不需要 pip、不需要 Pillow、不联网。打包 exe 时请连同 `vendor/segno` 与 `templates/` 一起收集。
- **定位是可信局域网工具，不是公网 SaaS**：没有账号、验证码、TLS、防刷/封禁；只应在活动现场的受信 WiFi 或本机使用，不要把端口直接映射公网，也不要在公网反向代理 `/desk`、`/show` 或 `/api/export`。`/api/export`、`/desk`、`/show`、`/hub`、`/api/desk`、`/api/teams`、`/api/qr.png`、`DELETE /api/submissions/<稿号>` 的设计边界是回环来源；`/api/submit`、`/api/cheer` 面向现场手机公开，队名等字段只存 JSON 不执行，前端一律转义/文本节点渲染防 XSS。`/api/cheer` 无服务端限流/账号，只用于现场氛围互动，不用于正式评奖。v1.6 的目录按浏览器地址判断角色：回环地址显示管理入口，局域网地址只显示三项访客入口；这不是账号鉴权，真正的保密仍靠服务端 403 边界。撤回是软删除，只应在用户确认后操作；不要批量清理或撤回用户没要求撤回的稿件。
- 收稿台不做 OCR：照片/手写稿仍由环境的 OCR MCP 转文字后粘贴进 `raw_text`（或 Agent 整理后作为 `source_type:"ocr"` 入档）。收稿台只收文字。
- 不支持跨日自动合并：一天一个 `day-NN.json`，用 `--day 02` 起新文件即可；下一期写完后用 `digest.py` 做外置记忆。

## 搬运到 AStudio / 那个 Agent 环境

> 人家在这边做好了全部文件，用真实 Chrome/CUA 和本机 HTTP 做了实测；**没有登录或操作 AStudio，也没有替你发布公网 Artifact**。收稿台是普通 Python 程序，需要在一个能跑它的终端/笔记本上启动；如果那个 Agent 环境不能起常驻进程，就让它在你的笔记本终端跑，Agent 负责出刊。

1. 把 `logbook-editor.zip` 解压/上传到那台机器，确认 `logbook-editor/SKILL.md` 在技能目录根部；用 skill-creator/导入或直接对它说：「把 `<路径>/logbook-editor/` 注册为 `logbook-editor` Skill，先读 SKILL.md」。
2. 让 Agent 启动收稿台（或你在终端启动——把启动输出给它即可）。可复制：

   > 用 `logbook-editor` 技能。请以后台方式启动收稿台：数据目录 `work/desk`，day 01，活动名 HACKFLOWS S1，日期 2026-12-18，day-label "DAY 01 · OPEN"，托管 `work/site/index.html`，host 0.0.0.0，port 8787。把手机投稿入口和本机值班台地址告诉我，并保持服务运行；不要阻塞等待它退出。

3. 收稿后出刊：

   > 从本机 `http://127.0.0.1:8787/api/export` 取最新投稿存为 `work/submissions-01.json`。用 `logbook-editor` 按真实投稿写第一期到 `work/archive-01.json`；先 `--submissions` 跑 validator 到 0 错误，再 build 到 `work/site/index.html`。把校验摘要和稿号→队伍对应告诉我，不要改 raw_text，没交稿的队不要编。

4. 若要用 Artifact 公网展示：由那个环境发布 `work/site/index.html` 并给 URL。公网页里的「投一稿」会自动走离线投稿单（复制给主编），因为读不到你笔记本上的 `/api/*`；**不要声称公网站点能直接写入本机收稿台**。要让手机直投，就发局域网投稿入口。
5. 续刊提示词、写法规范见 `SKILL.md` 与 `references/style-guide.md`，与 v1.0 相同：先读 `digest-01.md`，同队沿用 `role_key`，校验加 `--prev`。

**如果只是验证安装/演示**：可直接跑上面的「直接体验收稿台」命令（用 `demo/desk-data` 与 `demo/index.html`）；或在 Agent 里用 `assets/sample-submissions.json`、`sample-archive.json` 重跑校验与构建。示例数据是虚构的，页面截图亦然。

## 评分对照（供路演讲，以现场口径为准）

| 评审项（开放选题） | v1.3 怎么接 |
|---|---|
| 场景原创与实用 30% | 不再只是 demo 数据：现场每支队真的能交稿、看到进度被催、出刊后被写进角色卡；主编零编辑成本拿到实时连载。真实用户、真实素材、真运行闭环。 |
| AStudio 深度 25% | **仍须你们现场确认采分口径和自建 Skill 是否生效**。能力上：编辑部流程做成 Skill；OCR/Artifact 等 MCP 可接；状态外置在 `archive/digest` 与 `desk/day-01.json`；未验证的 1M 上下文不作卖点。收稿服务是本地 Python 标准库运行能力，不依赖也不伪装成 AStudio 平台评分项。 |
| 技术完成度 25% | 结构校验、逐字引文核验、续刊防漂移、输入队名的容错归队/重复保护、内置纯 Python 二维码离线生成、在线/离线双模式、并发锁与原子落盘、403 边界、失败回退与错误提示；全部有实测。 |
| 呈现视频 10%＋路演 10% | 90 秒故事线：队伍手机交稿（稿号回执）→ 值班台统计跳动、待交名单少一队 → Agent 校验报「17 条引文逐字通过」→ 刷新样刊大屏出现今晚的海洋角色卡 → 队员点「投一稿」再补一句。价值一句话：**把活动里散落的队志，变成会被追更、会自己长出来的群像连载。** |

**诚实边界**：`desk_server.py` 是本地/局域网工具，不是公网多租户服务；未做防刷、账号、HTTPS。真机手机同一 WiFi 的局域网访问只在本机通过局域网 IP 请求验证了路由与 403 边界，页面响应式用窄窗口 Chrome 验证；二维码已生成真实 PNG、由内置成熟的 segno 编码库产出并在页面展示/下载，但**未用独立实体手机相机实际扫码识别**（现场请务必提前试扫；打不开先查 WiFi 与防火墙）。AStudio 内的安装、Artifact 发布、TokenPay 三项必做/扫码归因未做。示例统计与角色是虚构演示数据。

## 已验证什么（本机实测记录）

**v1.6 统一目录 / 侧边抽屉：**

- ✅ HTTP 回归：健康检查 v1.6；实测数据仍 8 队/7 稿/1 灯。回环访问 `/hub`、`/desk`、`/show`、`/cheer`、`/submit`、`/` 全部 200，且每页恰好注入一次 `/nav.js`（位于 `</body>` 前）；`/hub` 含全部五个目标链接与 `Alt+H` 提示；`/nav.js` 返回 `application/javascript`，内容无任何 `http(s)` 外链、不调用网络；局域网 IP 访问 `/hub`、`/desk`、`/show` 仍全部 403，而 `/submit`、`/cheer`、`/nav.js` 公共可读。根样刊本地返回＝原 `demo/index.html` 的换行规范化内容 + 额外一行脚本（源文件字节数与 git 内容未改），原有 H5 脚本可正常运行。
- ✅ 真实 Chrome（via CUA）实拍 `/hub`：实时概况 8 队/7 已交/1 灯塔/覆盖率 88%，五张卡片、左下金色「目录」按钮、标题与事件胶囊全部正常。点按钮打开管理抽屉：六个入口与底部说明在常见窗口高度下一屏完整可见，当前「工作台总览」高亮；点击「投屏展示」真的跳到 `/show` 且抽屉关闭，投屏页左下出现低干扰半透明「目录」按钮，原二维码、统计与灯塔榜正常。
- ✅ 用真实局域网地址 `http://10.134.86.138:8787/cheer` 打开访客视角：悬浮按钮文字为金色「入口」，点开只列「写今日队志／点亮灯塔／看今日样刊」三项，当前应援墙高亮，无任何管理入口；点「看今日样刊」真实跳到本机托管的 H5，原头图/按钮正常且左下只多一个「入口」。实测发现并修复了一处 Shadow DOM 打开态选择器（`:host(.open) .lb-drawer`）以及常见窗口高度下第六项被截断的问题，最终复拍六项全部可见。
- ✅ `desk_server.py` `py_compile` 通过，`nav.js` 与抽取的 `hub.template.html` 内联脚本 `node --check` 通过。v1.6 时 zip 含 27 个文件（v2.0 增至 28 个）；公开 AStudio 静态托管的第二期是独立只读副本，不含此需要本地服务的目录注入（离线 `demo/index.html` 直接双击也不含侧边栏，侧边栏只在本地 HTTP 服务内出现）。

**v1.5 人气灯塔榜 / 应援墙：**

- ✅ 在保留真实投稿的独立临时副本上 API 回归 **24/24 通过**：健康检查 v1.5；旧数据无 `cheers` 正常迁移全 0、原统计 8 队/7 已交/1 待交/7 稿不变；`/cheer` 本机与局域网 IP 均 200；`POST /api/cheer` 对 T08、T01、待交队 T07 成功并返回累计数与总数；未知队/非法队号/非字符串/缺字段/非对象/坏 JSON 全部 400；20 个并发点灯（T08）全部 201，最终 T08=22、全场=24 精确一致；公开 state 仍无 raw_text；值班台看到灯数；`/api/export` 前后完全一致、无 `cheers` 字段；磁盘 `cheers` 与预期精确相等，teams/submissions 未被改变。
- ✅ 真实 Chrome（via CUA）实拍：`/cheer` 居中窄栏、灯塔火焰、暖金标题与队伍卡排版正常；实际点击 T08「点一盏灯」→ 按钮变「✦ 已点亮」、T08 显示 `1 盏灯`、排名 `01`、toast「如我所书解集 收到你的第 1 盏灯」。`/show` 实时轮询后底部出现「人气灯塔榜 1 T08 · 如我所书解集 ✦ 1」，右侧 `1 盏灯已点亮`；`/desk` 顶部出现「应援墙 ↗」，T08 行显示 `✦ 1 灯`，原投稿数据、稿件流水不变。实拍注入的是真实演示灯：`demo/desk-data/day-01.json` 现多出 `cheers:{"T08":1}`，其余仍 8 队/7 稿。
- ✅ 浏览器实测抓到并修复一处真实渲染 bug：`/show` 第二次轮询时重复写已替换的 `#cheerAddr` 导致误报断线；改为直接生成提示后 Ctrl+R 等待多轮轮询，错误横幅不再出现，榜单正常。三套前端脚本最终 `node --check` 通过、服务端 `py_compile` 通过。
- ⚠️ 边界：清浏览器存储/换浏览器/直接 POST 可重复点灯，没有服务端限流；只做现场趣味人气，不作为官方评奖票数。未实测真实多部实体手机并发点击，仅用真实 Chrome 点击 + 多线程 HTTP 验证后端原子性。公开静态托管第二期是只读 H5，不含此需要本地服务的应援功能。

**v1.4 投屏 / 检索 / 撤回：**

- ✅ 在保留用户试投数据的**临时副本**（端口 8788）上做 API 回归，**15/15 通过**：`/api/health` 返回版本 1.4；副本状态含 8 队/7 已交/1 待交/7 稿与 S07；`/show` 本机 200 且含投屏内容、从局域网 IP 访问 403；`GET /api/health` 局域网仍公开；`DELETE /api/submissions/S07` 从局域网访问 403，本机访问 200 后统计变为 6 稿/6 已交/2 待交；导出、`/api/desk`、`/api/state` 的 recent 都不再含 S07；重复撤回 404、非法稿号 400；落盘 `deleted_submissions` 保留 S07 原文与 `deleted_at`；计数器保持 8 不复用稿号。**测试只在副本上删除，真实演示数据里的 S07 原样保留。**
- ✅ 真实 Chrome（via CUA）查看 v1.4 服务：`/show` 宽屏实拍 → 巨大离线二维码正常显示、现场标题、地址药丸、四项实时计数（当时 8 队/7 已交/1 待交/7 稿、覆盖率 88%）、最新来稿条（含用户试投 S07）全部呈现；`/desk` 顶部新增「投屏展示 ↗」。来稿流水搜索「开发」→ 页面显示「筛出 1 / 7 份」，只剩含该词的 S07，其他稿件隐藏；搜索框、只看最新主线、结果计数布局正常。API 测试覆盖删除分支；浏览器中未点击确认框执行真实删除，以免移除用户的试投。
- ✅ `/show` 的自动刷新逻辑每 2 秒轮询 `/api/state`，仅用公开字段（不含 raw_text）；无网络/服务断开时底部显示重试提示。全屏按钮调用浏览器 Fullscreen API；**未接真实投影仪/未实测 F11 投影效果**，页面在普通宽屏 Chrome 实拍正常。
- ✅ 交付时 `demo/exported-submissions-01.json` 已从正在运行的 v1.4 服务重新导出，当前含 **7 条稿件**（S01→T01 … S06→T06，加你试投的 **S07→T08 如我所书解集**）。用演示样刊的旧 6 卡 archive 校验：17 条引文全部通过、**0 错误 1 提醒**「投稿队伍 T08 没有入册」——这正是正常流程：S07 已进稿箱等待下一次出刊；原始 6 队示例的零错误回归见 v1.1/v1.2 记录。
- ✅ 语法：改动的 `desk_server.py` `py_compile` 通过，Node v24 `--check` 抽取新版 `desk.template.html` 与新增 `show.template.html` 内联脚本均通过。

**v1.3 离线二维码：**

- ✅ `segno 1.6.6`（从 PyPI 取得的官方 wheel 解包，BSD-3-Clause 许可证随附）作为纯 Python 源码内置 `vendor/segno/`，不安装到全局环境、不修改源码；在本机 Python 3.12 + 收稿台进程中成功导入并生成二维码。PNG 为真实合法图像：入口码 `image/png` 200、264×264 索引色；指定 `scale=12&download=1` 的队伍码 200、492×492，`Content-Disposition: attachment; filename="logbook-qr.png"`。
- ✅ 参数边界：缺 `text` 与 1025 字符均返回 400 + 中文错误；二维码接口从局域网 IP 请求返回 **403**（与 `/api/export`、`/desk` 同一边界，仅本机可生成）；`/api/health` 版本汇报 `1.3`。
- ✅ 真实 Chrome（via CUA）桌面实拍：值班台入口栏右侧成功显示二维码缩略图（数据来自本机 `/api/qr.png?text=http://10.134.86.138:8787/submit&scale=4`）；点击后大图弹层标题、说明、二维码、明文 URL、复制链接、下载 PNG 全部可见且布局完整；每队进度行新增 `QR` 按钮，点击 T07「海底观测站」后弹层标题「扫码交稿 · 海底观测站」、说明「已自动预填队名『海底观测站』（T07）…」、下载地址为 `…/api/qr.png?text=http%3A%2F%2F10.134.86.138%3A8787%2Fsubmit%3Fteam%3D%25E6%25B5%25B7%25E5%25BA%2595%25E8%25A7%2582%25E6%25B5%258B%25E7%25AB%2599&scale=8&download=1`，文件名 `logbook-qr-T07.png`。演示数据只读展示，未新增测试稿。
- ✅ 语法：`desk_server.py` `py_compile` 通过；Node v24 `--check` 抽取新版值班台内联脚本通过。实拍预览：`preview/qr-entry-modal.webp`、`preview/qr-team-modal.webp`、`preview/desk-overview.webp`（均已更新为 v1.3）。
- ⚠️ 二维码 PNG 未用实体手机相机解码实测；解码正确性依赖成熟的 segno 库，接口与页面展示已实测。若现场网络 IP 被 VPN/多网卡误判，以启动日志与 `--host` 为准，必要时手动核对弹层里的 URL。

**v1.2 队名输入与相关完善：**

- ✅ 服务端队名匹配专项测试 **25/25 通过**：`/api/health` 版本 1.2；`报错收容所` 与 `报错 收容所`/`报错收容所！`/`报错，收容所`/`报错收容所🚀`/前后空格 6 种写法登记只返回同一 T01 且正式名不变；`AI小队` 与 `ＡＩ 小队！`（全半角+大小写+空格）同队；`B-Plan` 与 `b plan!` 同队。带变体队名投稿返回 `resolution:"existing_by_name"`、归档 canonical 队名、`raw_text` 精确不变；新队名 `工具比人多` 投稿返回 `created_new`/T03；第二次变体仍归 T03，项目非空更新、留空沿用；emoji-only/标点-only/空/缺失/超长队名全部 400 且 `field:"team_name"`；旧 `team_id` 投稿仍可用（`existing_by_id`）。
- ✅ 并发同队变体：5 种「并发队」写法共 15 条同时投稿（12 线程池）全部 201，**只创建 1 支新队 T05**，其余 14 条全部 `existing_by_name`，最终 5 队/22 稿一致落盘。
- ✅ **真实浏览器（Chrome via CUA）**：桌面/手机宽度均实测真实键盘输入——聚焦输入框出现联想（队号/项目/已交条数），键入 `工具` 实时筛选，`↓` 高亮 + `Enter` 选中；键入 `三点水！` 即时绿色显示「已识别 T04 · 三点水 · 项目：… · 今天已交 1 条」且项目 placeholder 变「当前：…（留空沿用）」；键入全新 `星尘观测队` 即时显示新队提示与「给新队写一句话项目」。实际交稿：带空格感叹号的 `工具 比 人多！` → 回执 **S23 / T03 · 工具比人多**「已按队名自动归队…」；新键入 `星尘观测队` → 回执 **S24 / T06**「新队伍已现场报名…」；点「再交一条」自动预填正式队名并清空队志。样刊内嵌弹层同样实测新名 `极光信使队` → **S25 / T07** 新队回执、再交一条自动预填。离线 file:// `#submit` + `?team=报错 收容所！` 自动预填、识别 T01，生成投稿单署「报错收容所（T01）」并提示已复制。
- ✅ 复验：`submit.template.html` / `index.template.html` 修复了「全新队名且无任何部分匹配时 classList 加空字符串抛错导致提示不刷新」的真实 UI bug 后，重新构建并实测新队提示正常；`desk.template.html` 的入口说明、每队专属链接、催稿链接均改为按队名预填（`?team=队名`），旧 `?team=T03` 仍兼容；值班台页面正常加载。
- ✅ 最终构建脚本 Python `py_compile` 通过，Node v24 `--check` 抽取新版 H5 两段脚本、`desk.template.html`、`submit.template.html` 全部通过；最终 H5 约 **116 KB** 单文件、无外链资源、无占位符残留。演示数据未被测试污染：仍为 7 队报名、6 已交 6 稿、1 待交（`demo/exported-submissions-01.json` 与落盘 raw 一致；最终验证见下）。

**v1.1 收稿台 / 页面（回归保留）：**

- ✅ HTTP API 自动化测试 **28/28 通过**：健康检查；空状态；`/`、`/submit`、`/desk`、`/api/export` 200；新队报名 T01、重复队名幂等、空队名拒绝；已有队交稿、新队带项目自动报名并拿 T02、同队二次投稿；短稿/纯标点/无队名/未知队/超长队名/超长稿/非法 JSON 共 7 类非法输入全部 400 且 `field` 正确；公开 state 不含 raw_text；导出保留原文精确一致。
- ✅ **并发**：20 个不同新队同时投稿（10 线程池）全部 201，稿号连续唯一 S04–S23，最终统计 23 稿/22 队且全部一致；落盘计数 `submission=24, team=23`，JSON 可解析。
- ✅ **隔离**：以 `--host 0.0.0.0` 运行后，从局域网 IP 请求 `/desk`、`/api/desk`、`/api/export` 全部 **403**；`/api/health`、`/api/state`、`/submit`、`/` 可达；从 `127.0.0.1` 访问受限端点 200。公开状态不含原文。
- ✅ **真实浏览器交互（Chrome via CUA）**：独立 `/submit` 实际选中待交队 T07、填入 90 字队志并点「敲钟交稿」→ 回执 S07/T07；再交一条 → S08 并自动滚到回执；样刊在线弹层实际选「新队伍」填 T 开头新队「浪花发电站」交稿 → 回执 S09/T08；`/desk` 来稿数与状态自动跳到 8、后一轮 9、覆盖率 100%；离线 file:// 样刊 `#submit` 自动打开弹层，显示「离线样刊 · 交稿不会上传」，点生成得到完整投稿单并提示已复制；桌面与窄屏（CSS 视口约手机/平板断点）版式正常。测试后已重置演示数据回干净的 7 队/6 已交/1 待交状态（所以预览图与最终 demo 数据一致，个别实测截图显示当时计数）。
- ✅ **端到端出刊**：从重置后的运行中收稿台 `/api/export` 导出到 `demo/exported-submissions-01.json`，用 `validate_archive.py` 对照演示样刊校验：**6 张角色卡、17 条高亮引文全部逐字通过、0 错误 0 提醒**；导出顺序 S01→T01 … S06→T06，raw_text 与提交时完全一致。
- ✅ 页面脚本语法：Python `py_compile` 全部脚本通过；Node v24 `--check` 抽取 H5、`desk.template.html`、`submit.template.html` 全部通过；v1.1 时 H5 约 107 KB 单文件、无外链资源、无占位符残留。
- ✅ v1.0 原样回归：`validate_archive.py` 负向用例（改引文数字/错队稿源/六维越界+未知化身/续刊角色漂移/有理由换角/原样续刊）退出码全部符合预期；`digest.py` 输出约 3000 字符；大屏暂停/恢复、自动巡游、窄屏默认暂停、键盘切换仍可用（本次未改相关逻辑，回归首页/弹层时正常加载）。
- ⚠️ 未实测：实体手机独立访问（只验证了同机局域网 IP 路由与窄窗口响应式）；Safari/Firefox；AStudio 内真实安装与长期后台运行；公网部署、HTTPS、防刷；TokenPay；真实用户投稿的隐私审阅由现场主编负责。

## 设计备注与下一步可长出来的东西

- H5 内嵌投稿与独立 `/submit` 共享同一组 `/api/*`；离线降级文案刻意与在线回执区分，避免误以为上传成功。
- 数据是唯一可信源：`archive-NN.json` 用于排版；`desk/day-NN.json` 录原文；两者之间只由 Agent 的编辑/校验流程连接，不是自动生成，避免把未经核验的原文直接变成剧情。
- 继续扩展的自然方向（本次未做）：投屏页主题/自定义背景与多页轮播、多日合并视图、管理员退回/打回重写状态、管理员口令、图片 OCR 直连、TokenPay 调用量接入、最终 Windows exe 打包（用户要求放到后续）。先确保现场主线跑通，再叠这些。
- 无 Python 脚本的运行环境：至少可按 `SKILL.md` 手工产出 `archive`，引文逐条人工核对；或把样刊、收稿台跑在笔记本/另一台能执行 Python 的设备上，把 Artifact 当展示层。

—— 航海日志 · 编辑部 🐋
