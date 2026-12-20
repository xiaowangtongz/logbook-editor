#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志 · Logbook Editor｜3 分钟答辩 PPT（深海金青品牌风）"""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

sys.path.insert(0, r"D:\dsh.data\.dsh\skills\pptx-kit")
from pptx_kit import Deck, check, lint, render, RGBColor

ROOT = Path(__file__).resolve().parents[2]
LOGO_DIR = ROOT / "submission" / "brand-logo"
IMG_DIR = ROOT / "submission" / "hackflows-2026-upload"
OUT = Path(__file__).resolve().parent / "航海日志_3分钟答辩.pptx"
ASSET = Path(__file__).resolve().parent / "_assets"
ASSET.mkdir(exist_ok=True)
ARCHIVE_PNG = ASSET / "archive_hero.png"
if not ARCHIVE_PNG.exists():
    Image.open(IMG_DIR / "03_航海档案室_千帆竞发卷首.webp").convert("RGB").save(ARCHIVE_PNG, "PNG", optimize=True)

# ---------- 航海日志品牌色（覆盖工具默认主题） ----------
C = lambda h: RGBColor.from_string(h)
d = Deck(theme="dark", width=13.333, height=7.5, footer="航海日志 · Logbook Editor　｜　HACKFLOWS-2026 · 千帆竞发")
d.olive.update(
    bg=C("071D2B"), panel=C("0D2D3D"), ink=C("FFF1D2"), body=C("B8CFD0"),
    muted=C("86A7AA"), accent=C("F2C879"), accent2=C("73DEDA"), rule=C("214858"),
    strong=C("F2C95F"),
)
d.t.update(head_font="STZhongsong", body_font="Microsoft YaHei", quote_font="Microsoft YaHei", num_font="Bahnschrift")
GOLD, TEAL, MINT, IVORY, BODY, MUTED, DEEP, PANEL, LINE = (
    d.olive["accent"], d.olive["accent2"], C("9DE4B9"), d.olive["ink"], d.olive["body"], d.olive["muted"], d.olive["bg"], d.olive["panel"], d.olive["rule"]
)
LOGO = str(LOGO_DIR / "01_航海日志_圆徽主标_2048.png")


def small_logo(s, x=12.04, y=0.45, w=0.58):
    return d.prs.slides[-1].shapes.add_picture(LOGO, Inches(x), Inches(y), Inches(w), Inches(w))


