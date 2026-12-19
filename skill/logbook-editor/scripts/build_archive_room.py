#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志 v2.4 · 航海档案室构建器。

读取一个显式 sources JSON（每期：archive、已构建的自包含 H5、真实校验计数、
引擎/样式说明、摘要），复制往期 H5 原件，并计算跨期角色连续性，生成公开只读
的 archive/manifest.json，供 desk_server 的 /api/archive 与 /archive 页面使用。

只使用公开的样刊内容与角色设定，不读取收稿原文、不修改任何 archive/H5 原件。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ROLEBOOK = ROOT / "assets" / "rolebook.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def build(spec_path: Path) -> dict:
    spec = load_json(spec_path)
    base = spec_path.parent
    out = (base / spec.get("output", "archive-room")).resolve()
    rolebook = load_json(DEFAULT_ROLEBOOK)
    roles = {r["key"]: r for r in rolebook["roles"]}
    entries = spec.get("issues") or []
    if not entries:
        raise ValueError("sources.issues 为空")
    out.mkdir(parents=True, exist_ok=True)
    seen: dict[str, dict] = {}
    issues = []
    used_roles: set[str] = set()
    for ent in sorted(entries, key=lambda x: int(x["archive_issue_no"])):
        arc_path = (base / ent["archive"]).resolve()
        html_path = (base / ent["html"]).resolve()
        archive = load_json(arc_path)
        meta = archive.get("meta", {})
        no = int(meta["issue_no"])
        if no != int(ent["archive_issue_no"]):
            raise ValueError(f"{arc_path}: 配置期号与 archive 不一致")
        issue_dir = out / f"issue-{no:02d}"
        issue_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(html_path, issue_dir / "index.html")
        cast_public = []
        for card in archive.get("cast", []):
            tid = card["team_id"]
            role = roles.get(card.get("role_key"), {})
            prev = seen.get(tid)
            is_new = prev is None
            first_issue = no if is_new else prev["first_issue"]
            appearances = 1 if is_new else prev["appearances"] + 1
            seen[tid] = {"team_id": tid, "team_name": card["team_name"], "call_sign": card.get("call_sign", ""), "role_key": card.get("role_key", ""), "role_name": role.get("name", "航海者"), "role_emoji": role.get("emoji", "✦"), "role_color": role.get("color", "#F2C879"), "role_title": card.get("role_title") or role.get("archetype", "航海者"), "first_issue": first_issue, "appearances": appearances, "issue_numbers": (prev["issue_numbers"] if prev else []) + [no], "latest_issue": no}
            used_roles.add(card.get("role_key", ""))
            entry = dict(seen[tid])
            entry["is_new"] = is_new
            entry["status"] = "new" if is_new else "returning"
            cast_public.append(entry)
        issues.append({
            "issue_no": no, "issue_label": meta.get("issue_label", f"第{no}期"), "theme": meta.get("theme", ""),
            "date": meta.get("date", ""), "day_label": meta.get("day_label", ""), "card_count": len(cast_public),
            "verified_quotes": int(ent.get("verified_quotes", 0)), "errors": int(ent.get("errors", 0)), "warnings": int(ent.get("warnings", 0)),
            "engine_label": ent.get("engine_label", "编辑部出刊"), "engine_kind": ent.get("engine_kind", "editorial"),
            "summary": ent.get("summary", ""), "href": f"/archive/issue-{no:02d}.html", "cast": cast_public,
            "source_sha256": hashlib.sha256(html_path.read_bytes()).hexdigest(),
        })
    latest = max(x["issue_no"] for x in issues)
    for issue in issues:
        issue["is_current"] = issue["issue_no"] == latest
        for c in issue["cast"]:
            c["status_label"] = "新入港" if c["is_new"] else "续航"
    travellers = []
    for t in sorted(seen.values(), key=lambda x: (x["issue_numbers"][0], x["team_id"])):
        t = dict(t)
        if len(t["issue_numbers"]) >= len(issues) and len(issues) > 1:
            t["status"] = "full_voyage"; t["status_label"] = f"全勤续航 · {t['appearances']} 期"
        elif t["first_issue"] == latest:
            t["status"] = "newcomer"; t["status_label"] = f"新入港 · 第 {latest} 期"
        elif t["appearances"] > 1:
            t["status"] = "returning"; t["status_label"] = f"续航 · {t['appearances']} 期"
        else:
            t["status"] = "one_voyage"; t["status_label"] = "曾登刊 · 1 期"
        travellers.append(t)
    total_appearances = sum(i["card_count"] for i in issues)
    manifest = {
        "schema_version": "1.0", "publication": "航海日志", "archive_title": "航海档案室",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "latest_issue": latest,
        "totals": {"issues": len(issues), "card_appearances": total_appearances, "unique_travellers": len(travellers), "recurring_travellers": sum(1 for t in travellers if t["appearances"] > 1), "new_in_latest": sum(1 for i in issues if i["issue_no"] == latest for c in i["cast"] if c["is_new"]), "verified_quotes": sum(i["verified_quotes"] for i in issues), "roles_used": len(used_roles), "roles_total": len(roles)},
        "dormant_roles": [{"key": k, "name": v.get("name", k), "emoji": v.get("emoji", "✦"), "archetype": v.get("archetype", ""), "color": v.get("color", "#F2C879")} for k, v in roles.items() if k not in used_roles],
        "issues": issues, "travellers": travellers,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="构建航海档案室：往期回看 + 跨期名册 manifest")
    ap.add_argument("sources", type=Path, help="档案来源配置 JSON（相对路径以该文件所在目录为基准）")
    args = ap.parse_args()
    try:
        m = build(args.sources.resolve())
    except Exception as exc:
        print(f"[构建失败] {exc}")
        return 2
    print(f"航海档案室已生成：{m['totals']['issues']} 期｜{m['totals']['card_appearances']} 次角色卡亮相｜{m['totals']['unique_travellers']} 位航海者｜{m['totals']['verified_quotes']} 条引文核验｜{m['totals']['roles_used']}/{m['totals']['roles_total']} 个化身")
    for i in m["issues"]:
        print(f"  第{i['issue_no']:02d}期 {i['issue_label']}「{i['theme']}」 {i['card_count']} 卡 / {i['verified_quotes']} 引文 / {i['engine_label']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
