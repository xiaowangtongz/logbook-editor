#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志 v2.2 · 一键快速入册（本地确定性模板，不调用大模型，不编造事实）。

用途：管理员在值班台确认后，为新交稿但尚未入册的队伍快速生成一张可校验的
角色卡，沿用上一期所有旧角色，生成下一期 archive。高光引文只取投稿原文；
剧情为编辑部模板脑补并明确标注。以后接入云端大模型时，可用 AI 引擎替换本模块。
"""
from __future__ import annotations

import copy
import hashlib
import re
from datetime import datetime


class QuickEditorError(Exception):
    pass


# 同一角色在不同队伍复用时仍保持稳定的底色。数值是趣味叙事设定，不是能力测评。
ROLE_STATS = {
    "blue_whale": {"stamina": 92, "speed": 48, "imagination": 78, "steadiness": 88, "showmanship": 45, "camaraderie": 75},
    "orca": {"stamina": 83, "speed": 72, "imagination": 70, "steadiness": 74, "showmanship": 80, "camaraderie": 94},
    "dolphin": {"stamina": 74, "speed": 95, "imagination": 80, "steadiness": 56, "showmanship": 94, "camaraderie": 78},
    "shark": {"stamina": 88, "speed": 86, "imagination": 64, "steadiness": 72, "showmanship": 66, "camaraderie": 58},
    "otter": {"stamina": 82, "speed": 80, "imagination": 72, "steadiness": 88, "showmanship": 60, "camaraderie": 74},
    "octopus": {"stamina": 86, "speed": 83, "imagination": 76, "steadiness": 70, "showmanship": 68, "camaraderie": 72},
    "squid": {"stamina": 64, "speed": 82, "imagination": 97, "steadiness": 46, "showmanship": 86, "camaraderie": 75},
    "lanternfish": {"stamina": 88, "speed": 52, "imagination": 70, "steadiness": 93, "showmanship": 48, "camaraderie": 77},
    "pufferfish": {"stamina": 78, "speed": 63, "imagination": 65, "steadiness": 94, "showmanship": 74, "camaraderie": 72},
    "tropical_fish": {"stamina": 70, "speed": 76, "imagination": 95, "steadiness": 68, "showmanship": 96, "camaraderie": 82},
    "hermit_crab": {"stamina": 68, "speed": 81, "imagination": 78, "steadiness": 64, "showmanship": 59, "camaraderie": 70},
    "sea_turtle": {"stamina": 92, "speed": 42, "imagination": 65, "steadiness": 97, "showmanship": 46, "camaraderie": 76},
}
CALLSIGNS = {
    "blue_whale": "深蓝新帆", "orca": "黑白领航", "dolphin": "浪尖银箭", "shark": "破浪利刃",
    "otter": "贝壳工匠", "octopus": "八腕新星", "squid": "墨色流星", "lanternfish": "微光守夜",
    "pufferfish": "圆鳍哨兵", "tropical_fish": "七色鳞光", "hermit_crab": "借风小壳", "sea_turtle": "慢航新页",
}
MOTTOS = {
    "blue_whale": "把第一块龙骨钉稳，再谈万里远航。", "orca": "先把彼此护在队形里，再一起追浪。",
    "dolphin": "浪一推，就先跃出去看看。", "shark": "认准一处暗流，把力气用在刀刃上。",
    "otter": "把第一枚零件磨亮，总能拼成想要的光。", "octopus": "新来的触手有点害羞，但每一根都愿意帮忙。",
    "squid": "先喷一团彩墨，再挑最亮的那一点画成星。", "lanternfish": "新灯刚刚点亮，先把脚边这一小片海看清。",
    "pufferfish": "先鼓足勇气，再把小小的心愿说给海风听。", "tropical_fish": "不急着定义颜色，先把今天画成第一笔亮色。",
    "hermit_crab": "找到合身的壳，故事才有地方慢慢长大。", "sea_turtle": "慢慢来，第一页也要留下认真的墨迹。",
}


def _cn_num(n: int) -> str:
    digits = "零一二三四五六七八九"
    if 1 <= n < 10:
        return digits[n]
    if n == 10:
        return "十"
    if 10 < n < 20:
        return "十" + digits[n % 10]
    if 20 <= n < 100:
        tens, ones = divmod(n, 10)
        return digits[tens] + "十" + (digits[ones] if ones else "")
    return str(n)


def _role_cues(role: dict) -> list[str]:
    raw = str(role.get("cues") or "")
    items = [x.strip() for x in re.split(r"[、,，;；/]", raw) if x.strip()]
    return items


def _pick_role(text: str, used: set[str], roles: list[dict]) -> dict:
    """先按化身线索匹配，再优先使用尚未登场的化身，最后按 rolebook 顺序稳定选择。"""
    if not roles:
        raise QuickEditorError("化身谱为空，无法选角。")
    fresh = [r for r in roles if r.get("key") not in used] or list(roles)
    best, best_score = None, -1
    for r in fresh:
        score = sum(1 for cue in _role_cues(r) if len(cue) >= 2 and cue in text)
        if score > best_score:
            best, best_score = r, score
    if best is None:
        best = fresh[0]
    # 多个候选同分时，用队伍内容做稳定轮转，避免永远选到列表第一项；不参与已用角色优先。
    if best_score <= 0 and len(fresh) > 1:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        # 当前仅作为轻量分散；若有任何线索命中，则完全遵循线索。
        best = fresh[digest[0] % len(fresh)]
    return best


def _jitter(base: int, seed: bytes, index: int) -> int:
    return max(0, min(100, base + (seed[index] % 9) - 4))


def _pick_quote(raw: str) -> str:
    text = str(raw or "").strip()
    if len(text) < 4:
        raise QuickEditorError("投稿原文太短，无法逐字摘出至少 4 个字的高光引文。")
    return text[:160]


def _build_card(team: dict, subs: list[dict], issue_no: int, role: dict, used_callsigns: set[str], labels: dict[str, str]) -> dict:
    tid, name = team["team_id"], team["team_name"]
    role_key = role["key"]
    latest = max(subs, key=lambda s: (str(s.get("received_at") or ""), str(s.get("submission_id") or "")))
    raw = str(latest.get("raw_text") or "").strip()
    quote = _pick_quote(raw)
    project = next((t.get("project") for t in [team] if t.get("project")), "") or ""
    text_for_role = f"{name} {project} {raw}"
    tags = _role_cues(role)[:3]
    while len(tags) < 2:
        tags.append("新页初航" if len(tags) == 0 else "现场新光")
    tags = [t[:10] for t in tags][:3]
    if len(set(tags)) != len(tags):
        tags = ["新页初航", "初来乍到"]
    seed = hashlib.sha256((tid + raw).encode("utf-8")).digest()
    base = ROLE_STATS.get(role_key, {k: 70 for k in ["stamina", "speed", "imagination", "steadiness", "showmanship", "camaraderie"]})
    stats = {k: _jitter(int(base[k]), seed, i) for i, k in enumerate(base)}
    if max(stats.values()) - min(stats.values()) < 10:
        stats["imagination"] = min(100, max(stats.values()) + 6)
    call_sign = CALLSIGNS.get(role_key, f"{role.get('name', '海洋')}新帆")
    if call_sign in used_callsigns:
        call_sign = f"{call_sign}{tid[-2:]}"
    used_callsigns.add(call_sign)
    story_text = (
        f"{labels}的船队里，新面孔「{name}」递上了自己的第一份队志，留下 {len(raw)} 个字的原话。"
        f"没有预先写好的角色设定，也没有被修饰过的豪言，它只是把今天真实的一小段经历放上甲板，让全场先看见自己的名字。"
        f"从这段记录出发，本期的{role.get('name', '海洋')}化身愿意把「{tags[0]}」与「{tags[1]}」作为底色，陪这支新队从第一页慢慢写向下一章。"
        f"需要说明的是，角色与剧情由编辑部按快速入册模板做的浪漫化脑补，并非能力测评，也不是新增的投稿事实；明天的航线，仍由「{name}」亲手写下。"
    )
    if len(story_text) > 280:
        story_text = story_text[:278] + "。"
    if len(story_text) < 140:
        story_text += "愿你带着今天这份真实的勇气继续向前，让下一段航程比今天更明亮。"
    badge_reason = f"奖励新队「{name}」在{labels}第一次交稿，带着{tags[0]}与{tags[1]}的底色正式入港。"
    if len(badge_reason) > 80:
        badge_reason = badge_reason[:79] + "。"
    return {
        "team_id": tid,
        "team_name": name,
        "call_sign": call_sign[:16],
        "role_key": role_key,
        "role_title": str(role.get("archetype", role.get("name", "新航者")))[:16],
        "motto": MOTTOS.get(role_key, "把今天这一桨划稳，再让海风记住我们的名字。"),
        "persona_tags": tags,
        "stats": stats,
        "highlights": [{
            "title": "新队来稿 · 原话为证",
            "quote": quote,
            "source_id": latest["submission_id"],
            "comment": f"第一份队志已经抵达，{name}正式向全场报到。",
        }],
        "story": {"chapter_title": f"新章 · {call_sign}入港", "text": story_text},
        "badge": {"name": f"{role.get('name', '海洋')}初航勋章"[:16], "reason": badge_reason},
        "tomorrow": f"明天，「{name}」会把这份刚刚亮起的微光带向哪片海？"[:100],
        "generated_by": "quick_template_v1",
        "editor_mode": "quick_template",
    }


def quick_induct(prev_archive: dict, submissions_payload: dict, rolebook: dict, team_ids: list[str] | None = None, today: str | None = None) -> dict:
    """返回 `{archive, added}`。只生成数据，不写文件；调用方负责校验、构建和原子发布。"""
    if not isinstance(prev_archive, dict) or not isinstance(prev_archive.get("cast"), list) or not prev_archive["cast"]:
        raise QuickEditorError("找不到上一期已发布样刊数据，无法延续角色。")
    subs_list = submissions_payload.get("submissions") if isinstance(submissions_payload, dict) else None
    if not isinstance(subs_list, list):
        raise QuickEditorError("投稿导出格式不正确。")
    roles = rolebook.get("roles") if isinstance(rolebook, dict) else None
    if not isinstance(roles, list) or not roles:
        raise QuickEditorError("无法读取海洋化身谱。")
    prev_cast = prev_archive["cast"]
    by_team: dict[str, list[dict]] = {}
    for s in subs_list:
        if isinstance(s, dict) and s.get("team_id"):
            by_team.setdefault(s["team_id"], []).append(s)
    existing_ids = {c.get("team_id") for c in prev_cast if isinstance(c, dict)}
    pending = [tid for tid in by_team if tid not in existing_ids]
    pending.sort(key=lambda tid: (max(str(s.get("received_at") or "") for s in by_team[tid]), tid))
    if not pending:
        raise QuickEditorError("当前没有待入册的新队——所有已交稿队伍都已经登册。")
    if team_ids is None:
        selected = pending
    else:
        selected = []
        for tid in team_ids:
            if tid not in by_team:
                raise QuickEditorError(f"队伍 {tid} 还没有投稿，不能入册。")
            if tid in existing_ids:
                raise QuickEditorError(f"队伍 {tid} 已经在当前样刊入册，无需重复入册。")
            if tid not in pending:
                raise QuickEditorError(f"队伍 {tid} 当前不在待入册列表。")
            if tid not in selected:
                selected.append(tid)
        if not selected:
            raise QuickEditorError("请选择至少一支待入册队伍。")
    team_info = {}
    for t in submissions_payload.get("teams_by_id", []):
        if isinstance(t, dict) and t.get("team_id"):
            team_info[t["team_id"]] = t
    prev_no = int(prev_archive.get("meta", {}).get("issue_no", 1))
    issue_no = prev_no + 1
    label = f"第{_cn_num(issue_no)}期"
    now_date = today or datetime.now().astimezone().strftime("%Y-%m-%d")
    new_archive = copy.deepcopy(prev_archive)
    new_archive["schema_version"] = "1.0"
    meta = new_archive.setdefault("meta", {})
    meta["issue_no"] = issue_no
    meta["issue_label"] = label
    meta["date"] = now_date
    meta["theme"] = "新页初航，灯火又添"[:20]
    meta["editor_note"] = (
        f"这一期仍是熟悉的船队，又添了 {len(selected)} 张新面孔。老角色的航迹按原样保留；"
        f"新入港的队伍第一次交上队志，编辑部用「快速入册」模板为 TA 写下第一张角色卡。"
        f"角色与剧情属于浪漫化设定，高光引语仍逐字取自原始投稿；下一章，等现场继续写。"
    )[:220]
    meta["next_teaser"] = "新入港的船已经亮灯，下一阵风会把它带向哪片海？"[:100]
    meta["editor_mode"] = "quick_template"
    meta["editor_mode_note"] = "新队由离线确定性模板快速入册，不是大模型生成；旧卡原样沿用上期。"
    used_roles = {c.get("role_key") for c in prev_cast if isinstance(c, dict)}
    used_callsigns = {str(c.get("call_sign")) for c in prev_cast if isinstance(c, dict)}
    added = []
    for tid in selected:
        team = team_info.get(tid) or {"team_id": tid, "team_name": by_team[tid][0].get("team_name", tid)}
        raw_all = " ".join(str(s.get("raw_text") or "") for s in by_team[tid])
        project = team.get("project") or by_team[tid][0].get("project") or ""
        role = _pick_role(f"{team['team_name']} {project} {raw_all}", used_roles, roles)
        used_roles.add(role["key"])
        card = _build_card(team, by_team[tid], issue_no, role, used_callsigns, label)
        new_archive["cast"].append(card)
        added.append({"team_id": tid, "team_name": team["team_name"], "role_key": role["key"], "role_name": role.get("name"), "call_sign": card["call_sign"], "source_id": card["highlights"][0]["source_id"]})
    new_archive["interludes"] = []  # 快速模板不自动编造新的群像小剧场；旧卡内容原样保留。
    return {"archive": new_archive, "added": added, "issue_no": issue_no, "issue_label": label}