def pill(s, x, y, w, h, text, fill=None, line=None, color=None, size=9.5, bold=True, font="Microsoft YaHei"):
    sp = d.rect(s, x, y, w, h, fill if fill is not None else PANEL, line=line, lw=0.8, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = d.text(s, x + 0.05, y + 0.002, w - 0.1, h - 0.004, text, size, color or TEAL, bold, font, font, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spc=0.6)
    return sp


def accent_ring(s, x, y, diameter, color=LINE, width=1.1):
    sp = d.rect(s, x, y, diameter, diameter, None, line=color, lw=width, shape=MSO_SHAPE.OVAL)
    return sp


# ============================================================
# 01 · 封面
# ============================================================
s = d.slide()
# 右侧徽记与轨道
accent_ring(s, 7.35, 0.72, 5.65, C("173F52"), 1.1)
accent_ring(s, 7.72, 1.09, 4.91, C("1F5265"), 0.8)
s.shapes.add_picture(LOGO, Inches(7.12), Inches(0.55), Inches(6.05), Inches(6.05))
pill(s, 0.95, 0.72, 4.05, 0.38, "HACKFLOWS-2026  ·  千帆竞发", fill=C("103646"), line=C("2A6273"), color=GOLD, size=10.2, bold=True)
d.text(s, 0.92, 1.52, 6.35, 1.06, "航海日志", 58, GOLD, True, "STZhongsong", "STZhongsong", spc=2.0)
d.text(s, 0.98, 2.64, 6.1, 0.48, "L O G B O O K   E D I T O R", 20, TEAL, True, "Microsoft YaHei", "Microsoft YaHei", spc=1.6)
d.rect(s, 0.97, 3.36, 1.02, 0.055, GOLD, None)
d.text(s, 0.96, 3.72, 6.4, 1.26, "给每支认真做事的团队，\n一张会被转发的真实角色卡。", 22, IVORY, True, "Microsoft YaHei", "Microsoft YaHei", line=1.55)
d.text(s, 0.97, 5.27, 6.15, 0.46, "各帆其色，同赴一片海。", 20, GOLD, True, "STZhongsong", "STZhongsong", spc=1.0)
# 底部三段标签
labels = [("AI AGENT", 0.97, 1.18), ("ASTUDIO SKILL", 2.29, 1.54), ("SPARK-X2.6", 3.97, 1.32)]
for lab, x, w in labels:
    pill(s, x, 6.15, w, 0.34, lab, fill=C("0D303F"), line=C("2A5968"), color=C("BDE3DB"), size=8.8, bold=True)
d.text(s, 5.56, 6.19, 4.5, 0.3, "xiao-wang-tz.cn:8443", 10.5, GOLD, False, "Consolas", "Consolas")
d.footer(s)
d.notes("【约20秒｜封面】各位评委老师好，我们的作品是《航海日志 · Logbook Editor》。千帆竞发，我们想让每一面帆都有自己的风：给每支认真做事的团队，一张会被转发的真实角色卡。")

# ============================================================
# 02 · 问题
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "01  ·  为什么做", "活动每天都有好故事，却留不下来。", "真实努力散落在群聊，活动结束往往只剩进度表与名次。")
# 三张痛点卡
pains = [
    ("01", "人工编辑太费人", "采访、写稿、排版、校对，越到后期越没有内容人力。", GOLD),
    ("02", "普通模板没记忆", "统一格式的进度表读完就忘，团队缺少身份感与转发意愿。", TEAL),
    ("03", "直接让 AI 写不敢信", "可能编造成绩、虚构原话，反而伤害真实的活动。", C("F0A88C")),
]
for i, (no, title, desc, col) in enumerate(pains):
    y = 2.66 + i * 1.18
    d.rect(s, 0.95, y, 7.08, 1.0, PANEL, None, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    d.rect(s, 0.95, y + 0.18, 0.055, 0.64, col, None)
    d.text(s, 1.23, y + 0.25, 0.62, 0.4, no, 21, col, True, "Bahnschrift", "Bahnschrift")
    d.text(s, 1.95, y + 0.16, 5.75, 0.36, title, 16.5, IVORY, True)
    d.text(s, 1.95, y + 0.56, 5.75, 0.32, desc, 11.2, BODY, False)
# 右侧大引语
d.rect(s, 8.42, 2.63, 3.96, 3.64, C("0E3445"), C("235366"), 0.9, MSO_SHAPE.ROUNDED_RECTANGLE)
d.text(s, 8.80, 2.98, 3.2, 0.30, "一个不该被浪费的机会", 10.5, TEAL, True, spc=1.2)
d.text(s, 8.78, 3.47, 3.25, 2.05, "“热闹的现场，\n不该只剩\n几页进度表。”", 29, IVORY, True, "STZhongsong", "STZhongsong", line=1.42)
d.rect(s, 8.80, 5.74, 0.45, 0.045, GOLD, None)
d.text(s, 8.80, 5.87, 3.22, 0.23, "没时间  ·  没记忆  ·  不敢信 AI", 10.2, GOLD, True, spc=0.6)
d.text(s, 0.97, 6.44, 11.35, 0.34, "机会：把每天的真实记录，变成可被看见、可被转发、能连载的内容资产。", 12.3, TEAL, True)
d.footer(s)
d.notes("【约23秒｜痛点】但活动里最珍贵的进展常常散在群聊：熬夜修好的 Bug、队友临时补位、方案推倒重来。活动结束只剩进度表和名次。人工编辑太费人，普通模板没有记忆，直接让 AI 写又怕编造。我们想让它既被温柔看见，又不牺牲真实。")

# ============================================================
# 03 · 我们的答案
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "02  ·  我们的答案", "一支会写、会记、会自证的 AI 编辑部。", "不是“又一个 AI 总结器”，而是从真实记录到可信出版的一整套系统。")
pillars = [
    ("写", "会写", "把事实写成故事", "Spark-X2.6 读取真实队志，\n为每队创作海洋化身、呼号、\n六维、高光与连载故事。", GOLD),
    ("记", "会记", "角色跨期续航", "旧队沿用同一海洋化身，\n只有新队才开新角色。\n三期连载，越写越有记忆。", TEAL),
    ("证", "会自证", "事实与想象分开", "高光逐字回查原稿；\n故事与六维明示为趣味设定。\n校验不通过，不发布。", MINT),
]
for i, (glyph, title, sub, body, col) in enumerate(pillars):
    x = 0.95 + i * 3.88
    d.rect(s, x, 2.63, 3.58, 2.98, PANEL, C("214859"), 0.8, MSO_SHAPE.ROUNDED_RECTANGLE)
    d.rect(s, x, 2.63, 3.58, 0.055, col, None)
    accent_ring(s, x + 0.28, 2.89, 0.78, col, 1.2)
    d.text(s, x + 0.28, 2.89, 0.78, 0.78, glyph, 29, col, True, "STZhongsong", "STZhongsong", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    d.text(s, x + 1.22, 2.91, 2.16, 0.4, title, 19, col, True, "STZhongsong", "STZhongsong")
    d.text(s, x + 1.22, 3.34, 2.16, 0.27, sub, 10.4, IVORY, True, spc=0.5)
    d.text(s, x + 0.30, 4.03, 2.99, 1.30, body, 11.6, BODY, False, line=1.55)
d.rect(s, 0.95, 5.93, 11.43, 0.69, C("123A49"), None, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
d.text(s, 1.15, 6.06, 11.02, 0.43, "AI 可以浪漫地想象一支团队像哪片海，但不能虚构他们做过什么。", 16.5, GOLD, True, "Microsoft YaHei", "Microsoft YaHei", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spc=0.5)
d.footer(s)
d.notes("【约23秒｜方案】所以《航海日志》是一支会写、会记、会自证的 AI 编辑部。会写：Spark-X2.6 把真实队志写成一只有化身、呼号、六维和故事的角色卡。会记：旧队一直沿用同一化身，新队才开新角色。会自证：每句高光逐字回查原文，故事和六维明示为趣味脑补。")

# ============================================================
# 04 · 现场闭环
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "03  ·  现场闭环", "一张真实投稿，如何变成一期杂志？", "收稿、互动、AI 编辑、校验、发布、归档——已经在同一套系统里跑通。")
steps = [
    ("01", "收", "手机投稿", "扫码写真实队志\n队名容错归队\n一队可持续补充", GOLD),
    ("02", "热", "应援大屏", "为喜欢的队伍点灯\n实时进度与灯塔榜\n全场从旁观到参与", TEAL),
    ("03", "编", "Spark 写卡", "读投稿、化身谱\n与上一期样刊\n原生 Spark 创作", GOLD),
    ("04", "验", "逐字回查", "来源稿号可追溯\n字字匹配原始投稿\n不通过就不发布", MINT),
    ("05", "发", "H5 样刊", "单文件自包含\n图鉴 · 大屏巡礼\n实时稿箱 3 秒同步", TEAL),
    ("06", "藏", "航海档案室", "三期时间线原件\n跨期角色名册\n搜索、筛选、回看", GOLD),
]
for i, (no, glyph, title, body, col) in enumerate(steps):
    x = 0.95 + i * 1.926
    w = 1.79
    d.rect(s, x, 2.62, w, 3.29, PANEL, C("214654"), 0.75, MSO_SHAPE.ROUNDED_RECTANGLE)
    d.text(s, x + 0.15, 2.80, 0.55, 0.25, no, 9.2, col, True, "Bahnschrift", "Bahnschrift", spc=0.9)
    accent_ring(s, x + 0.14, 3.12, 0.68, col, 1.2)
    d.text(s, x + 0.14, 3.12, 0.68, 0.68, glyph, 26, col, True, "STZhongsong", "STZhongsong", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    d.text(s, x + 0.15, 3.95, w - 0.26, 0.32, title, 14.5, IVORY, True)
    d.text(s, x + 0.15, 4.38, w - 0.24, 1.22, body, 9.7, BODY, False, line=1.58)
    if i < 5:
        d.text(s, x + w + 0.012, 3.30, 0.12, 0.26, "›", 19, GOLD, True, "Microsoft YaHei", "Microsoft YaHei", align=PP_ALIGN.CENTER)
d.text(s, 0.97, 6.21, 11.35, 0.32, "已经真实上线：独立域名 xiao-wang-tz.cn:8443　·　实时稿箱　·　值班台　·　应援墙　·　大屏", 12.0, TEAL, True, align=PP_ALIGN.CENTER, spc=0.25)
d.text(s, 0.97, 6.58, 11.35, 0.25, "开源仓库：github.com/xiaowangtongz/logbook-editor", 9.5, MUTED, False, "Consolas", "Consolas", align=PP_ALIGN.CENTER)
d.footer(s)
d.notes("【约24秒｜闭环】现场闭环已经真实上线：手机扫码投稿，观众应援点灯，大屏实时显示；Spark 写卡、程序校验并构建单文件 H5；实时稿箱同步新一期；值班台催稿、导出、复制战报；所有期次进入航海档案室。AI 不是孤立聊天，而是整支现场编辑部。")

# ============================================================
# 05 · AStudio 原生深度
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "04  ·  ASTUDIO 原生深度", "不是套壳调用，是 Agent 的多步实跑。", "Skill + Spark-X2.6 High + 文件、脚本、工具调用与回读自检。")
# 证据截图（自带深色卡片框，已裁剪不含原文原句）
evidence = str(IMG_DIR / "06_AStudio原生精修证据_16x9.png")
pic = s.shapes.add_picture(evidence, Inches(0.95), Inches(2.55), Inches(6.68), Inches(3.7575))
pic.line.color.rgb = C("285366"); pic.line.width = Pt(1)
d.text(s, 0.97, 6.39, 6.65, 0.26, "AStudio · Spark-X2.6 High 原生精修实拍（已裁剪）", 8.8, MUTED, False)
# 右侧四点
bullets = [
    ("可安装 Skill", "写作边界 · 12 种海洋化身谱 · Schema · 校验/构建工具", GOLD),
    ("真工具闭环", "读投稿与上期 → 写脚本 → 校验 → 构建 H5 → 回读自检", TEAL),
    ("第二期原生", "Spark 写出 7 张角色卡、18 条逐字引文；初航鲸 T08 入港", GOLD),
    ("第三期原生精修", "T09 → 海豚「浪尖小喵」；原 7 张旧卡逐字段完全不变", MINT),
]
for i, (head_, body_, col) in enumerate(bullets):
    y = 2.60 + i * 0.95
    d.rect(s, 7.96, y + 0.06, 0.045, 0.66, col, None)
    d.text(s, 8.18, y, 4.13, 0.30, head_, 14.5, col, True)
    d.text(s, 8.18, y + 0.35, 4.13, 0.48, body_, 10.8, BODY, False, line=1.48)
d.text(s, 8.18, 6.38, 4.13, 0.25, "generated_by = astudio_spark_x2.6", 9.3, TEAL, False, "Consolas", "Consolas")
d.footer(s)
d.notes("【约28秒｜AStudio原生】最核心的是 AStudio 原生深度。我们选择 Spark-X2.6 High，它真正读投稿和上期样刊、写脚本、调用校验器与构建工具、回读自检。第二期原生写出七张卡；今天第三期原生精修，把新队 T09 创作成海豚浪尖小喵，而原来的七张角色卡逐字段完全没变。")

# ============================================================
# 06 · 可信 AI × 生产完成度
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "05  ·  可信 AI × 生产完成度", "能上线、可核验，才是真完成度。", "公开质检不是装饰，是真实校验器的输出；所有引擎来源如实标注。")
d.stats(s, [("8", "张", "在刊角色卡 · 第三期"), ("19", "条", "高光引语逐字通过"), ("0", "错误", "0 提醒 · 公开质检"), ("54", "条", "三期累计引文核验")], x=0.95, y=2.58, w=2.67, h=1.56, gap=0.25, num_size=38)
# 质检横条
d.rect(s, 0.95, 4.46, 11.43, 0.70, C("103847"), C("2F756F"), 1.1, MSO_SHAPE.ROUNDED_RECTANGLE)
d.text(s, 1.18, 4.59, 11.0, 0.44, "✓  出刊质检：8 张角色卡 · 19 条高光引语逐字通过 · 0 错误 / 0 提醒", 15.6, TEAL, True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spc=0.25)
# 左下：如实标注引擎
d.rect(s, 0.95, 5.44, 5.52, 1.12, PANEL, C("214859"), 0.8, MSO_SHAPE.ROUNDED_RECTANGLE)
d.text(s, 1.20, 5.58, 5.0, 0.28, "引擎如实标注，不拿模板冒充 AI", 13.2, GOLD, True)
d.text(s, 1.20, 5.93, 5.02, 0.50, "第三期 Spark 原生精修　·　第二期 Spark 原生\n创刊版早期样式　·　快速模板仅兜底并标“非大模型”", 10.2, BODY, False, line=1.45)
# 右下：真实生产
d.rect(s, 6.70, 5.44, 5.68, 1.12, PANEL, C("214859"), 0.8, MSO_SHAPE.ROUNDED_RECTANGLE)
d.text(s, 6.95, 5.58, 5.2, 0.28, "真实生产护栏", 13.2, GOLD, True)
d.text(s, 6.95, 5.93, 5.18, 0.50, "阿里云 ECS · HTTPS · 鲁ICP备2026079413号\n线程锁与原子写　·　权限隔离　·　备份回滚　·　公共状态无原文", 10.2, BODY, False, line=1.45)
d.footer(s)
d.notes("【约25秒｜可信与工程】我们坚持：AI 可以浪漫想象一支团队像哪片海，但不能虚构它做过什么。每条引文带稿号、逐字核验。最终第三期八张卡、十九条引文通过、零错误零提醒，三期累计五十四条。模型不可用时离线模板兜底，但明确标非大模型，不冒充 Spark。")

