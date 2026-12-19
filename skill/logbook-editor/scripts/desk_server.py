#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志 · 收稿台 / 值班台（仅 Python 标准库）。

一个给黑客松现场用的小型投稿服务：
  /submit  手机友好的投稿页：选队伍或现场报名 → 写下今天的真实队志；
  /desk    仅本机可开的「收稿值班台」：进度、催稿名单、来稿流水、导出；
  /api/*   供页面与 Agent 使用的 JSON 接口（导出格式直接喂给 validate_archive.py）；
  /        返回 --site 指定的最新样刊 H5（每次请求现读文件，重新构建后刷新即可）。

典型用法（在活动局域网里收集投稿）：
  python scripts/desk_server.py --data-dir work/desk --day 01 \
      --event "HACKFLOWS S1" --day-label "DAY 01 · OPEN" \
      --site work/site/index.html --host 0.0.0.0 --port 8787

安全边界：/desk、/api/desk、/api/export、/api/teams 只允许来自本机回环地址的请求；
公网/局域网只暴露投稿页、样刊与最小状态。/api/export 含投稿原文，不要公开转发。
"""
from __future__ import annotations

import argparse
import copy
import hmac
import io
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import unicodedata
from http.cookies import SimpleCookie
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

from quick_editor import QuickEditorError, quick_induct

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
VERSION = "2.4.2"
ADMIN_COOKIE = "logbook_admin"
ADMIN_TTL = 12 * 3600
# 二维码用内置的纯 Python segno（BSD-3-Clause，见 vendor/LICENSE-segno.txt），
# 随技能一起分发，无需安装、无需联网。
sys.path.insert(0, str(ROOT / "vendor"))
try:
    import segno  # type: ignore
except Exception:  # pragma: no cover - 仅在 vendor 被误删时发生
    segno = None
MAX_BODY = 64 * 1024
DAY_RE = re.compile(r"^[A-Za-z0-9_-]{1,16}$")
LOOPBACK = {"127.0.0.1", "::1", "::ffff:127.0.0.1"}
SUBMISSION_RULE = (
    "每支队伍每天至少提交一条。source_type 为 text；raw_text 保留原话，"
    "编辑部不改写。如需提交截图/手写稿，请先用 OCR 转成 raw_text 再粘贴。"
)


class DeskError(Exception):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field
        self.message = message


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def clean_inline(value, max_len: int, field: str, label: str, required: bool = False) -> str:
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise DeskError(field, f"{label}格式不对，应为文字。")
    value = " ".join(value.split())
    if required and not value:
        raise DeskError(field, f"请填写{label}。")
    if len(value) > max_len:
        raise DeskError(field, f"{label}最多 {max_len} 个字（当前 {len(value)} 字）。")
    return value


def team_key(name: str) -> str:
    """队名匹配键：忽略大小写、全半角、空白、标点与表情差异。

    展示与归档仍保留队伍第一次报名时的正式队名；只有「是否同一队」的判断用此键。
    例如「报错 收容所！」「报错收容所」「报错，收容所」都会归到同一支队。
    """
    normalized = unicodedata.normalize("NFKC", str(name or ""))
    return "".join(ch.casefold() for ch in normalized if ch.isalnum())


def clean_team_name(value) -> str:
    name = clean_inline(value, 30, "team_name", "队伍名", required=True)
    if not team_key(name):
        raise DeskError("team_name", "队名里至少要有文字、数字或字母，不能只有标点或表情。")
    return name


def clean_raw_text(value) -> str:
    if not isinstance(value, str):
        raise DeskError("raw_text", "请写下今天的队志。")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    # 保留换行与制表符，去掉其他不可见控制字符；不删改任何正文、数字、标点。
    value = "".join(ch for ch in value if ch in "\n\t" or ord(ch) >= 32).strip()
    if len(value) < 8:
        raise DeskError("raw_text", "队志太短了：至少写 8 个字，让编辑部看见你们今天做了什么。")
    if len(value) > 3000:
        raise DeskError("raw_text", f"队志最多 3000 字（当前 {len(value)} 字）；可以先挑今天最重要的事写。")
    if not any(ch.isalnum() for ch in value):
        raise DeskError("raw_text", "队志里至少要有文字、数字或字母，不能只有标点或表情。")
    return value


class DeskStore:
    def __init__(self, data_file: Path, event_name: str, event_date: str, day_label: str) -> None:
        self.lock = threading.RLock()
        self.data_file = data_file
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        if self.data_file.exists():
            try:
                self.data = json.loads(self.data_file.read_text(encoding="utf-8-sig"))
                if not isinstance(self.data, dict) or not isinstance(self.data.get("teams"), list) or not isinstance(self.data.get("submissions"), list):
                    raise ValueError("根结构应为包含 teams 与 submissions 的对象")
                if not isinstance(self.data.get("cheers"), dict):
                    self.data["cheers"] = {}
            except Exception as exc:
                raise RuntimeError(f"数据文件无法读取或已损坏：{self.data_file}（{exc}）") from exc
            self._sync_counters()
        else:
            self.data = {
                "schema": "logbook-desk/1.0",
                "event": {"name": event_name, "date": event_date, "day_label": day_label},
                "counters": {"team": 1, "submission": 1},
                "teams": [],
                "submissions": [],
                "cheers": {},
            }
            self._persist()

    def _max_num(self, items, key, prefix):
        best = 0
        for item in items:
            val = item.get(key, "")
            if isinstance(val, str) and val.startswith(prefix):
                tail = val[len(prefix):]
                if tail.isdigit():
                    best = max(best, int(tail))
        return best

    def _sync_counters(self) -> None:
        counters = self.data.setdefault("counters", {})
        counters["team"] = max(int(counters.get("team", 1)), self._max_num(self.data["teams"], "team_id", "T") + 1)
        counters["submission"] = max(int(counters.get("submission", 1)), self._max_num(self.data["submissions"], "submission_id", "S") + 1)

    def _persist(self) -> None:
        tmp = self.data_file.with_name(self.data_file.name + ".tmp")
        payload = json.dumps(self.data, ensure_ascii=False, indent=2) + "\n"
        tmp.write_text(payload, encoding="utf-8")
        os.replace(tmp, self.data_file)

    def _new_team(self, name: str, project: str) -> dict:
        num = int(self.data["counters"]["team"])
        existing_ids = {t.get("team_id") for t in self.data["teams"]}
        while f"T{num:02d}" in existing_ids:
            num += 1
        team = {"team_id": f"T{num:02d}", "team_name": name, "project": project, "created_at": now_iso()}
        self.data["teams"].append(team)
        self.data["counters"]["team"] = num + 1
        return team

    def register_team(self, payload: dict) -> tuple[dict, bool]:
        with self.lock:
            name = clean_team_name(payload.get("team_name"))
            project = clean_inline(payload.get("project", ""), 80, "project", "一句话项目")
            key = team_key(name)
            for team in self.data["teams"]:
                if team_key(str(team.get("team_name", ""))) == key:
                    if project and not team.get("project"):
                        team["project"] = project
                        self._persist()
                        return copy.deepcopy(team), False
                    return copy.deepcopy(team), False
            team = self._new_team(name, project)
            self._persist()
            return copy.deepcopy(team), True

    def add_submission(self, payload: dict) -> dict:
        if not isinstance(payload, dict):
            raise DeskError("form", "投稿内容格式不对。")
        raw_text = clean_raw_text(payload.get("raw_text"))
        project = clean_inline(payload.get("project", ""), 80, "project", "一句话项目")
        with self.lock:
            team = None
            resolution = ""
            team_id = payload.get("team_id")
            if isinstance(team_id, str) and team_id.strip():
                team_id = team_id.strip()
                team = next((t for t in self.data["teams"] if t.get("team_id") == team_id), None)
                if team is None:
                    raise DeskError("team_id", "没有找到这支队伍，请直接输入你们的队名重新提交。")
                resolution = "existing_by_id"
                if project and project != team.get("project", ""):
                    team["project"] = project
            else:
                name = clean_team_name(payload.get("team_name"))
                key = team_key(name)
                team = next((t for t in self.data["teams"] if team_key(str(t.get("team_name", ""))) == key), None)
                if team is None:
                    team = self._new_team(name, project)
                    resolution = "created_new"
                else:
                    resolution = "existing_by_name"
                    if project and project != team.get("project", ""):
                        team["project"] = project
            num = int(self.data["counters"]["submission"])
            existing_sids = {s.get("submission_id") for s in self.data["submissions"]}
            while f"S{num:02d}" in existing_sids:
                num += 1
            submission = {
                "submission_id": f"S{num:02d}",
                "team_id": team["team_id"],
                "team_name": team["team_name"],
                "project": team.get("project", ""),
                "source_type": "text",
                "received_at": now_iso(),
                "raw_text": raw_text,
            }
            self.data["submissions"].append(submission)
            self.data["counters"]["submission"] = num + 1
            self._persist()
            return {
                "submission": copy.deepcopy(submission),
                "team": copy.deepcopy(team),
                "resolution": resolution,
                "stats": self._stats(),
            }

    def _stats(self) -> dict:
        submissions = self.data["submissions"]
        counts = {}
        latest = {}
        for sub in submissions:
            tid = sub.get("team_id")
            counts[tid] = counts.get(tid, 0) + 1
            latest[tid] = sub.get("received_at")
        submitted_teams = sum(1 for t in self.data["teams"] if counts.get(t.get("team_id"), 0) > 0)
        total_teams = len(self.data["teams"])
        return {
            "teams": total_teams,
            "submitted_teams": submitted_teams,
            "waiting_teams": total_teams - submitted_teams,
            "submissions": len(submissions),
        }

    def add_cheer(self, payload: dict) -> dict:
        """现场应援：每收到一次点灯，为对应队伍的人气 +1。仅作活动趣味互动，不是专业评审投票。"""
        if not isinstance(payload, dict):
            raise DeskError("form", "应援内容格式不对。")
        tid = payload.get("team_id")
        if not isinstance(tid, str) or not re.match(r"^T[0-9]{2,4}$", tid.strip()):
            raise DeskError("team_id", "请选择一支已报名的队伍。")
        tid = tid.strip()
        with self.lock:
            team = next((t for t in self.data["teams"] if t.get("team_id") == tid), None)
            if team is None:
                raise DeskError("team_id", "没有找到这支队伍，请刷新页面后再试。")
            cheers = self.data.setdefault("cheers", {})
            try:
                count = int(cheers.get(tid, 0)) + 1
            except (TypeError, ValueError):
                count = 1
            cheers[tid] = count
            self._persist()
            total = sum(int(v) for v in cheers.values() if isinstance(v, (int, float)))
            return {"team_id": tid, "team_name": team.get("team_name"), "cheer_count": count, "cheer_total": total}

    def public_state(self) -> dict:
        with self.lock:
            counts = {}
            latest = {}
            cheers = self.data.get("cheers") if isinstance(self.data.get("cheers"), dict) else {}
            for sub in self.data["submissions"]:
                tid = sub.get("team_id")
                counts[tid] = counts.get(tid, 0) + 1
                latest[tid] = sub.get("received_at")
            teams = []
            for team in self.data["teams"]:
                tid = team.get("team_id")
                teams.append({
                    "team_id": tid,
                    "team_name": team.get("team_name"),
                    "project": team.get("project", ""),
                    "submitted_today": counts.get(tid, 0) > 0,
                    "submission_count": counts.get(tid, 0),
                    "last_submission_at": latest.get(tid),
                    "cheer_count": max(0, int(cheers.get(tid, 0) or 0)),
                })
            cheer_total = sum(t["cheer_count"] for t in teams)
            recent = []
            for sub in list(reversed(self.data["submissions"]))[:8]:
                recent.append({
                    "submission_id": sub.get("submission_id"),
                    "team_id": sub.get("team_id"),
                    "team_name": sub.get("team_name"),
                    "received_at": sub.get("received_at"),
                    "length": len(sub.get("raw_text", "")),
                })
            return {"ok": True, "service": "logbook-desk", "event": copy.deepcopy(self.data["event"]), "stats": self._stats(), "teams": teams, "recent": recent, "cheer_total": cheer_total}

    def desk_snapshot(self) -> dict:
        with self.lock:
            snap = self.public_state()
            snap["submissions"] = copy.deepcopy(list(reversed(self.data["submissions"])))
            return snap

    def export_payload(self) -> dict:
        with self.lock:
            return {
                "event": copy.deepcopy(self.data["event"]),
                "submission_rule": SUBMISSION_RULE,
                "exported_at": now_iso(),
                "submissions": copy.deepcopy(self.data["submissions"]),
            }

    def delete_submission(self, submission_id: str) -> dict:
        """软撤回：从活动稿件移到 deleted_submissions 存档，不删除原文、不复用稿号。"""
        with self.lock:
            for index, sub in enumerate(self.data["submissions"]):
                if sub.get("submission_id") == submission_id:
                    removed = self.data["submissions"].pop(index)
                    self.data.setdefault("deleted_submissions", []).append({
                        "deleted_at": now_iso(),
                        "submission": copy.deepcopy(removed),
                    })
                    self._persist()
                    return {"submission_id": submission_id, "team_id": removed.get("team_id"), "team_name": removed.get("team_name"), "stats": self._stats()}
            raise KeyError(submission_id)


def get_lan_ip() -> str | None:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.settimeout(0.2)
            sock.connect(("10.255.255.255", 1))
            ip = sock.getsockname()[0]
        finally:
            sock.close()
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    try:
        ip = socket.gethostbyname(socket.gethostname())
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    return None


def with_nav(html: bytes, admin: bool = False, live: bool = False) -> bytes:
    """给本地服务返回的每个 HTML 页面注入统一导航脚本；文件本身保持自包含。"""
    marker = b"</body>"
    at = html.lower().rfind(marker)
    script = (b'\n<script>window.__LOGBOOK_ADMIN__=true;</script>\n' if admin else b'') + (b'<script src="/live.js" defer></script>\n' if live else b'') + b'<script src="/nav.js" defer></script>\n'
    # 公网统一备案公示：已自带精致页脚的页面用 data-logbook-icp="owned" 标明，避免重复注入。
    legal = b""
    if b'data-logbook-icp="owned"' not in html:
        legal = (
            '\n<footer data-logbook-icp="global" style="position:relative;z-index:3;padding:18px 16px 26px;text-align:center;'
            "font:11px/1.85 'Microsoft YaHei','PingFang SC',sans-serif;letter-spacing:.04em;color:#829b9f;background:transparent;\">"
            '<a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer" '
            'style="color:#a9c7c3;text-decoration:none;border-bottom:1px solid rgba(127,227,224,.28);padding-bottom:1px;">'
            '鲁ICP备2026079413号</a><span> · 航海日志 · 公网服务 xiao-wang-tz.cn</span></footer>\n'
        ).encode("utf-8")
    injection = legal + script
    if at == -1:
        return html + injection
    return html[:at] + injection + html[at:]


class Handler(BaseHTTPRequestHandler):
    server_version = "LogbookDesk/" + VERSION
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # 保持后台安静；启动信息与异常另行打印
        return

    def _send(self, status: int, body: bytes, content_type: str, extra: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if extra:
            for key, value in extra.items():
                self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def _json(self, status: int, obj, extra: dict | None = None) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8", extra)

    def _html(self, status: int, text: str) -> None:
        self._send(status, text.encode("utf-8"), "text/html; charset=utf-8")

    def _page(self, data: bytes, live: bool = False) -> None:
        self._send(200, with_nav(data, admin=self._is_admin(), live=live), "text/html; charset=utf-8")

    def _redirect(self, location: str) -> None:
        self._send(302, b"", "text/html; charset=utf-8", {"Location": location})

    def _is_local(self) -> bool:
        return (self.client_address[0] or "") in LOOPBACK

    def _session_token(self) -> str:
        raw = self.headers.get("Cookie") or ""
        if not raw:
            return ""
        try:
            jar = SimpleCookie()
            jar.load(raw)
            morsel = jar.get(ADMIN_COOKIE)
            return morsel.value if morsel else ""
        except Exception:
            return ""

    def _is_admin(self) -> bool:
        if not getattr(self.server, "public_url", None):
            return self._is_local()
        token = self._session_token()
        if not token:
            return False
        with self.server.sessions_lock:
            expiry = self.server.sessions.get(token, 0)
            if expiry and expiry > time.time():
                return True
            self.server.sessions.pop(token, None)
        return False

    def _require_admin_api(self) -> bool:
        if self._is_admin():
            return False
        if getattr(self.server, "public_url", None):
            self._json(401, {"ok": False, "error": "需要管理员登录。", "login": "/admin/login"})
        else:
            self._json(403, {"ok": False, "error": "值班台与导出仅限本机访问。"})
        return True

    def _require_admin_page(self) -> bool:
        if self._is_admin():
            return False
        if getattr(self.server, "public_url", None):
            self._redirect("/admin/login?next=" + quote(urlparse(self.path).path, safe="/"))
        else:
            self._json(403, {"ok": False, "error": "值班台与导出仅限本机访问。"})
        return True

    def _session_cookie(self, token: str, max_age: int) -> str:
        secure = "; Secure" if str(getattr(self.server, "public_url", "") or "").startswith("https://") else ""
        return f"{ADMIN_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={max_age}{secure}"

    def _forbid_remote(self) -> bool:
        return self._require_admin_api()

    def _read_site(self) -> bytes | None:
        try:
            return self.server.site_path.read_text(encoding="utf-8").encode("utf-8")
        except OSError:
            return None

    def _read_edition(self):
        """读取当前已发布样刊的入册元数据（与静态 H5 放在同一目录的 edition.json）。"""
        path = getattr(self.server, "edition_path", None)
        if not path:
            return None
        try:
            obj = json.loads(Path(path).read_text(encoding="utf-8-sig"))
            if not isinstance(obj, dict) or not isinstance(obj.get("cast"), list):
                return None
            result = {
                "issue_no": obj.get("issue_no"),
                "issue_label": obj.get("issue_label", ""),
                "theme": obj.get("theme", ""),
                "date": obj.get("date", ""),
                "card_count": len(obj["cast"]),
                "cast": [{"team_id": x.get("team_id"), "team_name": x.get("team_name")} for x in obj["cast"] if isinstance(x, dict)],
            }
            # v2.3：可选的出刊质检清单（由真实校验器结果写入，与当前期号不匹配则忽略）。
            try:
                quality = json.loads(Path(path).with_name("quality.json").read_text(encoding="utf-8-sig"))
                if isinstance(quality, dict) and quality.get("issue_no") == result["issue_no"]:
                    result["quality"] = {k: quality.get(k) for k in ("issue_no", "issue_label", "editorial_engine", "engine_kind", "cards", "verified_quotes", "errors", "warnings", "verified_at") if k in quality}
            except Exception:
                pass
            return result
        except Exception:
            return None

    def _quick_induct_publish(self, payload: dict) -> dict:
        """管理员一键快速入册：离线模板生成新卡 → 续刊校验 → 构建 H5/edition → 原子发布。"""
        if not isinstance(payload, dict):
            raise QuickEditorError("请求格式不正确。")
        if payload.get("all"):
            team_ids = None
        else:
            raw_ids = payload.get("team_ids")
            if raw_ids is None and payload.get("team_id"):
                raw_ids = [payload.get("team_id")]
            if not isinstance(raw_ids, list) or not raw_ids or not all(isinstance(x, str) and x.strip() for x in raw_ids):
                raise QuickEditorError("请选择要入册的队伍。")
            team_ids = [x.strip() for x in raw_ids]
        source_path = Path(getattr(self.server, "source_archive_path", "") or "")
        if not str(source_path) or not source_path.is_file():
            raise QuickEditorError("尚未配置已发布样刊的源数据 archive-current.json，不能自动入册。请先用编辑部流程发布首期。")
        scripts_dir = Path(__file__).resolve().parent
        rolebook_path = ROOT / "assets" / "rolebook.json"
        with self.server.editor_lock:
            try:
                prev_archive = json.loads(source_path.read_text(encoding="utf-8-sig"))
                rolebook = json.loads(rolebook_path.read_text(encoding="utf-8-sig"))
            except Exception as exc:
                raise QuickEditorError(f"读取上期样刊或化身谱失败：{exc}") from exc
            export = self.server.store.export_payload()
            export["teams_by_id"] = copy.deepcopy(self.server.store.data["teams"])
            result = quick_induct(prev_archive, export, rolebook, team_ids)
            new_archive = result["archive"]
            new_no = int(result["issue_no"])
            data_dir = self.server.store.data_file.parent
            editions_dir = data_dir / "editions"
            editions_dir.mkdir(parents=True, exist_ok=True)
            work = data_dir / f"editor-work-{secrets.token_hex(6)}"
            work.mkdir(parents=True, exist_ok=False)
            try:
                arc_tmp = work / "archive.json"
                arc_bytes = (json.dumps(new_archive, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                arc_tmp.write_bytes(arc_bytes)
                subs_tmp = work / "submissions.json"
                subs_tmp.write_text(json.dumps(export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                val = subprocess.run(
                    [sys.executable, str(scripts_dir / "validate_archive.py"), str(arc_tmp), "--submissions", str(subs_tmp), "--prev", str(source_path)],
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40,
                )
                val_out = (val.stdout or "") + (val.stderr or "")
                if val.returncode != 0 or "0 个错误" not in val_out:
                    tail = " ".join(val_out.strip().splitlines()[-8:])
                    raise QuickEditorError(f"续刊校验未通过，未发布任何内容：{tail[:500]}")
                cards_m = re.search(r"角色卡：(\d+) 张", val_out)
                quotes_m = re.search(r"已核验并通过 (\d+) 条", val_out)
                warn_m = re.search(r"(\d+) 个提醒", val_out)
                out_dir = work / "site"
                out_dir.mkdir()
                bld = subprocess.run(
                    [sys.executable, str(scripts_dir / "build_page.py"), str(arc_tmp), "-o", str(out_dir / "index.html")],
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40,
                )
                if bld.returncode != 0 or not (out_dir / "index.html").is_file() or not (out_dir / "edition.json").is_file():
                    raise QuickEditorError("构建新一期 H5 失败，未发布任何内容。" + ((bld.stderr or "")[:200]))
                index_bytes = (out_dir / "index.html").read_bytes()
                edition_bytes = (out_dir / "edition.json").read_bytes()
                quality_obj = {
                    "issue_no": new_no, "issue_label": result["issue_label"],
                    "editorial_engine": "离线模板 quick_template_v1（非大模型）", "engine_kind": "quick_template",
                    "cards": int(cards_m.group(1)) if cards_m else len(new_archive["cast"]),
                    "verified_quotes": int(quotes_m.group(1)) if quotes_m else 0,
                    "errors": 0, "warnings": int(warn_m.group(1)) if warn_m else 0,
                    "verified_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                }
                quality_bytes = (json.dumps(quality_obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                # 留存新数据与旧线上文件备份（都在我们自己的数据目录内）。
                (editions_dir / f"archive-{new_no:02d}.json").write_bytes(arc_bytes)
                backup_dir = editions_dir / "backups"
                backup_dir.mkdir(exist_ok=True)
                prev_no = int(prev_archive.get("meta", {}).get("issue_no", 0))
                site_file = Path(self.server.site_path)
                edition_file = Path(self.server.edition_path)
                quality_file = edition_file.with_name("quality.json")
                for src, label in [(site_file, f"issue{prev_no:02d}-index.html"), (edition_file, f"issue{prev_no:02d}-edition.json"), (quality_file, f"issue{prev_no:02d}-quality.json"), (source_path, f"issue{prev_no:02d}-archive.json")]:
                    if src.is_file():
                        shutil.copy2(src, backup_dir / label)
                # 同目录原子替换；edition.json 由 build_page 自动生成，入册名单与 H5 同步。
                for target, data in [(edition_file, edition_bytes), (quality_file, quality_bytes), (site_file, index_bytes), (source_path, arc_bytes)]:
                    tmp = target.with_name(target.name + ".publish-tmp")
                    tmp.write_bytes(data)
                    try:
                        os.chmod(tmp, 0o644)
                    except OSError:
                        pass
                    os.replace(tmp, target)
                return {
                    "ok": True, "mode": "quick_template", "issue_no": new_no, "issue_label": result["issue_label"],
                    "added": result["added"], "team_name": result["added"][0]["team_name"], "card_count": int(cards_m.group(1)) if cards_m else len(new_archive["cast"]),
                    "verified_quotes": int(quotes_m.group(1)) if quotes_m else 0, "warnings": int(warn_m.group(1)) if warn_m else 0,
                    "editorial_engine": quality_obj["editorial_engine"],
                    "archive": str(editions_dir / f"archive-{new_no:02d}.json"),
                }
            finally:
                shutil.rmtree(work, ignore_errors=True)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query)
            if path in ("/", "/index.html"):
                html = self._read_site()
                if html is None:
                    self._html(200, "<!doctype html><meta charset='utf-8'><title>航海日志 · 等待出刊</title>"
                                    "<body style='background:#071b2b;color:#f5edd9;font-family:sans-serif;padding:48px;line-height:1.9'>"
                                    "<h1>样刊还没印出来</h1><p>请先让 Agent 根据投稿生成 archive 并运行 build_page.py，然后再刷新本页。</p>"
                                    "<p>队伍可以先到 <a style='color:#7fe3e0' href='/submit'>投稿台</a> 交稿；主编可以打开本机的 "
                                    "<a style='color:#7fe3e0' href='/desk'>收稿值班台</a>。</p></body>")
                else:
                    self._page(html, live=True)
                return
            if path in ("/submit", "/submit/"):
                try:
                    data = (TEMPLATES / "submit.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>投稿页模板缺失。</p>")
                    return
                self._page(data)
                return
            if path in ("/cheer", "/cheer/"):
                try:
                    data = (TEMPLATES / "cheer.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>应援页模板缺失。</p>")
                    return
                self._page(data)
                return
            if path in ("/admin/login", "/admin/login/"):
                try:
                    data = (TEMPLATES / "admin-login.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>登录页模板缺失。</p>")
                    return
                self._send(200, data, "text/html; charset=utf-8")
                return
            if path == "/api/admin/session":
                self._json(200, {"ok": True, "admin": self._is_admin(), "cloud": bool(getattr(self.server, "public_url", None))})
                return
            if path in ("/hub", "/hub/"):
                if self._require_admin_page():
                    return
                try:
                    data = (TEMPLATES / "hub.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>工作台目录模板缺失。</p>")
                    return
                self._page(data)
                return
            if path in ("/desk", "/desk/"):
                if self._require_admin_page():
                    return
                try:
                    data = (TEMPLATES / "desk.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>值班台模板缺失。</p>")
                    return
                self._page(data)
                return
            if path in ("/show", "/show/"):
                if self._require_admin_page():
                    return
                try:
                    data = (TEMPLATES / "show.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>投屏模板缺失。</p>")
                    return
                self._page(data)
                return
            if path == "/nav.js":
                try:
                    data = (TEMPLATES / "nav.js").read_bytes()
                except OSError:
                    self._json(404, {"ok": False, "error": "导航脚本缺失。"})
                    return
                self._send(200, data, "application/javascript; charset=utf-8")
                return
            if path == "/live.js":
                try:
                    data = (TEMPLATES / "live.js").read_bytes()
                except OSError:
                    self._json(404, {"ok": False, "error": "实时稿箱脚本缺失。"})
                    return
                self._send(200, data, "application/javascript; charset=utf-8")
                return
            # v2.4 · 航海档案室：公开只读的多期连载时间线、跨期角色名册与往期样刊回看。
            if path in ("/archive", "/archive/"):
                try:
                    data = (TEMPLATES / "archive.template.html").read_bytes()
                except OSError:
                    self._html(503, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>航海档案室模板缺失。</p>")
                    return
                self._page(data)
                return
            if path == "/api/archive":
                try:
                    obj = json.loads((Path(self.server.archive_dir) / "manifest.json").read_text(encoding="utf-8-sig"))
                    if not isinstance(obj, dict) or not isinstance(obj.get("issues"), list):
                        raise ValueError("bad manifest")
                except Exception:
                    self._json(404, {"ok": False, "error": "航海档案室尚未整理好，请稍后再来。"})
                    return
                self._json(200, obj)
                return
            archived = re.fullmatch(r"/archive/(issue-\d{2})\.html", path)
            if archived:
                try:
                    archived_file = Path(self.server.archive_dir) / archived.group(1) / "index.html"
                    if not archived_file.is_file():
                        raise FileNotFoundError(str(archived_file))
                    self._page(archived_file.read_bytes())
                except OSError:
                    self._html(404, "<!doctype html><meta charset='utf-8'><p style='padding:32px'>这一期原件不在架上。</p>")
                return
            if path == "/api/health":
                self._json(200, {"ok": True, "service": "logbook-desk", "version": VERSION})
                return
            if path == "/api/state":
                snap = self.server.store.public_state()
                snap.update(self.server.net_info)
                snap["edition"] = self._read_edition()
                self._json(200, snap)
                return
            if path == "/api/desk":
                if self._forbid_remote():
                    return
                snap = self.server.store.desk_snapshot()
                snap.update(self.server.net_info)
                snap["edition"] = self._read_edition()
                self._json(200, snap)
                return
            if path == "/api/qr.png":
                if self._forbid_remote():
                    return
                if segno is None:
                    self._json(503, {"ok": False, "error": "二维码组件缺失（vendor/segno）。"})
                    return
                texts = query.get("text") or []
                text = str(texts[0]).strip() if texts else ""
                if not text or len(text) > 1024:
                    self._json(400, {"ok": False, "error": "二维码内容需为 1–1024 个字符。"})
                    return
                try:
                    scale = max(4, min(16, int((query.get("scale") or ["8"])[0])))
                except ValueError:
                    scale = 8
                try:
                    qr = segno.make(text, error="m", micro=False)
                    buf = io.BytesIO()
                    qr.save(buf, kind="png", scale=scale, border=2, dark="#0b2231", light="#fffaf0")
                    extra = {}
                    if query.get("download"):
                        extra["Content-Disposition"] = 'attachment; filename="logbook-qr.png"'
                    self._send(200, buf.getvalue(), "image/png", extra)
                except Exception:
                    traceback.print_exc()
                    self._json(500, {"ok": False, "error": "生成二维码失败。"})
                return
            if path == "/api/export":
                if self._forbid_remote():
                    return
                payload = self.server.store.export_payload()
                body = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                extra = {}
                if query.get("download"):
                    filename = f"submissions-{self.server.day}.json"
                    extra["Content-Disposition"] = f'attachment; filename="{filename}"'
                self._send(200, body, "application/json; charset=utf-8", extra)
                return
            if path == "/favicon.ico":
                self._send(204, b"", "image/x-icon")
                return
            self._json(404, {"ok": False, "error": "没有这个页面或接口。"})
        except Exception:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": "收稿台内部错误，请查看终端日志。"})

    def do_POST(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            lengths = self.headers.get("Content-Length")
            try:
                length = int(lengths or "0")
            except ValueError:
                self._json(400, {"ok": False, "error": "请求长度不合法。"})
                return
            if length < 0 or length > MAX_BODY:
                self._json(413, {"ok": False, "error": "投稿内容过长（上限 64KB）。"})
                return
            raw_body = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._json(400, {"ok": False, "error": "请求不是合法的 UTF-8 JSON。"})
                return
            if path == "/api/submit":
                result = self.server.store.add_submission(payload)
                self._json(201, {"ok": True, **result})
                return
            if path == "/api/admin/login":
                supplied = payload.get("password") if isinstance(payload, dict) else ""
                expected = getattr(self.server, "admin_password", None)
                if not expected or not isinstance(supplied, str) or not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
                    time.sleep(0.35)
                    self._json(401, {"ok": False, "error": "管理员口令不正确。"})
                    return
                token = secrets.token_urlsafe(32)
                now = time.time()
                with self.server.sessions_lock:
                    for old in [k for k, exp in self.server.sessions.items() if exp <= now]:
                        self.server.sessions.pop(old, None)
                    self.server.sessions[token] = now + ADMIN_TTL
                self._json(200, {"ok": True, "admin": True, "expires_in": ADMIN_TTL}, {"Set-Cookie": self._session_cookie(token, ADMIN_TTL)})
                return
            if path == "/api/admin/logout":
                token = self._session_token()
                with self.server.sessions_lock:
                    self.server.sessions.pop(token, None)
                self._json(200, {"ok": True, "admin": False}, {"Set-Cookie": self._session_cookie("", 0)})
                return
            if path == "/api/editor/quick-induct":
                if self._require_admin_api():
                    return
                result = self._quick_induct_publish(payload)
                self._json(200, result)
                return
            if path == "/api/cheer":
                result = self.server.store.add_cheer(payload)
                self._json(201, {"ok": True, **result})
                return
            if path == "/api/teams":
                if self._forbid_remote():
                    return
                team, created = self.server.store.register_team(payload)
                self._json(201 if created else 200, {"ok": True, "team": team, "created": created})
                return
            self._json(404, {"ok": False, "error": "没有这个接口。"})
        except DeskError as exc:
            self._json(400, {"ok": False, "field": exc.field, "error": exc.message})
        except QuickEditorError as exc:
            self._json(400, {"ok": False, "error": str(exc)})
        except Exception:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": "收稿台内部错误，请查看终端日志。"})

    def do_DELETE(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path
            if not path.startswith("/api/submissions/"):
                self._json(404, {"ok": False, "error": "没有这个接口。"})
                return
            if self._forbid_remote():
                return
            sid = unquote(path[len("/api/submissions/"):]).strip()
            if not re.match(r"^[A-Za-z0-9_-]{1,32}$", sid):
                self._json(400, {"ok": False, "error": "稿号格式不对。"})
                return
            try:
                result = self.server.store.delete_submission(sid)
            except KeyError:
                self._json(404, {"ok": False, "error": f"没有找到稿件 {sid}，可能已经被撤回了。"})
                return
            self._json(200, {"ok": True, **result})
        except Exception:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": "收稿台内部错误，请查看终端日志。"})


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description="航海日志 · 收稿台（手机投稿 + 本机值班台）")
    parser.add_argument("--data-dir", type=Path, default=Path("work") / "desk", help="收稿数据目录（默认 ./work/desk）")
    parser.add_argument("--day", default="01", help="稿件日编号，如 01；数据存为 day-01.json")
    parser.add_argument("--event", default="航海日志 · 现场活动", help="活动名，写进导出文件的 event.name")
    parser.add_argument("--date", default=datetime.now().astimezone().strftime("%Y-%m-%d"), help="活动当日 YYYY-MM-DD")
    parser.add_argument("--day-label", default=None, help="如 DAY 01 · OPEN；省略则用 DAY <day>")
    parser.add_argument("--site", type=Path, default=Path("work") / "site" / "index.html", help="已构建的样刊 H5 路径")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址；要让同一 WiFi 的手机投稿用 0.0.0.0")
    parser.add_argument("--port", type=int, default=8787, help="端口，默认 8787")
    parser.add_argument("--public-url", default=None, help="v2.0 云端模式：公网基址，如 https://logbook.example.com（启用管理员登录，二维码使用此地址）")
    parser.add_argument("--admin-password", default=None, help="云端管理员口令；也可用环境变量 LOGBOOK_ADMIN_PASSWORD，避免出现在命令历史中")
    parser.add_argument("--source-archive", type=Path, default=None, help="v2.2 快速入册：当前已发布样刊的 archive JSON；默认取 --site 同目录的 archive-current.json")
    parser.add_argument("--archive-dir", type=Path, default=None, help="v2.4 航海档案室：归档目录（manifest.json 与 issue-NN/index.html）；默认取 --site 所在站点目录的上一级目录下的 archive")
    args = parser.parse_args()

    if not DAY_RE.match(args.day):
        print("[参数错误] --day 只能由 1–16 位字母、数字、下划线或连字符组成。")
        return 2
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        print("[参数错误] --date 应为 YYYY-MM-DD。")
        return 2
    day_label = args.day_label or ("DAY " + args.day)
    public_url = str(args.public_url or "").strip().rstrip("/")
    if public_url and not re.match(r"^https?://[A-Za-z0-9._:-]+(?::[0-9]+)?$", public_url):
        print("[参数错误] --public-url 应为 http(s)://域名或IP[:端口]，不要带路径。")
        return 2
    admin_password = None
    if public_url:
        admin_password = str(args.admin_password or os.environ.get("LOGBOOK_ADMIN_PASSWORD") or "").strip()
        if not admin_password:
            admin_password = secrets.token_urlsafe(12)
            print("[提示] 未设置管理员口令，已生成随机口令（仅本次启动有效；正式部署请设置 LOGBOOK_ADMIN_PASSWORD）。")
        elif len(admin_password) < 10:
            print("[参数错误] 云端管理员口令至少 10 个字符，建议 16 位以上随机口令。")
            return 2
    data_file = args.data_dir / f"day-{args.day}.json"
    try:
        store = DeskStore(data_file, args.event, args.date, day_label)
    except RuntimeError as exc:
        print(f"[无法启动] {exc}")
        return 2

    lan_enabled = args.host not in ("127.0.0.1", "localhost", "::1")
    lan_ip = get_lan_ip()
    share_host = lan_ip if (lan_enabled and lan_ip) else "127.0.0.1"
    net_info = {
        "lan_enabled": lan_enabled,
        "lan_url": f"http://{share_host}:{args.port}" if lan_enabled and lan_ip else None,
        "share_url": f"http://{share_host}:{args.port}/submit",
        "desk_url": f"http://127.0.0.1:{args.port}/desk",
    }

    try:
        httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    except OSError as exc:
        print(f"[无法启动] 端口 {args.host}:{args.port} 不可用：{exc}")
        return 2
    httpd.daemon_threads = True
    httpd.store = store
    httpd.site_path = args.site.resolve()
    httpd.edition_path = httpd.site_path.with_name("edition.json")
    httpd.source_archive_path = args.source_archive.resolve() if args.source_archive else httpd.site_path.with_name("archive-current.json")
    httpd.editor_lock = threading.Lock()
    httpd.archive_dir = args.archive_dir.resolve() if args.archive_dir else (httpd.site_path.parent.parent / "archive")
    httpd.day = args.day
    httpd.net_info = net_info
    actual_port = httpd.server_address[1]
    net_info["port"] = actual_port
    net_info["desk_url"] = f"http://127.0.0.1:{actual_port}/desk"
    net_info["hub_url"] = f"http://127.0.0.1:{actual_port}/hub"
    if net_info.get("lan_url"):
        net_info["lan_url"] = f"http://{lan_ip}:{actual_port}"
        net_info["share_url"] = f"http://{lan_ip}:{actual_port}/submit"
    net_info["share_url"] = net_info["share_url"].replace(f":{args.port}", f":{actual_port}")
    if public_url:
        net_info.update({
            "lan_enabled": True,
            "lan_url": public_url,
            "share_url": public_url + "/submit",
            "desk_url": public_url + "/desk",
            "hub_url": public_url + "/hub",
            "public_mode": True,
        })
    httpd.public_url = public_url or None
    httpd.admin_password = admin_password
    httpd.sessions = {}
    httpd.sessions_lock = threading.Lock()
    event = store.data["event"]
    print("=" * 62)
    print("航海日志 · 收稿台已启动")
    if public_url:
        print(f"  运行模式：云端 v{VERSION}（管理页需要登录，公开页：样刊/投稿/应援）")
        print(f"  公网总入口：{public_url}/hub")
        print(f"  手机投稿：{public_url}/submit　手机应援：{public_url}/cheer")
        if not args.admin_password and not os.environ.get("LOGBOOK_ADMIN_PASSWORD"):
            print(f"  本次管理员口令：{admin_password}　（请立即妥善保存）")
        else:
            print("  管理员口令：已配置（不在此回显）")
    else:
        print(f"  总目录（仅本机，建议先开这个）：http://127.0.0.1:{actual_port}/hub")
    print(f"  场次：{event.get('name')}｜{event.get('day_label')}｜{event.get('date')}")
    print(f"  数据：{data_file.resolve()}")
    print(f"  样刊：{'http://127.0.0.1:' + str(actual_port) + '/' if args.site else '未指定'}（当前文件{'已就绪' if args.site.is_file() else '尚未构建'}）")
    print(f"  本机投稿页：http://127.0.0.1:{actual_port}/submit")
    if lan_enabled and lan_ip:
        print(f"  手机投稿（同一 WiFi）：http://{lan_ip}:{actual_port}/submit")
        print(f"  导出给 Agent：http://127.0.0.1:{actual_port}/api/export")
    elif not public_url:
        print("  ⚠ 当前只监听本机：手机无法直接投稿。要现场收稿请加 --host 0.0.0.0")
    print(f"  值班台（仅本机）：http://127.0.0.1:{actual_port}/desk")
    print("  按 Ctrl+C 停止")
    print("=" * 62, flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n收稿台已停止。", flush=True)
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
