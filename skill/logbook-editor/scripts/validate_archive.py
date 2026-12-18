#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志 · 样刊校验器（仅用标准库）。

检查三件事：
1. 结构：字段、长度、取值范围是否符合 archive.schema.json 的约定；
2. 出处：每条「今日高光」的 quote 是否真的逐字出现在对应投稿的 raw_text 里；
3. 连续性（可选 --prev）：续刊时同一支队伍是否沿用上期的海洋化身。

退出码：0 = 通过（可以有提醒）；1 = 有错误；2 = 文件读取/格式错误。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ROLEBOOK = ROOT / "assets" / "rolebook.json"
TEAM_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,24}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _utf8_stdout() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.verified_quotes = 0
        self.cards = 0

    def err(self, path: str, msg: str) -> None:
        self.errors.append(f"{path}：{msg}")

    def warn(self, path: str, msg: str) -> None:
        self.warnings.append(f"{path}：{msg}")


def load_json(path: Path, label: str):
    try:
        with path.open("r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        print(f"[文件错误] 找不到{label}：{path}")
    except json.JSONDecodeError as exc:
        print(f"[JSON 错误] {label}不是合法 JSON：{path}（第 {exc.lineno} 行第 {exc.colno} 列：{exc.msg}）")
    except OSError as exc:
        print(f"[读取错误] {label}：{path}（{exc}）")
    return None


def norm(text: str) -> str:
    """忽略一切空白差异，用于逐字引文比对。"""
    return re.sub(r"\s+", "", text)


def text_field(rep: Report, obj: dict, key: str, path: str, lo: int, hi: int, required: bool = True) -> str | None:
    if key not in obj or obj[key] is None:
        if required:
            rep.err(f"{path}.{key}", "缺少必填字段")
        return None
    value = obj[key]
    if not isinstance(value, str):
        rep.err(f"{path}.{key}", "应为字符串")
        return None
    length = len(value)
    if length < lo or length > hi:
        rep.err(f"{path}.{key}", f"长度 {length} 不在 {lo}–{hi} 字范围内")
    if not value.strip():
        rep.err(f"{path}.{key}", "不能是空白字符串")
    return value


def check_meta(rep: Report, meta) -> dict:
    path = "meta"
    if not isinstance(meta, dict):
        rep.err(path, "应为对象")
        return {}
    text_field(rep, meta, "publication", path, 1, 20)
    text_field(rep, meta, "strapline", path, 1, 48)
    text_field(rep, meta, "issue_label", path, 1, 12)
    text_field(rep, meta, "day_label", path, 1, 24)
    text_field(rep, meta, "theme", path, 2, 20)
    text_field(rep, meta, "editor_note", path, 10, 220)
    text_field(rep, meta, "next_teaser", path, 1, 100, required=False)
    text_field(rep, meta, "disclaimer", path, 1, 300, required=False)
    issue_no = meta.get("issue_no")
    if isinstance(issue_no, bool) or not isinstance(issue_no, int) or issue_no < 1:
        rep.err(f"{path}.issue_no", "应为 ≥1 的整数")
    date = meta.get("date")
    if not isinstance(date, str) or not DATE_RE.match(date):
        rep.err(f"{path}.date", "应为 YYYY-MM-DD 格式")
    else:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            rep.err(f"{path}.date", f"不是真实存在的日期：{date}")
    return meta


def check_stats(rep: Report, stats, path: str, stat_keys: list[str]) -> None:
    if not isinstance(stats, dict):
        rep.err(path, "应为对象，包含六个维度的整数")
        return
    for key in stat_keys:
        if key not in stats:
            rep.err(f"{path}.{key}", "缺少该维度")
            continue
        value = stats[key]
        if isinstance(value, bool) or not isinstance(value, int):
            rep.err(f"{path}.{key}", f"应为整数，当前为 {type(value).__name__}")
        elif not 0 <= value <= 100:
            rep.err(f"{path}.{key}", f"取值 {value} 超出 0–100")
    for key in stats:
        if key not in stat_keys:
            rep.err(f"{path}.{key}", "未知维度（仅允许 " + "、".join(stat_keys) + "）")
    values = [v for v in stats.values() if isinstance(v, int) and not isinstance(v, bool)]
    if len(values) == len(stat_keys) and values:
        if max(values) - min(values) < 10:
            rep.warn(path, "六维几乎一样平，角色缺少长板与短板，趣味雷达会不够立体")


def check_archive(rep: Report, archive, rolebook: dict, submissions: dict | None, prev_cast: dict | None) -> None:
    role_keys = [r["key"] for r in rolebook["roles"]]
    stat_keys = [s["key"] for s in rolebook["stats"]]

    if not isinstance(archive, dict):
        rep.err("archive", "顶层应为 JSON 对象")
        return
    if archive.get("schema_version") != "1.0":
        rep.err("schema_version", "必须为字符串 \"1.0\"")

    meta = check_meta(rep, archive.get("meta"))
    cast = archive.get("cast")
    if not isinstance(cast, list):
        rep.err("cast", "应为数组")
        return
    if not cast:
        rep.err("cast", "至少需要一张角色卡")
        return
    if len(cast) > 80:
        rep.err("cast", f"一期最多 80 位（当前 {len(cast)} 位），建议分期刊载")

    rep.cards = len(cast)
    seen_ids: set[str] = set()
    card_team_ids: list[str] = []

    for i, card in enumerate(cast):
        base = f"cast[{i}]"
        if not isinstance(card, dict):
            rep.err(base, "应为对象")
            continue
        team_id = card.get("team_id")
        if not isinstance(team_id, str) or not TEAM_ID_RE.match(team_id):
            rep.err(f"{base}.team_id", "应为 1–24 位字母、数字、下划线或连字符")
            team_id = None
        else:
            base = f"cast[{i}]({team_id})"
            if team_id in seen_ids:
                rep.err(f"{base}.team_id", "team_id 重复，每支队伍只应有一张角色卡")
            seen_ids.add(team_id)
            card_team_ids.append(team_id)

        team_name = text_field(rep, card, "team_name", base, 1, 30)
        text_field(rep, card, "call_sign", base, 2, 16)
        role_key = card.get("role_key")
        if role_key not in role_keys:
            rep.err(f"{base}.role_key", f"未知海洋化身「{role_key}」，只能从 rolebook.json 的 roles 中选")
        text_field(rep, card, "role_title", base, 2, 16, required=False)
        text_field(rep, card, "motto", base, 4, 48)
        reason = text_field(rep, card, "role_change_reason", base, 4, 80, required=False)

        tags = card.get("persona_tags")
        if not isinstance(tags, list):
            rep.err(f"{base}.persona_tags", "应为字符串数组")
        else:
            if not 2 <= len(tags) <= 4:
                rep.err(f"{base}.persona_tags", f"应有 2–4 个标签，当前 {len(tags)} 个")
            seen_tags = set()
            for j, tag in enumerate(tags):
                if not isinstance(tag, str) or not 2 <= len(tag) <= 10:
                    rep.err(f"{base}.persona_tags[{j}]", "应为 2–10 字的字符串")
                elif tag in seen_tags:
                    rep.err(f"{base}.persona_tags[{j}]", f"标签「{tag}」重复")
                else:
                    seen_tags.add(tag)

        check_stats(rep, card.get("stats"), f"{base}.stats", stat_keys)

        highlights = card.get("highlights")
        if not isinstance(highlights, list) or not highlights:
            rep.err(f"{base}.highlights", "应为至少含 1 条的数组")
        else:
            if len(highlights) > 3:
                rep.err(f"{base}.highlights", f"最多 3 条高光，当前 {len(highlights)} 条")
            for j, hl in enumerate(highlights):
                hp = f"{base}.highlights[{j}]"
                if not isinstance(hl, dict):
                    rep.err(hp, "应为对象")
                    continue
                text_field(rep, hl, "title", hp, 2, 28)
                text_field(rep, hl, "comment", hp, 1, 70, required=False)
                quote = text_field(rep, hl, "quote", hp, 4, 160)
                sid = hl.get("source_id")
                if not isinstance(sid, str) or not sid.strip():
                    rep.err(f"{hp}.source_id", "必填：对应投稿的 submission_id")
                    continue
                if submissions is None:
                    continue
                sub = submissions.get(sid)
                if sub is None:
                    rep.err(f"{hp}.source_id", f"投稿 {sid} 不存在")
                    continue
                if team_id and sub.get("team_id") != team_id:
                    rep.err(f"{hp}.source_id", f"{sid} 属于 {sub.get('team_id')}，不能作为 {team_id} 的高光出处")
                    continue
                if quote is None:
                    continue
                raw = sub.get("raw_text")
                if not isinstance(raw, str) or not raw.strip():
                    rep.err(f"{hp}.source_id", f"投稿 {sid} 的 raw_text 为空，无法核验引文")
                    continue
                if norm(quote) not in norm(raw):
                    rep.err(f"{hp}.quote", f"引文未在 {sid} 原文中逐字找到（不能改写或编造）：『{quote}』")
                elif len(norm(quote)) < 4:
                    rep.err(f"{hp}.quote", "有效引文太短，至少 4 个非空白字符")
                else:
                    rep.verified_quotes += 1

        story = card.get("story")
        if not isinstance(story, dict):
            rep.err(f"{base}.story", "应为对象，包含 chapter_title 与 text")
        else:
            text_field(rep, story, "chapter_title", f"{base}.story", 2, 30)
            text = text_field(rep, story, "text", f"{base}.story", 80, 350)
            if text is not None:
                n = len(text.strip())
                if n < 140 or n > 280:
                    rep.warn(f"{base}.story.text", f"当前 {n} 字，建议压到 140–280 字（目标约 150–250 字），大屏更好读")

        badge = card.get("badge")
        if not isinstance(badge, dict):
            rep.err(f"{base}.badge", "应为对象，包含 name 与 reason")
        else:
            text_field(rep, badge, "name", f"{base}.badge", 2, 16)
            text_field(rep, badge, "reason", f"{base}.badge", 4, 80)
        text_field(rep, card, "tomorrow", base, 4, 100)

        if prev_cast is not None and team_id is not None:
            old = prev_cast.get(team_id)
            if old is not None and old.get("role_key") != role_key and not (reason and reason.strip()):
                rep.err(
                    f"{base}.role_key",
                    f"续刊角色漂移：上期为 {old.get('role_key')}，本期为 {role_key}；须沿用，或填写 role_change_reason 说明",
                )
            if old is not None and old.get("role_key") == role_key and reason:
                rep.warn(f"{base}.role_change_reason", "角色未变化，无需填写换角理由")

    if prev_cast is not None:
        for tid in prev_cast:
            if tid not in seen_ids:
                rep.warn("cast", f"上期在册的 {tid} 本期未入册（若已退赛可忽略；若只是漏写请补上）")

    interludes = archive.get("interludes")
    if interludes is not None:
        if not isinstance(interludes, list):
            rep.err("interludes", "应为数组")
        else:
            if len(interludes) > 6:
                rep.err("interludes", f"最多 6 则小剧场，当前 {len(interludes)} 则")
            for i, sc in enumerate(interludes):
                base = f"interludes[{i}]"
                if not isinstance(sc, dict):
                    rep.err(base, "应为对象")
                    continue
                text_field(rep, sc, "title", base, 2, 30)
                text_field(rep, sc, "text", base, 20, 300)
                feats = sc.get("featuring")
                if not isinstance(feats, list) or not feats:
                    rep.err(f"{base}.featuring", "应为非空的 team_id 数组")
                else:
                    if len(feats) > 6:
                        rep.err(f"{base}.featuring", "最多提及 6 支队伍")
                    if len(set(map(str, feats))) != len(feats):
                        rep.err(f"{base}.featuring", "同一支队伍不要重复列出")
                    for k, tid in enumerate(feats):
                        if tid not in seen_ids:
                            rep.err(f"{base}.featuring[{k}]", f"{tid} 不在本期 cast 中")

    if submissions is not None and meta:
        sub_list = submissions
        # 每张卡必须有投稿；反过来，有投稿的队伍应尽量入册
        by_team = {}
        for sid, sub in sub_list.items():
            by_team.setdefault(sub.get("team_id"), []).append(sid)
        for i, card in enumerate(cast):
            if not isinstance(card, dict):
                continue
            tid = card.get("team_id")
            if tid is None:
                continue
            if tid not in by_team:
                rep.err(f"cast[{i}]({tid})", "投稿里没有这支队伍（team_id 对不上？）")
            elif isinstance(card.get("team_name"), str):
                names = {sub_list[s].get("team_name") for s in by_team[tid]}
                if card.get("team_name") not in names:
                    rep.err(
                        f"cast[{i}]({tid}).team_name",
                        f"队名『{card.get('team_name')}』与投稿原文『{'、'.join(str(n) for n in names)}』不一致",
                    )
        for tid, sids in by_team.items():
            if tid not in seen_ids:
                rep.warn("cast", f"投稿队伍 {tid}（{sub_list[sids[0]].get('team_name')}）没有入册")


def load_submissions(rep: Report, path: Path):
    data = load_json(path, "投稿文件")
    if data is None:
        return None
    items = data.get("submissions") if isinstance(data, dict) else None
    if not isinstance(items, list):
        print("[格式错误] 投稿文件顶层应有 submissions 数组")
        return None
    result = {}
    for i, sub in enumerate(items):
        if not isinstance(sub, dict):
            print(f"[格式错误] submissions[{i}] 应为对象")
            return None
        sid = sub.get("submission_id")
        if not isinstance(sid, str) or not sid.strip():
            print(f"[格式错误] submissions[{i}] 缺少 submission_id")
            return None
        if sid in result:
            print(f"[格式错误] submission_id 重复：{sid}")
            return None
        if not isinstance(sub.get("raw_text"), str):
            print(f"[格式错误] 投稿 {sid} 缺少字符串 raw_text")
            return None
        if not isinstance(sub.get("team_id"), str):
            print(f"[格式错误] 投稿 {sid} 缺少字符串 team_id")
            return None
        result[sid] = sub
    return result


def main() -> int:
    _utf8_stdout()
    parser = argparse.ArgumentParser(description="航海日志样刊校验器：结构、引文出处与人设连续性")
    parser.add_argument("archive", type=Path, help="要校验的样刊 JSON")
    parser.add_argument("--submissions", type=Path, default=None, help="队伍投稿 JSON（强烈建议提供，用于逐字核验引文）")
    parser.add_argument("--prev", type=Path, default=None, help="上一期样刊 JSON（用于检查角色连续性）")
    parser.add_argument("--rolebook", type=Path, default=DEFAULT_ROLEBOOK, help="海洋化身谱 JSON")
    args = parser.parse_args()

    rolebook = load_json(args.rolebook, "海洋化身谱")
    archive = load_json(args.archive, "样刊")
    if rolebook is None or archive is None:
        return 2
    submissions = load_submissions(Report(), args.submissions) if args.submissions else None
    if args.submissions and submissions is None:
        return 2
    prev_cast = None
    if args.prev:
        prev = load_json(args.prev, "上期样刊")
        if prev is None:
            return 2
        prev_cast = {}
        if isinstance(prev, dict) and isinstance(prev.get("cast"), list):
            for card in prev["cast"]:
                if isinstance(card, dict) and isinstance(card.get("team_id"), str):
                    prev_cast[card["team_id"]] = card

    rep = Report()
    check_archive(rep, archive, rolebook, submissions, prev_cast)
    if args.prev and isinstance(archive.get("meta"), dict) and prev_cast is not None:
        prev_json = load_json(args.prev, "上期样刊")
        if isinstance(prev_json, dict) and isinstance(prev_json.get("meta"), dict):
            p_no = prev_json["meta"].get("issue_no")
            c_no = archive["meta"].get("issue_no")
            if isinstance(p_no, int) and isinstance(c_no, int) and c_no <= p_no:
                rep.warn("meta.issue_no", f"本期期号 {c_no} 不大于上期 {p_no}，请确认是否递增")

    print("=" * 64)
    print("航海日志 · 样刊校验")
    print(f"样刊：{args.archive}")
    print(f"投稿：{args.submissions if args.submissions else '（未提供，跳过引文核验）'}")
    if args.prev:
        print(f"上期：{args.prev}")
    print("-" * 64)
    for e in rep.errors:
        print(f"[错误] {e}")
    for w in rep.warnings:
        print(f"[提醒] {w}")
    if not rep.errors and not rep.warnings:
        print("没有发现错误或提醒。")
    print("-" * 64)
    print(f"角色卡：{rep.cards} 张")
    if submissions is not None:
        print(f"逐字引文：已核验并通过 {rep.verified_quotes} 条")
    if rep.errors:
        print(f"结果：未通过 · {len(rep.errors)} 个错误 · {len(rep.warnings)} 个提醒")
        print("下一步：只修改被点名的字段；引文必须回到 raw_text 原样复制，不能改写。")
        print("=" * 64)
        return 1
    print(f"结果：通过 · 0 个错误 · {len(rep.warnings)} 个提醒")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