# ============================================================
# 07 · 产品延申：航海档案室
# ============================================================
s = d.slide(); small_logo(s)
d.head(s, "06  ·  产品延申", "千帆竞发，不是千帆同色。", "各帆其色，同赴一片海；竞发，是彼此照亮。")
archive = str(ARCHIVE_PNG)
pic = s.shapes.add_picture(archive, Inches(0.95), Inches(2.61), Inches(5.96), Inches(3.3525))
pic.line.color.rgb = C("285366"); pic.line.width = Pt(1)
d.text(s, 0.97, 6.06, 5.93, 0.26, "公网实拍 · 航海档案室 /archive：三期时间线 · 往期原件 · 跨期名册", 8.8, MUTED, False)
# 右侧两行两列数据卡（同一行每行2项）
d.stats(s, [("3", "期", "连载已归档 · 原件可回看"), ("21", "次", "角色卡亮相 · 连续性")], x=7.12, y=2.61, w=2.52, h=1.50, gap=0.20, num_size=35)
d.stats(s, [("8", "位", "航海者 · 6 位全勤 3 期"), ("8/12", "", "海洋化身已登场")], x=7.12, y=4.25, w=2.52, h=1.50, gap=0.20, num_size=35)
d.text(s, 7.14, 5.96, 5.20, 0.54, "T08 初航鲸续航 2 期　·　T09 浪尖小喵新入港\n虎鲸、鲨鱼、章鱼、河豚，留给下一支队伍。", 10.3, IVORY, True, line=1.52)
d.text(s, 7.14, 6.58, 5.20, 0.25, "可按 全部 / 续航老友 / 新入港 筛选，也可搜呼号或化身", 9.2, MUTED, False)
d.footer(s)
d.notes("【约23秒｜产品延申】单篇不是终点，连载才有记忆。公开的航海档案室收藏三期原件：二十一次角色亮相、八位航海者、五十四条核验；六队全勤、初航鲸续航、浪尖小喵新入港。还能搜索筛选。这正是千帆竞发：各帆其色，同赴一片海。")

