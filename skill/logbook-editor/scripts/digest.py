#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把上一期样刊压成一页「续写摘要」，供上下文有限的 Agent 续刊时读取。

用法：
    python scripts/digest.py archive/issue-01.json --out archive/digest-01.md

不依赖上一期的投稿全文，只保留续写人设真正需要的字段。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description="生成上期样刊的紧凑续写摘要")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path, default=None, help="写入 Markdown 文件；省略则打印到标准输出")
    args = parser.parse_args()

    try:
        data = json.loads(args.archive.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        print(f"[文件错误] 找不到样刊：{args.archive}")
        return 2
    except json.JSONDecodeError as exc:
        print(f"[JSON 错误] 第 {exc.lineno} 行第 {exc.colno} 列：{exc.msg}")
        return 2

    meta = data.get("meta", {}) if isinstance(data, dict) else {}
    cast = data.get("cast", []) if isinstance(data, dict) else []
    lines: list[str] = []
    lines.append(f"# 上期续写摘要 · 航海日志 第 {meta.get('issue_no', '?')} 期（{meta.get('date', '?')}）")
    lines.append("")
    lines.append(f"- 期名：{meta.get('issue_label', '')}｜主题：{meta.get('theme', '')}｜{meta.get('day_label', '')}")
    lines.append(f"- 上期手记：{meta.get('editor_note', '')}")
    lines.append("- 续写铁律：下表角色的 `role_key` 必须原样沿用；如确需换角，在角色卡填 `role_change_reason`。已发生的事可引用，不许改写或加码；新发生的事只能来自本期投稿。")
    lines.append("")
    lines.append("## 上期角色档案")
    for card in cast:
        if not isinstance(card, dict):
            continue
        lines.append("")
        lines.append(f"### {card.get('team_id', '?')}｜{card.get('team_name', '?')}｜呼号「{card.get('call_sign', '?')}」")
        lines.append(f"- 海洋化身：`{card.get('role_key', '?')}`（{card.get('role_title') or '默认称号'}）")
        lines.append(f"- 标签：{'、'.join(card.get('persona_tags', [])) or '—'}")
        lines.append(f"- 台词：{card.get('motto', '')}")
        lines.append(f"- 上期勋章：{card.get('badge', {}).get('name', '')}")
        story = card.get("story", {}) if isinstance(card.get("story"), dict) else {}
        lines.append(f"- 上期剧情《{story.get('chapter_title', '')}》：{story.get('text', '')}")
        lines.append(f"- 上期留下的悬念：{card.get('tomorrow', '')}")
        stats = card.get("stats", {}) if isinstance(card.get("stats"), dict) else {}
        if stats:
            lines.append("- 上期六维：" + "、".join(f"{k}={v}" for k, v in stats.items()))
    interludes = data.get("interludes") or []
    if interludes:
        lines.append("")
        lines.append("## 上期小剧场（编辑部脑补，不是事实；续写时不要当成真实发生）")
        for sc in interludes:
            if isinstance(sc, dict):
                lines.append(f"- 《{sc.get('title', '')}》{'、'.join(sc.get('featuring', []))}：{sc.get('text', '')}")
    text = "\n".join(lines).strip() + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"已写入续写摘要：{args.out}（{len(text)} 字符）")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
