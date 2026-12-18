# 第二期 · 公开发布记录

## 交付地址

**https://astudio-site-prod.xfyun.cn/artifact/proj_01a28841d0601f98d753/index.html**

## 发布链路（2026-12-18，AStudio 桌面端）

1. **原生内容生成**：AStudio 新建任务选中 `Spark-X2.6 High`，加载已安装的 `logbook-editor`。由 Agent 只读实时投稿导出与上期样刊，编写 `make_archive02.py`，产出 `archive-02.json`，运行技能内置 `validate_archive.py` 与 `build_page.py`。校验：7 张角色卡、18 条引文逐字通过、0 错误 0 提醒。见 `validation-summary.md`。
2. **Artifact 本地准备**：Artifact 工具经空目录分配后绑定 `submission/artifact-public/index.html`，发布调用返回 `state=ready`（有 Release ID），但该工具不返回最终 commit 状态，也不提供公网 URL；本记录不把 Artifact 内部 commit 当作已验证上线。
3. **实际公网托管**：AStudio 内置「网站发布」技能对单文件做 hosting 校验，创建托管项目 `proj_01a28841d0601f98d753`，以 document 方式部署 `artifact-public/index.html`（与 `native-run/site/index.html` 内容一致）。页面内容未被修改。

## 验证

- AStudio 内置浏览器：页面成功打开，标题为「航海日志 · 第 02 期 · 新船入港，灯未熄」。
- AStudio 自身执行真实 HTTPS 请求：**HTTP 200，117,084 字节，UTF-8**，含「如我所书解集」「航海日志」。
- 独立复核（Python `urllib.request`，非 AStudio 进程）：**HTTP 200，`text/html; charset=utf-8`，117,084 字节**；包含「航海日志」「如我所书解集」「初航鲸」「今天我们参赛开始了航海日志的开发」。比本地 116,976 字节多 108 字节，来自托管层注入的页面头，非内容改动。
- 界面与报告实拍：`submission/evidence/astudio-10-published-url.webp`、`submission/evidence/astudio-09-artifact-release-ready.webp`；本地新一期实拍 `submission/evidence/h5-issue02-home.webp`、`h5-issue02-t08.webp`。

## 说明

- 该链接是公网可访问的静态成品展示，**不是公网收稿台**；投稿、值班台、二维码等仍为本地/可信局域网工具，这是设计边界。
- 页面「投一稿」在公网静态模式下走离线投稿单（不上传），不会向大家公开的值班台写入数据。
- 修改本地 HTML 不会自动更新线上；如需更新，请让 AStudio 重新通过「网站发布」部署新的版本。