# ============================================================
# 08 · 价值与结尾
# ============================================================
s = d.slide()
s.shapes.add_picture(LOGO, Inches(6.02), Inches(0.22), Inches(1.30), Inches(1.30))
d.text(s, 0.95, 1.50, 11.43, 0.30, "航海日志 · LOGBOOK EDITOR　｜　HACKFLOWS-2026 · 千帆竞发", 10.2, GOLD, True, align=PP_ALIGN.CENTER, spc=1.5)
d.text(s, 0.70, 2.08, 11.93, 0.74, "AI 负责让努力被看见，", 34, IVORY, True, "STZhongsong", "STZhongsong", align=PP_ALIGN.CENTER, spc=0.5)
d.text(s, 0.70, 2.91, 11.93, 0.78, "我们负责让看见有根据。", 34, GOLD, True, "STZhongsong", "STZhongsong", align=PP_ALIGN.CENTER, spc=0.5)
# 三个价值
values = [("主办方", "低成本、可传播、可复盘的内容资产", TEAL), ("参与团队", "被看见的独特身份与连续故事", GOLD), ("观众与赞助方", "从旁观到参与的群像叙事", MINT)]
for i, (who, val, col) in enumerate(values):
    x = 0.95 + i * 3.87
    d.rect(s, x, 4.10, 3.56, 0.95, PANEL, C("235164"), 0.8, MSO_SHAPE.ROUNDED_RECTANGLE)
    d.text(s, x + 0.22, 4.22, 3.12, 0.29, who, 13.0, col, True)
    d.text(s, x + 0.22, 4.57, 3.12, 0.30, val, 11.1, IVORY, False)
