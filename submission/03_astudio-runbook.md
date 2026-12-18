# AStudio 原生实跑手册（最高优先级）

> 目标不是再美化页面，而是取得 PDF 要求的 **AStudio 原生执行实录：`/init` 记录、轨迹、Spark-X2.6、端到端可运行成果**。人家无法替你登录 AStudio 或伪造平台轨迹，以下步骤需由主人亲自执行并截图/导出。所有判断以 AStudio 界面实际显示为准。

## 0. 先确认资产路径（这台电脑本地）
- 技能包：`D:\dsh.data\out\logbook_editor\logbook-editor.zip`（解压后以 `logbook-editor/SKILL.md` 为根；直接读取 `D:\dsh.data\out\logbook_editor\skill\logbook-editor\SKILL.md` 也可）
- 实时投稿导出：`D:\dsh.data\out\logbook_editor\demo\exported-submissions-01.json`（含真实试投 S07/T08）
- 上期样刊：`D:\dsh.data\out\logbook_editor\demo\archive-01.json`（T01–T06）
- 本机演示：`http://127.0.0.1:8787/show`、`/desk`、`/submit`（服务当前在跑；收稿台只是现场配套工具，**不要把它当主成果替代 AStudio Agent**）

## 1. 在 AStudio 里建立原生项目
1. 打开 AStudio 桌面端，新建/打开本次 HackFlows 的比赛项目（尽量在同一会话里完成，保留 trace）。
2. 确认模型/模式显示为 **Spark-X2.6**（或赛事要求的原生模型）。打开新会话，执行 `/init` 的记录流程（若该环境需初始化项目，用官方方式初始化并把文件放进项目工作区；截图保存显示 `/init` 的画面）。
3. 安装/加载 Skill：优先用环境的「技能创建/导入」安装 `logbook-editor.zip`；若无法导入 zip，解压到项目目录并让 Agent 读取 `SKILL.md`。确认新会话可看到 `logbook-editor` 或成功读取说明。
4. 在项目内准备目录 `work/run-live/`，将 `exported-submissions-01.json`、`archive-01.json` 复制进去（或直接引用原路径，输出写到 `work/run-live/`）。

## 2. 粘贴执行提示词（与录屏稿一致）
见 `02_recording-script.md` 的「AStudio 实跑提示词」。核心：T01–T06 沿用旧角色，只为真实 T08 新写一张卡；高光引文逐字；跑 validator（含 `--prev`）到零错误后构建，并由 Artifact 发布。若提示无法运行 Python：明确记录平台报错，尽量让 Agent 直接按 Schema 写 `archive-02.json` 并人工/其它可用工具校验，但**技能真实调用与生成轨迹仍需保留**；不要谎称已执行。

## 3. 留证据清单（截图/导出）
- [ ] 项目页显示 `/init`、Spark-X2.6、加载的 Skill 名称。
- [ ] 轨迹中实际读取 `SKILL.md`、选角/写作、工具调用、最终输出。
- [ ] validator 的终端输出（X 张卡、引文逐字通过 N 条、0 错误）与 `archive-02.json`。
- [ ] `build_page.py` 输出或 Artifact 发布页面链接/截图（新一期应含 T08）。
- [ ] 若 AStudio 有官方自动打分/系统测评入口或提交回执，截图保存。

## 4. 在 AStudio 环境里可能踩的坑
- **Python 不可用**：先测试 `python --version` 或运行 `validate_archive.py --help`。不可用就如实记录，让 Agent 用原生文件工具写数据，并在案例卡写清楚哪些由 AStudio 完成、哪些由本地工具验证；切勿假称平台跑了本地脚本。也可检查是否能让 AStudio 调用「电脑操作助手」或终端执行本机命令。
- **网络/包**：校验、构建、渲染全部内置零外网依赖；不要 `pip install`。segno 已内置 vendor。
- **文件路径**：Windows 路径含反斜杠时让 Agent 用引号；输出目录提前建好。
- **上下文/时间**：真实投稿只有 7 条、上期 6 卡，量很小；不要贴整份大文件无关内容。若会话卡住，新开仍会保留项目轨迹的会话并说明。
- **真实性**：运行期间不要用本地旧文件冒充 AStudio 新产出；文件名/修改时间/内容（新增 T08）能对应。

## 5. 如果 AStudio 实跑真的不可用（止损计划）
1. 立刻向现场导师/工作人员确认正确入口与限制（今天 14:00 后仍可寻找技术答疑，别等到明早）。
2. 主提交仍按赛道要求交「可访问的部署包 + 演示视频」保底；AStudio 深度 25% 可能拿不全，诚实写明边界，不伪造轨迹。
3. 不要把主赛道换成硬件或 A/B；保留开放选题，凭真运行、完整度与呈现争分。TokenPay 只作为有官方凭据时的第二机会，周日绿色通道复活。
