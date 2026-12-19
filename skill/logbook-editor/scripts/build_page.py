#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把一期样刊 + 海洋化身谱注入单文件 H5 模板。

用法：
    python scripts/build_page.py archive/issue-01.json -o site/index.html

产物是完全自包含的静态页面：无 CDN、无外链字体、无网络请求，直接双击可用，
也可以作为 Artifact / 静态托管页面上传发布。每次改了 archive.json 重跑即可。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = ROOT / "templates" / "index.template.html"
DEFAULT_ROLEBOOK = ROOT / "assets" / "rolebook.json"
PLACEHOLDER_ROLEBOOK = "__LOGBOOK_ROLEBOOK_JSON__"
PLACEHOLDER_ARCHIVE = "__LOGBOOK_ARCHIVE_JSON__"


def load_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        print(f"[文件错误] 找不到{label}：{path}")
    except json.JSONDecodeError as exc:
        print(f"[JSON 错误] {label}不是合法 JSON：{path}（第 {exc.lineno} 行第 {exc.colno} 列：{exc.msg}）")
    return None


def to_js(obj) -> str:
    """UTF-8 安全地嵌进 <script>：防止 </script> 与行分隔符截断脚本。"""
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    # Escape every "<" so "</script>" and "<!--" can never close or confuse the script block.
    return (
        text.replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description="构建《航海日志》单文件 H5 样刊")
    parser.add_argument("archive", type=Path, help="validate_archive.py 校验通过的样刊 JSON")
    parser.add_argument("-o", "--output", type=Path, required=True, help="输出 HTML 路径")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--rolebook", type=Path, default=DEFAULT_ROLEBOOK)
    args = parser.parse_args()

    archive = load_json(args.archive, "样刊")
    rolebook = load_json(args.rolebook, "海洋化身谱")
    if archive is None or rolebook is None:
        return 2
    try:
        template = args.template.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"[文件错误] 无法读取模板：{args.template}（{exc}）")
        return 2
    for marker in (PLACEHOLDER_ROLEBOOK, PLACEHOLDER_ARCHIVE):
        if marker not in template:
            print(f"[模板错误] 模板缺少注入占位符 {marker}")
            return 2
    if not isinstance(archive, dict) or not isinstance(archive.get("cast"), list) or not isinstance(rolebook.get("roles"), list):
        print("[格式错误] 样刊或海洋化身谱结构不对；请先通过 validate_archive.py")
        return 2

    html = template.replace(PLACEHOLDER_ROLEBOOK, to_js(rolebook)).replace(PLACEHOLDER_ARCHIVE, to_js(archive))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    meta = archive.get("meta", {})
    # v2.1：与样刊同目录写一份轻量入册元数据，供 desk_server 的实时稿箱识别“新交稿但尚未入册”的队伍。
    edition = {
        "issue_no": meta.get("issue_no"),
        "issue_label": meta.get("issue_label", ""),
        "theme": meta.get("theme", ""),
        "date": meta.get("date", ""),
        "day_label": meta.get("day_label", ""),
        "strapline": meta.get("strapline", ""),
        "cast": [{"team_id": c.get("team_id"), "team_name": c.get("team_name")} for c in archive["cast"] if isinstance(c, dict)],
    }
    edition_path = args.output.with_name("edition.json")
    edition_path.write_text(json.dumps(edition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("已生成自包含 H5：")
    print(f"  文件：{args.output}")
    print(f"  入册元数据：{edition_path}（{len(edition['cast'])} 支已入册）")
    print(f"  期号：第 {meta.get('issue_no', '?')} 期 · {meta.get('issue_label', '')}｜{meta.get('theme', '')}")
    print(f"  角色卡：{len(archive['cast'])} 张｜海洋化身：{len(rolebook['roles'])} 种")
    print(f"  体积：{args.output.stat().st_size:,} 字节（无外部依赖）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