d.text(s, 0.95, 5.60, 11.43, 0.56, "千帆竞发 · 各帆其色，同赴一片海", 26, GOLD, True, "STZhongsong", "STZhongsong", align=PP_ALIGN.CENTER, spc=2.2)
d.text(s, 0.95, 6.29, 11.43, 0.30, "让每支认真做事的队伍被看见，让每一句高光有据可查。", 13.0, IVORY, True, align=PP_ALIGN.CENTER, spc=0.7)
d.text(s, 0.95, 6.74, 11.43, 0.26, "xiao-wang-tz.cn:8443　·　/archive　·　github.com/xiaowangtongz/logbook-editor", 9.4, TEAL, False, "Consolas", "Consolas", align=PP_ALIGN.CENTER)
d.footer(s)
d.notes("【约21秒｜价值与结尾】它已在阿里云真实运行；给主办方低成本内容资产，给团队被看见的身份，给观众参与感。AI 负责让努力被看见，我们负责让看见有根据。千帆竞发，各帆其色，同赴一片海。谢谢评委。")

# ---------- save + QA ----------
OUT.parent.mkdir(parents=True, exist_ok=True)
d.save(str(OUT))
print("SAVED", OUT, OUT.stat().st_size)
for label, fn in [("CHECK", check), ("LINT", lint)]:
    try:
        res = fn(str(OUT)); print(label, "count", len(res)); [print(" ", x) for x in res[:30]]
    except Exception as exc:
        print(label, "ERROR", type(exc).__name__, str(exc)[:300])
