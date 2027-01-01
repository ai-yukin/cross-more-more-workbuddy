


import argparse
import difflib
import fnmatch
import glob
import json
import os
import re
import sqlite3
import sys
from collections import deque
from datetime import datetime


HOME = os.path.expanduser("~")
CN_HOME = os.path.join(HOME, ".workbuddy")
AI_HOME = os.path.join(HOME, ".workbuddy-ai")
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EDITION_CN = "国内版"
EDITION_AI = "国际版"

WB_HINT = CN_HOME


def _mk_root(home, edition=None):
    home = os.path.abspath(os.path.expanduser(home))
    if edition is None:
        base = os.path.basename(home).lower()
        if base == ".workbuddy-ai":
            edition = EDITION_AI
        elif base == ".workbuddy":
            edition = EDITION_CN
        else:
            edition = "自定义"
    return {
        "home": home,
        "db": os.path.join(home, "workbuddy.db"),
        "projects": os.path.join(home, "projects"),
        "edition": edition,
    }


def discover_roots():
    env = (os.environ.get("CMM_WORKBUDDY_HOME") or "").strip()
    if env:
        parts = [p.strip() for p in env.split(",") if p.strip()]
        return [_mk_root(p) for p in parts]
    out = []
    for p in (CN_HOME, AI_HOME):
        if os.path.isdir(p):
            out.append(_mk_root(p))
    if not out:
        out.append(_mk_root(CN_HOME))
    return out


def _default_cmm_home():
    if os.path.isdir(CN_HOME):
        return os.path.join(CN_HOME, "cross-more-more")
    if os.path.isdir(AI_HOME):
        return os.path.join(AI_HOME, "cross-more-more")
    return os.path.join(CN_HOME, "cross-more-more")


ROOTS = discover_roots()
CMM_HOME = os.path.expanduser(os.environ.get("CMM_HOME") or _default_cmm_home())
ALIAS_FILE = os.path.join(CMM_HOME, "accounts.json")

EXIT_OK = 0
EXIT_ARG = 2
EXIT_NOTFOUND = 3
EXIT_DATA = 4
EXIT_DENY = 5
EXIT_WRITE = 6

LEDGER_DIR = os.path.join(CMM_HOME, "state", "projects")
HANDOFF_DIR = os.path.join(CMM_HOME, "handoff")

DEFAULT_LAST = 6
DEFAULT_MAX_CHARS = 20000
DEFAULT_LIMIT = 20

UNKNOWN_ALIAS = "[归属未知]"


DENY_NAME_PATTERNS = [
    "login data", "cookies", "webstorage", "web data",
    "*.key", "*.pem", "*credential*", "*token*", "*.info",
]


def guard_read(path):
    ap = os.path.abspath(path)
    low = ap.lower()
    ok = low == os.path.abspath(ALIAS_FILE).lower()
    for root in ROOTS:
        if low == root["db"].lower():
            ok = True
            break
        if low.startswith(root["projects"].lower() + os.sep):
            ok = True
            break
    if not ok:
        die(EXIT_ARG, "拒绝：凭据路径（不在只读白名单内） -> %s" % ap)
    name = os.path.basename(ap).lower()
    for pat in DENY_NAME_PATTERNS:
        if fnmatch.fnmatch(name, pat):
            die(EXIT_ARG, "拒绝：凭据路径（命中禁读文件名规则 %s） -> %s" % (pat, ap))
    return ap


def guard_db(path=None):
    if path is None:
        for root in ROOTS:
            if os.path.isfile(root["db"]):
                path = root["db"]
                break
        else:
            path = ROOTS[0]["db"]
    return guard_read(path)


REDACT_PATTERNS = [
    re.compile(r"eyJ[A-Za-z0-9_\-]{20,}"),
    re.compile(r"sk\-[A-Za-z0-9]{16,}"),
    re.compile(r"skh_[A-Za-z0-9]{16,}"),
    re.compile(r"Bearer\s+\S+"),
]


def redact(text):
    if text is None:
        return None
    out = text
    for pat in REDACT_PATTERNS:
        out = pat.sub("[REDACTED]", out)
    return out


def emit(text):
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")


def die(code, msg):
    sys.stderr.write("错误：%s\n" % msg)
    sys.exit(code)


def fmt_size(n):
    if n is None:
        return "-"
    if n < 1024:
        return "%d B" % n
    v = float(n)
    for unit in ("KB", "MB", "GB"):
        v /= 1024.0
        if v < 1024.0 or unit == "GB":
            return "%.1f %s" % (v, unit)
    return "%.1f GB" % v


def fmt_ts(ms):
    if not ms:
        return "-"
    try:
        return datetime.fromtimestamp(ms / 1000.0).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "-"


def fmt_ts_sec(ms):
    if not ms:
        return "-"
    try:
        return datetime.fromtimestamp(ms / 1000.0).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return "-"


def fmt_date(ms):
    if not ms:
        return "-"
    try:
        return datetime.fromtimestamp(ms / 1000.0).strftime("%Y-%m-%d")
    except Exception:
        return "-"


def load_aliases():
    if not os.path.exists(ALIAS_FILE):
        return {}
    try:
        with open(guard_read(ALIAS_FILE), encoding="utf-8") as f:
            data = json.load(f)
    except SystemExit:
        raise
    except Exception:
        return {}
    if isinstance(data, dict) and isinstance(data.get("accounts"), dict):
        data = data["accounts"]
    if not isinstance(data, dict):
        return {}
    return {str(k).strip(): str(v).strip() for k, v in data.items()
            if isinstance(v, str) and re.match(r"^[0-9a-fA-F-]{8,}$", str(v))}


def alias_for(uid):
    if not uid:
        return None
    for alias, u in load_aliases().items():
        if u.lower() == str(uid).lower():
            return alias
    return None


def tail_of(alias):
    m = re.search(r"(\d{3,})$", alias or "")
    return m.group(1) if m else None


def resolve_account(tok):
    table = load_aliases()
    if not table:
        die(EXIT_ARG, "别名表不可用：%s" % ALIAS_FILE)
    tok = (tok or "").strip()
    if not tok:
        die(EXIT_ARG, "账号参数为空")
    low = tok.lower()

    for alias, u in table.items():
        if alias.lower() == low:
            return u, alias

    for alias, u in table.items():
        if u.lower() == low:
            return u, alias

    if re.match(r"^[0-9a-fA-F]{4,}$", tok):
        hits = [(alias, u) for alias, u in table.items() if u.lower().startswith(low)]
        if len(hits) == 1:
            return hits[0][1], hits[0][0]
        if len(hits) > 1:
            die(EXIT_ARG, "账号前缀 %s 命中多个账号：%s" %
                (tok, "、".join(a for a, _ in hits)))

    if re.match(r"^\d{3,}$", tok):
        hits = [(alias, u) for alias, u in table.items() if tail_of(alias) == tok]
        if len(hits) == 1:
            return hits[0][1], hits[0][0]
        if len(hits) > 1:
            die(EXIT_ARG, "尾号 %s 命中多个账号：%s" %
                (tok, "、".join(a for a, _ in hits)))

    die(EXIT_ARG, "无法识别账号 %s。已登记别名：%s" %
        (tok, "、".join(sorted(table.keys()))))


def connect_ro(db_path=None):
    path = guard_db(db_path)
    con = sqlite3.connect("file:" + path.replace(os.sep, "/") + "?mode=ro", uri=True)
    con.execute("PRAGMA query_only=ON")
    return con


def sessions_index(con):
    cols = ["id", "user_id", "title", "custom_title", "cwd", "created_at",
            "last_activity_at", "updated_at", "deleted_at", "status"]
    out = {}
    try:
        cur = con.execute(
            "SELECT %s FROM sessions" % ",".join(cols))
    except sqlite3.Error as e:
        die(EXIT_ARG, "读取会话表失败：%s" % e)
    for row in cur:
        d = dict(zip(cols, row))
        out[d["id"]] = d
    return out


def load_index():
    idx = {}
    found = 0
    for root in ROOTS:
        if not os.path.isfile(root["db"]):
            continue
        con = connect_ro(root["db"])
        try:
            rows = sessions_index(con)
        finally:
            con.close()
        found += 1
        for sid, row in rows.items():
            old = idx.get(sid)
            if old is not None and (row.get("last_activity_at") or 0) <= (old.get("last_activity_at") or 0):
                continue
            row["_root"] = root["home"]
            row["_edition"] = root["edition"]
            idx[sid] = row
    if not found:
        die(EXIT_DATA, "未找到会话数据库。已查找：%s" %
            "、".join(r["db"] for r in ROOTS))
    return idx


def jsonl_path(session_id, root_home=None):
    ordered = ROOTS
    if root_home:
        target = os.path.abspath(root_home)
        ordered = ([r for r in ROOTS if os.path.abspath(r["home"]) == target] +
                   [r for r in ROOTS if os.path.abspath(r["home"]) != target])
    for root in ordered:
        hits = glob.glob(os.path.join(root["projects"], "*", session_id + ".jsonl"))
        if hits:
            return hits[0]
    return None


def all_jsonl_paths():
    out = []
    for root in ROOTS:
        out.extend(glob.glob(os.path.join(root["projects"], "*", "*.jsonl")))
    return out


REMIND = re.compile(r"<system-reminder.*?</system-reminder>", re.S)
SUMMARY = re.compile(r"<cb_summary>(.*?)</cb_summary>", re.S)
QUERY = re.compile(r"<user_query>(.*?)</user_query>", re.S)


def text_of(ev):
    c = ev.get("content")
    if isinstance(c, str):
        return c
    if not isinstance(c, list):
        return ""
    return "\n".join(
        p.get("text", "") for p in c
        if isinstance(p, dict) and p.get("type") in ("input_text", "output_text", "text")
    )


def events(path):
    with open(guard_read(path), encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def parse_turns(path, with_tools=False, with_summary=False, with_tool_output=False):
    turns = []
    ai_title = None
    saw_query = False
    for ev in events(path):
        etype = ev.get("type")
        if etype == "ai-title":
            if ai_title is None:
                ai_title = ev.get("aiTitle")
            continue
        if etype == "function_call":
            if with_tools and turns:
                name = ev.get("name")
                if name:
                    turns[-1].setdefault("tools", []).append(name)
            continue
        if etype == "function_call_result":
            if with_tool_output and turns:
                name = ev.get("name") or "工具"
                out = ev.get("output")
                txt = ""
                if isinstance(out, dict):
                    txt = out.get("text") or ""
                    if not txt:
                        txt = json.dumps(out, ensure_ascii=False)
                elif isinstance(out, str):
                    txt = out
                if txt:
                    turns[-1].setdefault("tool_outputs", []).append(
                        {"name": name, "text": txt})
            continue
        if etype != "message":
            continue
        role = ev.get("role")
        txt = text_of(ev)
        if role == "user":
            cleaned = REMIND.sub("", txt)
            summaries = [m.group(1) for m in SUMMARY.finditer(cleaned)]
            cleaned = SUMMARY.sub("", cleaned)
            qs = [m.group(1).strip() for m in QUERY.finditer(cleaned)]
            if qs:
                saw_query = True
                turns.append({
                    "no": len(turns) + 1,
                    "ts": ev.get("timestamp"),
                    "user": "\n".join(qs),
                    "summary": "\n".join(s.strip() for s in summaries if s.strip()),
                    "assistant": [],
                    "tools": [],
                })
            elif not saw_query:

                fallback = cleaned.strip()
                if fallback:
                    turns.append({
                        "no": len(turns) + 1,
                        "ts": ev.get("timestamp"),
                        "user": fallback,
                        "summary": "",
                        "assistant": [],
                        "tools": [],
                    })
        elif role == "assistant" and txt.strip() and turns:
            turns[-1]["assistant"].append(txt.strip())
    return turns, ai_title


def session_title(row, ai_title=None):
    for key in ("custom_title", "title"):
        v = (row.get(key) or "").strip() if row else ""
        if v:
            return v
    if ai_title and str(ai_title).strip():
        return str(ai_title).strip()
    return "(无标题)"


def detect_self(idx):
    latest = None
    for p in all_jsonl_paths():
        try:
            mt = os.path.getmtime(p)
        except OSError:
            continue
        if latest is None or mt > latest[0]:
            latest = (mt, p)
    if latest:
        sid = os.path.splitext(os.path.basename(latest[1]))[0]
        row = idx.get(sid)
        if row and row.get("user_id"):
            ed = row.get("_edition")
            return row["user_id"], "最近写入的会话正文（%s%s）" % (
                os.path.basename(latest[1]), ("｜" + ed) if ed else "")

    cwd = os.path.abspath(os.getcwd()).lower().replace("\\", "/").rstrip("/")
    best = None
    for row in idx.values():
        rc = (row.get("cwd") or "").lower().replace("\\", "/").rstrip("/")
        if rc and rc == cwd:
            la = row.get("last_activity_at") or 0
            if best is None or la > (best.get("last_activity_at") or 0):
                best = row
    if best and best.get("user_id"):
        return best["user_id"], "当前工作目录下的最新会话"
    return None, None


def _auto_alias(uid, taken):
    digits = int(re.sub(r"[^0-9a-fA-F]", "", uid)[:8] or "0", 16) % 9000 + 1000
    for _ in range(9000):
        alias = "WorkBuddy%d" % digits
        if alias not in taken:
            return alias
        digits = 1000 + (digits - 1000 + 1) % 9000
    return "WorkBuddy" + re.sub(r"[^0-9a-fA-F]", "", uid)[:8]


def cmd_init(args):
    idx = load_index()

    table = load_aliases()
    taken = set(table.keys())
    known = {v.lower() for v in table.values()}
    added = []
    rows = sorted(idx.values(), key=lambda x: -(x.get("last_activity_at") or 0))
    for r in rows:
        uid = (r.get("user_id") or "").strip()
        if not uid or not re.match(r"^[0-9a-fA-F-]{8,}$", uid):
            continue
        if uid.lower() in known:
            continue
        alias = _auto_alias(uid, taken)
        table[alias] = uid
        taken.add(alias)
        known.add(uid.lower())
        added.append({"alias": alias, "uuid": uid})

    os.makedirs(CMM_HOME, exist_ok=True)
    data = {
        "version": 1,
        "platform": "workbuddy",
        "note": "本文件由 init 生成在本机，仅用于把账号 UUID 映射为可读别名；不会上传。",
        "accounts": table,
    }
    try:
        with open(ALIAS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        die(EXIT_WRITE, "写入别名表失败：%s" % e)

    if args.json:
        emit(json.dumps({"ok": True, "command": "init", "alias_file": ALIAS_FILE,
                         "added": added, "total": len(table)}, ensure_ascii=False))
        return EXIT_OK
    emit("数据目录：%s" % CMM_HOME)
    emit("已发现数据根：%s" % "、".join(
        "%s（%s）" % (r["home"], r["edition"]) for r in ROOTS))
    emit("账号别名表：%s" % ALIAS_FILE)
    if added:
        emit("新登记 %d 个账号：%s" % (len(added), "、".join(a["alias"] for a in added)))
    else:
        emit("账号表已是最新，共 %d 个：%s" % (len(table), "、".join(sorted(table.keys()))))
    return EXIT_OK


def cmd_whoami(args):
    idx = load_index()

    if args.self:
        uid, alias = resolve_account(args.self)
        source = "命令行指定 --self %s" % args.self
        identified = True
    else:
        uid, source = detect_self(idx)
        if not uid:
            emit("未识别当前账号。请显式指定：\n"
                 "  wbctx.py whoami --self <别名|uuid>\n"
                 "已登记别名：%s" % "、".join(sorted(load_aliases().keys())))
            return EXIT_ARG
        alias = alias_for(uid)
        identified = True

    alias = alias or UNKNOWN_ALIAS
    own = [r for r in idx.values() if r.get("user_id") == uid and not r.get("deleted_at")]
    last = max([r.get("last_activity_at") or 0 for r in own] or [0])
    editions = sorted({r.get("_edition") for r in own if r.get("_edition")})

    if args.json:
        emit(json.dumps({
            "account": {"alias": alias, "user_id": uid},
            "editions": editions,
            "source": source,
            "identified": identified,
            "sessions": len(own),
            "last_activity_at": last,
            "note": "识别结果仅供标注，不用于权限判断",
        }, ensure_ascii=False, indent=2))
        return EXIT_OK

    emit("当前账号：%s (%s)" % (alias, uid))
    emit("数据版本：%s" % ("、".join(editions) if editions else "未知"))
    emit("识别方式：%s" % source)
    emit("本机可见：%d 条活跃会话 ｜ 最近活跃 %s" % (len(own), fmt_ts(last)))
    emit("提示：识别结果仅供标注，不用于权限判断。")
    return EXIT_OK


def cmd_accounts(args):
    idx = load_index()

    groups = {}
    for row in idx.values():
        if row.get("deleted_at"):
            continue
        uid = row.get("user_id") or ""
        groups.setdefault(uid, []).append(row)

    result = []
    for uid, rows in groups.items():
        alias = alias_for(uid)
        label = alias if alias else UNKNOWN_ALIAS
        total_bytes = 0
        has_body = 0
        for r in rows:
            p = jsonl_path(r["id"])
            if p:
                try:
                    total_bytes += os.path.getsize(p)
                    has_body += 1
                except OSError:
                    pass
        la = max([r.get("last_activity_at") or 0 for r in rows] or [0])
        ca = min([r.get("created_at") or 0 for r in rows] or [0])
        editions = sorted({r.get("_edition") for r in rows if r.get("_edition")})
        result.append({
            "alias": label,
            "user_id": uid,
            "editions": editions,
            "registered": bool(alias),
            "sessions": len(rows),
            "with_body": has_body,
            "bytes": total_bytes,
            "size": fmt_size(total_bytes),
            "first_activity_at": ca,
            "last_activity_at": la,
            "time_range": "%s ~ %s" % (fmt_ts(ca), fmt_ts(la)),
        })
    result.sort(key=lambda x: -(x["last_activity_at"] or 0))

    if args.json:
        emit(json.dumps({"accounts": result}, ensure_ascii=False, indent=2))
        return EXIT_OK

    emit("本机可见账号（只读统计，不含任何凭据）")
    emit("")
    for a in result:
        ed = ("（%s）" % "、".join(a["editions"])) if a.get("editions") else ""
        emit("%s%s  (%s)" % (a["alias"], ed, a["user_id"]))
        emit("  会话数 %d（其中有正文 %d） ｜ 正文总量 %s"
             % (a["sessions"], a["with_body"], a["size"]))
        emit("  时间范围 %s ｜ 最近活跃 %s"
             % (a["time_range"], fmt_ts(a["last_activity_at"])))
    emit("")
    emit("禁读清单（脚本级硬拒，本次未打开、未回显）：")
    emit("  · 只读白名单外的一切路径（仅允许 workbuddy.db 与 projects\\*\\*.jsonl）")
    emit("  · 文件名命中：Login Data / Cookies / WebStorage / Web Data / *.key / *.pem /"
         " *credential* / *token* / *.info")
    emit("  · 本机具体凭据位置清单见 references/privacy.md「不读什么」一节")
    emit("")
    emit("提示：识别结果仅供标注，不用于权限判断。")
    return EXIT_OK


def cmd_ledger(args):
    idx = load_index()

    rows = []
    for row in idx.values():
        if row.get("deleted_at") and not args.include_deleted:
            continue
        rows.append(row)

    if args.account:
        uid, alias = resolve_account(args.account)
        rows = [r for r in rows if (r.get("user_id") or "") == uid]
    else:
        alias = None
        uid = None

    if args.since:
        lo = _day_start(args.since)
        rows = [r for r in rows if (r.get("last_activity_at") or 0) >= lo]
    if args.until:
        hi = _day_end(args.until)
        rows = [r for r in rows if (r.get("last_activity_at") or 0) <= hi]

    items = []
    for r in rows:
        path = jsonl_path(r["id"])
        size = 0
        if path:
            try:
                size = os.path.getsize(path)
            except OSError:
                size = 0
        title = session_title(r)
        turns = None
        first_query = ""
        if not args.fast and path:
            try:
                tlist, ai_title = parse_turns(path)
                turns = len(tlist)
                if not (r.get("custom_title") or "").strip() and not (r.get("title") or "").strip():
                    title = session_title(r, ai_title)
                if tlist:
                    first_query = tlist[0]["user"]
            except OSError:
                pass
        items.append({
            "id": r["id"],
            "account": {"alias": alias_for(r.get("user_id")) or UNKNOWN_ALIAS,
                        "user_id": r.get("user_id") or ""},
            "title": title,
            "rounds": turns,
            "bytes": size,
            "size": fmt_size(size),
            "path": path or "",
            "has_body": bool(path),
            "created_at": r.get("created_at"),
            "last_activity_at": r.get("last_activity_at"),
            "deleted": bool(r.get("deleted_at")),
            "first_query": first_query,
        })

    if args.grep:
        needle = args.grep.lower()
        items = [it for it in items
                 if needle in (it["title"] or "").lower()
                 or needle in (it["first_query"] or "").lower()]

    items.sort(key=lambda x: -(x["last_activity_at"] or 0))
    total = len(items)
    shown = items[: args.limit] if args.limit and args.limit > 0 else items
    truncated = len(shown) < total

    if args.json:
        emit(json.dumps({
            "account": ({"alias": alias, "user_id": uid} if alias else None),
            "sessions": shown,
            "matched": total,
            "returned": len(shown),
            "truncated": truncated,
        }, ensure_ascii=False, indent=2))
        return EXIT_OK

    if alias:
        own = [it for it in shown]
        body = sum(it["bytes"] for it in own)
        emit("账号 %s (%s) ｜ %d 条 ｜ %s" %
             (alias, uid, total, fmt_size(body)))
    else:
        emit("全部账号 ｜ 命中 %d 条会话" % total)
    emit("#  时间              轮数   大小     会话ID     账号              标题")
    for i, it in enumerate(shown, 1):
        rounds = "-" if it["rounds"] is None else str(it["rounds"])
        title = it["title"]
        if not it["has_body"]:
            title += "  [无正文]"
        if it["deleted"]:
            title += "  [已删除]"
        emit("%d  %s   %4s  %8s  %-9s %-18s %s" % (
            i, fmt_ts(it["last_activity_at"]), rounds, it["size"],
            it["id"][:8], it["account"]["alias"], title))
    if truncated:
        emit("[已截断：命中 %d 条，仅显示前 %d 条]" % (total, len(shown)))
    return EXIT_OK


def _day_start(s):
    try:
        return int(datetime.strptime(s, "%Y-%m-%d").timestamp() * 1000)
    except ValueError:
        die(EXIT_ARG, "日期格式应为 YYYY-MM-DD，收到：%s" % s)


def _day_end(s):
    try:
        return int(datetime.strptime(s, "%Y-%m-%d").timestamp() * 1000) + 86400 * 1000 - 1
    except ValueError:
        die(EXIT_ARG, "日期格式应为 YYYY-MM-DD，收到：%s" % s)


def _find_session(idx, token):
    token = (token or "").strip()
    if not token:
        die(EXIT_ARG, "缺少会话标识")

    by_id = [r for r in idx.values() if r["id"].lower().startswith(token.lower())]
    if re.match(r"^[0-9a-fA-F]{6,}$", token):
        if len(by_id) == 1:
            return by_id[0]
        if len(by_id) > 1:
            die(EXIT_ARG, "会话前缀 %s 命中多条：%s" %
                (token, "、".join(r["id"][:12] for r in by_id)))

    exact = [r for r in idx.values() if (r.get("custom_title") or r.get("title") or "") == token]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        die(EXIT_ARG, "标题重名，命中 %d 条，请改用会话 ID 前缀：%s" %
            (len(exact), "、".join(r["id"][:12] for r in exact)))

    fuzzy = [r for r in idx.values()
             if token.lower() in (r.get("custom_title") or r.get("title") or "").lower()]
    if len(fuzzy) == 1:
        return fuzzy[0]
    if len(fuzzy) > 1:
        fuzzy.sort(key=lambda x: -(x.get("last_activity_at") or 0))
        die(EXIT_ARG, "标题模糊匹配命中 %d 条，请改用会话 ID 前缀：%s" %
            (len(fuzzy), "、".join(r["id"][:12] for r in fuzzy[:5])))

    titles = [(r["id"], r.get("custom_title") or r.get("title") or "(无标题)") for r in idx.values()]
    close = difflib.get_close_matches(token, [t for _, t in titles], n=3, cutoff=0.4)
    cand = [tid[:12] + " " + t for tid, t in titles if t in close]
    die(EXIT_NOTFOUND, "未找到会话 %s。\n最接近的候选：\n%s" %
        (token, "\n".join("  - " + c for c in cand) if cand else "  （无）"))


def cmd_show(args):
    idx = load_index()

    row = _find_session(idx, args.session)
    sid = row["id"]
    uid = row.get("user_id") or ""
    owner_alias = alias_for(uid) or UNKNOWN_ALIAS

    if args.account:
        want_uid, want_alias = resolve_account(args.account)
        if want_uid.lower() != uid.lower():
            die(EXIT_ARG,
                "归属校验失败 —— 该会话属于 %s 号（%s / %s），不是 %s 号（%s）。未输出任何正文。"
                % (tail_of(owner_alias) or owner_alias, owner_alias, uid,
                   tail_of(want_alias) or want_alias, want_alias))

    path = jsonl_path(sid)
    if not path:
        die(EXIT_NOTFOUND, "该会话没有正文文件（[无正文]）：%s" % sid)

    turns, ai_title = parse_turns(path, with_tools=True, with_summary=True,
                                  with_tool_output=getattr(args, "with_tool_output", False))
    if not turns:
        die(EXIT_NOTFOUND, "该会话没有可解析的轮次（无可用正文）：%s" % sid)

    total_rounds = len(turns)


    if args.rounds:
        a, b = _parse_rounds(args.rounds)
        sel = turns[a - 1:b]
    elif args.last is not None:
        sel = turns[-args.last:] if args.last > 0 else []
    else:
        sel = turns[-DEFAULT_LAST:]


    hits = []
    if args.grep:
        needle = args.grep.lower()
        ctx = args.ctx
        for t in sel:
            if args.role in ("user", "both"):
                for ln in t["user"].splitlines():
                    if needle in ln.lower():
                        hits.append((t, "用户", ln, ctx))
            if args.role in ("assistant", "both"):
                for a_txt in t["assistant"]:
                    for ln in a_txt.splitlines():
                        if needle in ln.lower():
                            hits.append((t, "助手", ln, ctx))
        sel = [t for t in sel if any(h[0] is t for h in hits)]

    title = session_title(row, ai_title)
    do_redact = bool(getattr(args, "redact", False)) and not getattr(args, "no_redact", False)

    def clean(s):
        return redact(s) if do_redact else s


    def render_turn(t):
        out = []
        head = "## 第 %d 轮 ｜ 用户 ｜ %s" % (t["no"], fmt_ts_sec(t["ts"]))
        out.append(head)
        if t.get("user"):
            out.append(clean(t["user"]))
        if args.with_summary and t.get("summary"):
            out.append("")
            out.append("### 历史压缩摘要")
            out.append(clean(t["summary"]))
        if args.role in ("assistant", "both") and t.get("assistant"):
            out.append("")
            out.append("### 助手")
            out.append(clean("\n\n".join(t["assistant"])))
        if args.with_tools and t.get("tools"):
            out.append("")
            out.append("### 工具调用")
            out.append("、".join(t["tools"]))
        if args.with_tool_output and t.get("tool_outputs"):
            out.append("")
            out.append("### 工具产出")
            for o in t["tool_outputs"]:
                body = o.get("text") or ""
                if len(body) > 3000:
                    body = body[:3000] + "\n[产出已截断，完整原文在原会话 jsonl 里]"
                out.append("#### %s" % o.get("name"))
                out.append(clean(body))
        return "\n".join(out)

    rendered = [(t, render_turn(t)) for t in sel]
    all_chars = sum(len(r) for _, r in rendered)


    truncated = False
    dropped = 0
    budget = args.max_chars
    while rendered and sum(len(r) for _, r in rendered) > budget:
        if len(rendered) > 1:
            rendered.pop(0)
            dropped += 1
        else:

            t, txt = rendered[0]
            keep = max(0, budget - 80)
            rendered[0] = (t, txt[:keep] + "\n\n[本轮正文已按字符预算截断]")
            truncated = True
            break
    if dropped:
        truncated = True

    kept = [t for t, _ in rendered]
    first_no = kept[0]["no"] if kept else 0
    last_no = kept[-1]["no"] if kept else 0

    if args.json:
        payload = {
            "account": {"alias": owner_alias, "user_id": uid},
            "session": {
                "id": sid,
                "title": clean(title),
                "path": path,
                "rounds": total_rounds,
                "mtime": int(os.path.getmtime(path)) if os.path.exists(path) else None,
            },
            "turns": [{
                "no": t["no"],
                "ts": t["ts"],
                "time": fmt_ts_sec(t["ts"]),
                "user": clean(t["user"]),
                "assistant": [clean(a) for a in t["assistant"]] if args.role in ("assistant", "both") else [],
                "tools": t.get("tools", []) if args.with_tools else [],
                "tool_outputs": ([{"name": o.get("name"), "text": clean((o.get("text") or "")[:4000])}
                                  for o in t.get("tool_outputs", [])]
                                 if args.with_tool_output else []),
                "summary": clean(t.get("summary", "")) if args.with_summary else "",
            } for t in kept],
            "truncated": truncated,
            "redacted": do_redact,
            "window": {"first_round": first_no, "last_round": last_no,
                       "total_rounds": total_rounds, "chars": all_chars},
        }
        if args.grep:
            payload["hits"] = [{
                "round": t["no"], "role": role, "line": clean(line),
                "context": clean(ctx_text)
            } for (t, role, line, _), ctx_text in
                zip(hits, [_ctx_of(t, role, line, args.ctx) for (t, role, line, _) in hits])]
        emit(json.dumps(payload, ensure_ascii=False, indent=2))
        return EXIT_OK


    emit("# 会话片段｜%s" % clean(title))
    emit("- 账号: %s (%s) ｜ 会话: %s ｜ 共 %d 轮 ｜ %s ~ %s"
         % (owner_alias, uid, sid, total_rounds,
            fmt_ts(row.get("created_at")), fmt_ts(row.get("last_activity_at"))))
    emit("- 来源: %s" % path)
    emit("")

    if args.grep:
        for (t, role, line, _), ctx_text in zip(hits, [_ctx_of(t, role, line, args.ctx) for (t, role, line, _) in hits]):
            emit("## 命中 ｜ 第 %d 轮 ｜ %s ｜ %s" % (t["no"], role, fmt_ts_sec(t["ts"])))
            emit(clean(ctx_text))
            emit("")

    for _, txt in rendered:
        emit(txt)
        emit("")

    if truncated:
        emit("[已截断：共 %d 轮 / 全量 %d 字符，本次仅显示第 %d~%d 轮]"
             % (total_rounds, all_chars, first_no, last_no))
    return EXIT_OK


def _ctx_of(turn, role, line, ctx):
    body = turn["user"] if role == "用户" else "\n".join(turn["assistant"])
    low = body.lower()
    pos = low.find(line.lower())
    if pos < 0:
        return line
    start = max(0, pos - ctx)
    end = min(len(body), pos + len(line) + ctx)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(body) else ""
    return prefix + body[start:end] + suffix


def _parse_rounds(spec):
    m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", spec)
    if not m:
        die(EXIT_ARG, "--rounds 格式应为 A-B（1 起），收到：%s" % spec)
    a, b = int(m.group(1)), int(m.group(2))
    if a < 1 or b < a:
        die(EXIT_ARG, "--rounds 区间非法：%s（须 1 起且 A<=B）" % spec)
    return a, b


def _sanitize_project(name):
    raw = (name or "").strip()
    if not raw:
        die(EXIT_ARG, "项目名不能为空")
    if "/" in raw or "\\" in raw or raw in (".", ".."):
        die(EXIT_ARG, "项目名不能含路径分隔符：%s" % raw)
    cleaned = re.sub(r'[<>:"|?*\x00-\x1f]', "", raw).strip(" .")
    if not cleaned:
        die(EXIT_ARG, "项目名净化后为空：%s" % raw)
    return cleaned


def _inside_home(path):
    root = os.path.abspath(CMM_HOME) + os.sep
    ap = os.path.abspath(path)
    if not ap.startswith(root):
        die(EXIT_DENY, "拒绝：路径越出跨多多数据目录 -> %s" % ap)
    return ap


def _ledger_path(project):
    return _inside_home(os.path.join(LEDGER_DIR, _sanitize_project(project) + ".md"))


def _read_ledger(project):
    path = _ledger_path(project)
    if not os.path.exists(path):
        return path, [], ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return path, [], ""
    blocks, cur = [], []
    for ln in text.splitlines():
        if ln.startswith("## "):
            if cur:
                blocks.append(cur)
            cur = [ln]
        elif cur:
            cur.append(ln)
    if cur:
        blocks.append(cur)
    return path, blocks, text


LEDGER_PREFIX = (
    ("- 根会话：", "root"), ("- 会话：", "session"), ("- 断点：", "breakpoint"),
    ("- 结论：", "conclusion"), ("- 待确认：", "pending"), ("- 待决：", "open"),
    ("- 产出物：", "artifact"), ("- 下一步：", "next"),
)
LEDGER_LISTS = ("conclusion", "pending", "open", "artifact", "next")


def _ledger_facts(blocks):
    f = {"root": "", "first_session": "", "session": "", "breakpoint": "",
         "latest_ts": "", "entries": len(blocks or [])}
    for k in LEDGER_LISTS:
        f[k] = []
    seen = {k: set() for k in LEDGER_LISTS}
    for b in blocks or []:
        if not b:
            continue
        m = re.match(r"##\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", b[0])
        if m:
            f["latest_ts"] = m.group(1)
        for ln in b:
            s = ln.strip()
            for pfx, key in LEDGER_PREFIX:
                if not s.startswith(pfx):
                    continue
                v = s[len(pfx):].strip()
                if not v:
                    break
                if key == "root":
                    if not f["root"]:
                        f["root"] = v
                elif key == "session":
                    f["session"] = v
                    if not f["first_session"]:
                        f["first_session"] = v
                elif key == "breakpoint":
                    f["breakpoint"] = v
                else:
                    if v not in seen[key]:
                        seen[key].add(v)
                        f[key].append(v)
                break
    if not f["root"]:
        f["root"] = f["first_session"] or f["session"]
    return f


def _ledger_chain(blocks):
    chain, seen = [], set()
    for b in blocks or []:
        if not b:
            continue
        m = re.match(r"##\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", b[0])
        ts = m.group(1) if m else ""
        sid = ""
        for ln in b:
            s = ln.strip()
            if s.startswith("- 会话："):
                sid = s[len("- 会话："):].strip()
                break
        if sid and sid not in seen:
            seen.add(sid)
            chain.append({"seq": len(chain) + 1, "ts": ts, "session": sid, "account": ""})
    return chain


def _one_line(s, width=None):
    s = re.sub(r"\s+", " ", (s or "").strip())
    if width and len(s) > width:
        s = s[: width - 1] + "…"
    return s


def _safe_name(s, width=16):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f\s]', "", s or "")
    return s[:width] or "未命名"


def detect_current_session(idx):
    latest = None
    for p in all_jsonl_paths():
        try:
            mt = os.path.getmtime(p)
        except OSError:
            continue
        if latest is None or mt > latest[0]:
            latest = (mt, p)
    if latest:
        sid = os.path.splitext(os.path.basename(latest[1]))[0]
        if sid in idx:
            return sid, idx.get(sid)
    return None, None


def _append_text(path, block):
    data = block.encode("utf-8")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            view = memoryview(data)
            while view:
                n = os.write(fd, view)
                if n <= 0:
                    raise OSError("short write")
                view = view[n:]
        finally:
            os.close(fd)
    except OSError as e:
        die(EXIT_WRITE, "账本写入失败（exit 6）：%s -> %s" % (e, path))


def _count_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().count("\n")
    except OSError:
        return 0


def cmd_note(args):
    project = _sanitize_project(args.project)
    path = _ledger_path(project)

    pairs = []
    for key, vals in (("conclusion", args.conclusion), ("pending", args.pending),
                      ("open", args.open), ("artifact", args.artifact),
                      ("next", args.next)):
        for v in (vals or []):
            v2 = _one_line(v)
            if v2:
                pairs.append((key, v2))
    bp = _one_line(args.breakpoint) if args.breakpoint else ""
    if not pairs and not bp:
        die(EXIT_ARG, "至少要给一条内容：--conclusion / --pending / --open / --artifact / --next / --breakpoint")

    idx = load_index()
    if args.session:
        row = _find_session(idx, args.session)
        sid = row["id"]
    else:
        sid, _row = detect_current_session(idx)


    root = ""
    if os.path.exists(path):
        _p, _blocks, _ = _read_ledger(project)
        if _blocks:
            root = _ledger_facts(_blocks)["root"]
    if not root and sid:
        root = sid

    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    label = {"conclusion": "- 结论：", "pending": "- 待确认：", "open": "- 待决：",
             "artifact": "- 产出物：", "next": "- 下一步："}
    lines = ["## %s · 会话接续记录" % ts]
    for key, v in pairs:
        lines.append(label[key] + v)
    if bp:
        lines.append("- 断点：" + bp)
    if root:
        lines.append("- 根会话：%s" % root[:8])
    if sid:
        lines.append("- 会话：%s" % sid[:8])
    block = "\n".join(lines) + "\n"

    before = _count_lines(path)
    _append_text(path, ("\n" if before else "") + block)
    after = _count_lines(path)

    if args.json:
        emit(json.dumps({
            "ok": True,
            "command": "note",
            "project": project,
            "ledger_path": path,
            "appended": True,
            "entry": {"ts": ts, "session": sid[:8] if sid else None,
                      "root_session": root[:8] if root else None,
                      "items": [{"kind": k, "text": v} for k, v in pairs],
                      "breakpoint": bp or None},
            "lines_before": before,
            "lines_after": after,
            "source_account_marked": False,
        }, ensure_ascii=False, indent=2))
        return EXIT_OK

    emit("已追加到项目账本：%s（+%d 行，%d -> %d）" % (project + ".md", after - before, before, after))
    emit("路径：%s" % path)
    for key, v in pairs:
        emit(label[key] + v)
    if bp:
        emit("- 断点：" + bp)
    if root:
        emit("- 根会话：%s" % root[:8])
    if sid:
        emit("- 会话：%s" % sid[:8])
    return EXIT_OK


def _project_summary(path):
    name = os.path.splitext(os.path.basename(path))[0]
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        text = ""
    blocks, cur = [], []
    for ln in text.splitlines():
        if ln.startswith("## "):
            if cur:
                blocks.append(cur)
            cur = [ln]
        elif cur:
            cur.append(ln)
    if cur:
        blocks.append(cur)
    last = blocks[-1] if blocks else []
    ts, bp, opens = "", "", 0
    if last:
        m = re.match(r"##\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", last[0])
        if m:
            ts = m.group(1)
    for ln in last:
        s = ln.strip()
        if s.startswith("- 断点："):
            bp = s[len("- 断点："):]
        elif s.startswith("- 待决："):
            opens += 1
    return {"project": name, "path": path, "updated": ts, "entries": len(blocks),
            "breakpoint": bp, "open_count": opens}


def _list_projects():
    if not os.path.isdir(LEDGER_DIR):
        return []
    out = []
    for fn in os.listdir(LEDGER_DIR):
        if fn.endswith(".md"):
            out.append(_project_summary(os.path.join(LEDGER_DIR, fn)))
    out.sort(key=lambda x: x["updated"], reverse=True)
    return out


def _render_project_list(plist, title="已标记的项目（跨多多项目账本）："):
    emit(title)
    for i, p in enumerate(plist, 1):
        emit("%d. %s ｜ 最后更新 %s ｜ %d 条记录 ｜ 待决 %d 项" % (
            i, p["project"], p["updated"] or "-", p["entries"], p["open_count"]))
        if p["breakpoint"]:
            emit("   断点：%s" % p["breakpoint"])
    emit("")
    emit("接续：resume --project <项目名>")


def cmd_projects(args):
    plist = _list_projects()
    if args.json:
        emit(json.dumps({"ok": True, "command": "projects", "projects": plist,
                         "count": len(plist)}, ensure_ascii=False, indent=2))
        return EXIT_OK
    if not plist:
        emit("还没有已标记的项目。用 note --project <项目名> --conclusion ... 记第一条。")
        return EXIT_OK
    _render_project_list(plist)
    return EXIT_OK


PENDING_HINTS = ("要不要", "是否", "你选", "选哪", "你定", "待确认", "待定", "请确认",
                 "等你", "你确认", "需要我", "可以吗", "或者直接说", "还是说",
                 "想让你", "确认后", "要不要我", "你决定")


def _pending_candidates(turns, max_n=50):
    out = []
    for t in turns:
        if not t.get("assistant"):
            continue
        tail = "\n".join(t["assistant"]).strip()
        if not tail:
            continue
        lines = [ln.strip() for ln in tail.splitlines() if ln.strip()]
        tail_lines = lines[-3:]
        last_line = lines[-1]
        joined = " ".join(tail_lines)
        kind = ""
        if re.search(r"[？?]", last_line):
            kind = "question"
        elif any(h in joined for h in PENDING_HINTS):
            kind = "hint"
        elif any(re.match(r"^(?:[A-D]|选项\s*[A-D])[.、：:)）]", ln) for ln in tail_lines):
            kind = "options"
        if not kind:
            continue
        quote = _one_line(" ".join(tail_lines[-2:]), 160)
        if not quote:
            continue
        out.append({"round": t["no"], "quote": quote, "kind": kind})
        if len(out) >= max_n:
            break
    return out


def cmd_pending(args):
    idx = load_index()
    row = _find_session(idx, args.session)
    sid = row["id"]
    uid = row.get("user_id") or ""
    owner_alias = alias_for(uid) or UNKNOWN_ALIAS
    path = jsonl_path(sid)
    if not path:
        die(EXIT_NOTFOUND, "该会话没有正文文件：%s" % sid)
    turns, ai_title = parse_turns(path, with_summary=True)
    if not turns:
        die(EXIT_NOTFOUND, "该会话没有可解析的轮次：%s" % sid)
    cands = _pending_candidates(turns, args.max or 50)
    title = session_title(row, ai_title)
    if args.json:
        emit(json.dumps({
            "ok": True, "command": "pending",
            "account": {"alias": owner_alias},
            "session": {"id": sid, "title": title, "rounds": len(turns)},
            "count": len(cands),
            "candidates": cands,
        }, ensure_ascii=False, indent=2))
        return EXIT_OK
    emit("# 待确认候选 ｜ 会话 %s ｜ %s ｜ 共 %d 轮" % (sid[:8], title, len(turns)))
    if not cands:
        emit("没有扫到「等用户确认」的候选（启发式：问句 / 选项 / 要不要…）。")
        return EXIT_OK
    for c in cands:
        emit("- 待确认：第%d轮 ｜ 「%s」" % (c["round"], c["quote"]))
    emit("")
    emit("（以上是关键词启发式命中的候选，不是判定；请与用户确认哪些仍待处理，"
         "再用 note --pending \"第N轮 ｜ …\" 写进账本。）")
    return EXIT_OK


UNRESOLVED_HINTS = ("你选", "你定", "待定", "待确认", "等你", "你确认",
                    "要不要", "选一个", "你决定", "你觉得")


def _unresolved_of(turns):
    for t in reversed(turns):
        if not t.get("assistant"):
            continue
        tail = "\n".join(t["assistant"]).strip()
        if not tail:
            continue
        hit = tail.endswith("？") or tail.endswith("?") or any(h in tail for h in UNRESOLVED_HINTS)
        if hit:
            return True, t["no"], _one_line(tail[-160:], 160)
        return False, None, ""
    return False, None, ""


def cmd_resume(args):
    idx = load_index()


    if not args.project:
        plist = _list_projects()
        if len(plist) == 1:
            args.project = plist[0]["project"]
        elif len(plist) > 1:
            if args.json:
                emit(json.dumps({
                    "ok": False, "command": "resume", "needs_selection": True,
                    "projects": plist, "count": len(plist),
                    "hint": "有 %d 个项目已标记：请让用户选择后用 --project <项目名> 重跑" % len(plist),
                }, ensure_ascii=False, indent=2))
            else:
                _render_project_list(plist, "已标记的项目有 %d 个，请选一个（用 --project 指定）：" % len(plist))
            sys.stderr.write("需要选择：有 %d 个项目已标记，请用 --project <项目名> 指定\n" % len(plist))
            return EXIT_ARG

    back = args.back or 0
    ledger_path, ledger_blocks = None, []
    ledger_last = None
    ledger_facts = None
    target = None
    chain = []
    hop_block = ""
    root8 = ""

    if args.project:
        ledger_path, ledger_blocks, _ = _read_ledger(args.project)
        if ledger_blocks:
            ledger_last = ledger_blocks[-1]
            ledger_facts = _ledger_facts(ledger_blocks)

            for tok in (ledger_facts["root"], ledger_facts["session"]):
                if not tok:
                    continue
                hits = [r for r in idx.values() if r["id"].lower().startswith(tok.lower())]
                if len(hits) == 1:
                    target = hits[0]
                    break

    if args.project and ledger_blocks:

        for c in _ledger_chain(ledger_blocks):
            hits = [r for r in idx.values() if r["id"].lower().startswith(c["session"].lower())]
            if len(hits) == 1:
                c["session"] = hits[0]["id"][:8]
                c["account"] = alias_for(hits[0].get("user_id") or "") or UNKNOWN_ALIAS
            chain.append(c)
        root8 = ((ledger_facts or {}).get("root") or "")[:8]
        last = chain[-1] if chain else None

        if last and last["session"] and last["session"] != root8:
            hits = [r for r in idx.values() if r["id"].lower().startswith(last["session"].lower())]
            if len(hits) == 1:
                hp = jsonl_path(hits[0]["id"])
                if hp:
                    hop_turns, _ = parse_turns(hp)
                    for ht in reversed(hop_turns):
                        if ht.get("assistant"):
                            htxt = "\n".join(ht["assistant"]).strip()
                            if htxt:
                                if len(htxt) > 8000:
                                    htxt = htxt[:8000] + "\n[该棒回复过长，已截断]"
                                hop_block = (
                                    "### 上一棒停在这里（第 %d 棒 ｜ %s ｜ %s ｜ 会话 %s ｜ 第 %d 轮）\n%s"
                                    % (last["seq"], (last["ts"] or "-")[5:16], last["account"] or "?",
                                       last["session"], ht["no"], htxt))
                                break

    if target is None:
        pool = [r for r in idx.values()
                if not r.get("deleted_at") and jsonl_path(r["id"])]
        if args.account:
            uid, _ = resolve_account(args.account)
            pool = [r for r in pool if (r.get("user_id") or "") == uid]
        pool.sort(key=lambda x: -(x.get("last_activity_at") or 0))
        if back < 0 or back >= len(pool):
            die(EXIT_NOTFOUND, "回溯超出范围：--back %d，可用 %d 条" % (back, len(pool)))
        target = pool[back]

    sid = target["id"]
    uid = target.get("user_id") or ""
    owner_alias = alias_for(uid) or UNKNOWN_ALIAS
    path = jsonl_path(sid)
    if not path:
        die(EXIT_NOTFOUND, "该会话没有正文文件：%s" % sid)

    turns, ai_title = parse_turns(path, with_summary=True)
    if not turns:
        die(EXIT_DATA, "该会话没有可解析的轮次：%s" % sid)

    total = len(turns)
    do_redact = bool(args.redact)

    def clean(s):
        return redact(s) if do_redact else s

    if args.rounds:
        a, b = _parse_rounds(args.rounds)
        sel = turns[a - 1:b]
    else:
        sel = list(turns)

    def render(t):
        out = ["## 第 %d 轮 ｜ 用户 ｜ %s" % (t["no"], fmt_ts_sec(t["ts"]))]
        out.append(clean(t["user"]))
        if t.get("assistant"):
            out.append("")
            out.append("### 助手")
            out.append(clean("\n\n".join(t["assistant"])))
        return "\n".join(out)

    rendered = [(t, render(t)) for t in sel]
    budget = max(4000, args.max_chars - (len(hop_block) + 200 if hop_block else 0))
    dropped, truncated = 0, False
    while rendered and sum(len(x) for _, x in rendered) > budget:
        if len(rendered) > 1:
            rendered.pop(0)
            dropped += 1
        else:
            t, txt = rendered[0]
            rendered[0] = (t, txt[: max(0, budget - 80)] + "\n\n[本轮正文已按字符预算截断]")
            truncated = True
            break
    if dropped:
        truncated = True
    kept = [t for t, _ in rendered]
    first_no = kept[0]["no"] if kept else 0
    last_no = kept[-1]["no"] if kept else 0
    body = "\n\n".join(txt for _, txt in rendered)


    status_lines, status_source, ledger_ts = [], "session_tail", ""
    if ledger_facts:
        if ledger_facts["breakpoint"]:
            status_lines.append("- 断点：" + ledger_facts["breakpoint"])
        if chain:
            parts = []
            for c in chain:
                mark = "（根）" if c["session"] == root8 else ""
                if c["seq"] == len(chain):
                    mark += "（当前）"
                d = c["ts"][5:10] if len(c["ts"]) >= 10 else (c["ts"] or "-")
                parts.append("第%d棒 %s %s %s%s" % (
                    c["seq"], d, c["account"] or "?", c["session"], mark))
            status_lines.append("- 接力链：" + " → ".join(parts))
        for key, title in (("conclusion", "结论"), ("pending", "待确认"),
                           ("open", "待决"), ("artifact", "产出物")):
            vals = ledger_facts[key]
            if not vals:
                continue
            for v in vals[:12]:
                status_lines.append("- %s：%s" % (title, v))
            if len(vals) > 12:
                status_lines.append("- %s：…还有 %d 条，见账本文件" % (title, len(vals) - 12))
        if status_lines:
            status_source = "project_ledger"
            ledger_ts = ledger_facts["latest_ts"] or (
                ledger_last[0].lstrip("# ").strip() if ledger_last else "")
    if not status_lines:
        status_lines = ["- 上次在说：%s" % _one_line(turns[-1]["user"], 60)]
        status_source = "session_tail"

    found, at_turn, quote = _unresolved_of(turns)
    title = session_title(target, ai_title)
    source_label = "以下来自账号 %s（%s）" % (owner_alias, fmt_date(target.get("last_activity_at")))
    body_out = (hop_block + "\n\n" + body) if hop_block else body

    if args.json:
        emit(json.dumps({
            "ok": True,
            "command": "resume",
            "account": {"alias": owner_alias, "user_id": uid},
            "session": {"id": sid, "title": clean(title), "rounds": total,
                        "last_activity": fmt_ts(target.get("last_activity_at"))},
            "selection": {"back": back, "rounds": args.rounds,
                          "project": args.project or None,
                          "from": "project_ledger" if (ledger_facts and target) else "recent_sessions"},
            "status_line": {"text": "\n".join(status_lines), "source": status_source,
                            "ledger_ts": ledger_ts or None},
            "ledger_root_session": (ledger_facts or {}).get("root") or None,
            "chain": chain,
            "previous_hop": {
                "shown": bool(hop_block),
                "session": (chain[-1]["session"] if chain else None),
                "account": (chain[-1]["account"] if chain else None),
            },
            "source_label": source_label,
            "body": body_out,
            "unresolved": {"found": found, "at_turn": at_turn, "quote": quote or "",
                           "text": ("第 %d 轮：助手停在「%s」——这里当时还没定。" % (at_turn, quote))
                           if found else "未发现明确的未决决策点"},
            "ledger": {"path": ledger_path, "source_labeled": False},
            "truncated": truncated,
            "window": {"first_round": first_no, "last_round": last_no,
                       "total_rounds": total, "chars": len(body)},
        }, ensure_ascii=False, indent=2))
        return EXIT_OK

    emit("## ① 上次做到哪")
    for s in status_lines:
        emit(s)
    if status_source == "project_ledger":
        emit("（来源：项目账本 %s，最后一条 %s）" % (os.path.basename(ledger_path), ledger_ts))
    else:
        emit("（来源：会话尾部推断；未用项目账本）")
    emit("")
    emit(source_label)
    emit("")
    emit("## ② 上次会话（完整内容）")
    emit("")
    if hop_block:
        emit(hop_block)
        emit("")
        emit("### 根会话原文（会话 %s ｜ 预算内最近轮次）" % sid[:8])
        emit("")
    emit(body)
    if truncated:
        emit("")
        emit("[已截断：共 %d 轮，本次只带出第 %d~%d 轮；更早的用 "
             "show %s --rounds <A-B> 或 show %s --grep <关键词> 翻取]"
             % (total, first_no, last_no, sid[:8], sid[:8]))
    emit("")
    emit("## ③ 当时还没定")
    if found:
        emit("- 第 %d 轮：助手停在「%s」——这里当时还没定。" % (at_turn, quote))
    else:
        emit("- 未发现明确的未决决策点")
    emit("")
    emit("（以上是老号停下的现场。是否继续、怎么继续，等用户发话；不要自行联网、不要自行执行待决项。）")
    return EXIT_OK


PROMPT_MAX_CHARS = 1200


def _prompt_text(items):
    head = ("你现在接手一个跨账号的工作。以下是本机最近的可接续会话"
            "（时间 ｜ 首句 ｜ 轮数 ｜ 账号）：\n\n")
    tail = ("\n请用 resume 命令接续我指定的那一条（用 --back N 指明是最近第几个）。"
            "读完后把账本摘要与老号最后一轮回复原文呈现给我，然后停住等我指示；"
            "不要联网、不要自行执行待决项，需要更早的历史就用 show --rounds / --grep 去翻，不要凭印象编。")
    lines = []
    used = len(head) + len(tail)
    for i, it in enumerate(items, 1):
        line = "%d. %s ｜ %s ｜ %s 轮 ｜ %s" % (
            i, it["time"], it["snippet"], it["rounds"], it["account"])
        if used + len(line) + 1 > PROMPT_MAX_CHARS:
            break
        lines.append(line)
        used += len(line) + 1
    return head + "\n".join(lines) + tail


def cmd_handoff(args):
    idx = load_index()


    export_info = None
    if args.export:
        row = _find_session(idx, args.export)
        sid = row["id"]
        uid = row.get("user_id") or ""
        owner_alias = alias_for(uid) or UNKNOWN_ALIAS
        path = jsonl_path(sid)
        if not path:
            die(EXIT_NOTFOUND, "该会话没有正文文件：%s" % sid)
        turns, ai_title = parse_turns(path, with_summary=False)
        if not turns:
            die(EXIT_DATA, "该会话没有可解析的轮次：%s" % sid)
        total = len(turns)
        do_redact = not args.no_redact

        def clean(s):
            return redact(s) if do_redact else s

        title = session_title(row, ai_title)
        project = _safe_name(args.project or title, 16)
        date = fmt_date(row.get("last_activity_at"))
        fname = "%s__%s__%s__%s.md" % (project, owner_alias, date, sid[:8])
        if args.out:
            if "/" in args.out or "\\" in args.out or args.out in (".", ".."):
                die(EXIT_ARG, "--out 只能是文件名，不含路径：%s" % args.out)
            fname = args.out
        outpath = _inside_home(os.path.join(HANDOFF_DIR, fname))


        sel = turns[-6:]
        blocks = []
        for t in sel:
            part = ["## 第 %d 轮 ｜ 用户 ｜ %s" % (t["no"], fmt_ts_sec(t["ts"])), clean(t["user"])]
            if t.get("assistant"):
                part.append("")
                part.append("### 助手")
                part.append(clean("\n\n".join(t["assistant"])))
            blocks.append("\n".join(part))
        dropped = 0
        while len(blocks) > 1 and sum(len(b) for b in blocks) > args.max_chars:
            blocks.pop(0)
            dropped += 1
        body = "\n\n".join(blocks)
        if len(body) > args.max_chars:
            body = body[: args.max_chars - 80] + "\n\n[正文已按字符预算截断]"

        timeline = []
        for t in turns:
            timeline.append("- 第 %d 轮 %s ｜ 用户：%s" % (
                t["no"], fmt_ts_sec(t["ts"])[11:], _one_line(t["user"], 80)))

        md = []
        md.append("# 交接件｜跨多多 · 项目：%s" % project)
        md.append("")
        md.append("- 账号：%s（%s）" % (owner_alias, uid))
        md.append("- 会话：%s ｜ 共 %d 轮 ｜ %s ~ %s" % (
            sid, total, fmt_ts(row.get("created_at")), fmt_ts(row.get("last_activity_at"))))
        md.append("- 导出时间：%s" % datetime.now().strftime("%Y-%m-%d %H:%M"))
        md.append("- 说明：本文件自包含，脱离原技能也能读懂；可直接贴给任意 Agent 继续。")
        md.append("")
        md.append("## 时间线")
        md.append("")
        md.extend(timeline)
        md.append("")
        md.append("## 正文（最后 %d 轮全文）" % len(blocks))
        md.append("")
        md.append(body)
        if dropped:
            md.append("")
            md.append("[正文已截断：显示第 %d~%d 轮]" % (sel[-len(blocks)]["no"], sel[-1]["no"]))
        md.append("")
        md.append("## 待决事项与产出物（占位）")
        md.append("")
        md.append("- 待决：未记录（可在原账号用 note --open 写入项目账本）")
        md.append("- 产出物：未记录")
        md.append("")
        md.append("---")
        md.append("本交接件由「跨多多（WorkBuddy 版）」只读导出；如含敏感信息请自行确认。")

        content = "\n".join(md) + "\n"
        try:
            os.makedirs(HANDOFF_DIR, exist_ok=True)
            with open(outpath, "w", encoding="utf-8") as f:
                f.write(content)
        except OSError as e:
            die(EXIT_WRITE, "交接件写入失败（exit 6）：%s -> %s" % (e, outpath))

        export_info = {"written": True, "path": outpath, "format": "markdown",
                       "bytes": len(content.encode("utf-8")), "chars": len(content),
                       "sessions": sid, "project": project,
                       "sections": ["meta", "timeline", "body", "open_items", "footer"]}


    cand = [r for r in idx.values() if not r.get("deleted_at") and jsonl_path(r["id"])]
    if args.account:
        uid, _ = resolve_account(args.account)
        cand = [r for r in cand if (r.get("user_id") or "") == uid]
    if args.since:
        lo = _day_start(args.since)
        cand = [r for r in cand if (r.get("last_activity_at") or 0) >= lo]
    cand.sort(key=lambda x: -(x.get("last_activity_at") or 0))
    top = cand[: max(0, args.limit)]

    items = []
    for r in top:
        p = jsonl_path(r["id"])
        tlist, ai_title = parse_turns(p)
        first = _one_line(tlist[0]["user"], 18) if tlist else "(空)"
        items.append({
            "session_id": r["id"],
            "account": alias_for(r.get("user_id")) or UNKNOWN_ALIAS,
            "last_activity": fmt_ts(r.get("last_activity_at")),
            "title": session_title(r, ai_title),
            "snippet": first,
            "rounds": len(tlist),
            "time": fmt_ts(r.get("last_activity_at")),
        })

    prompt = _prompt_text(items)

    if args.json:
        payload = {
            "ok": True, "command": "handoff",
            "listing": {"items": items, "count": len(items),
                        "sort": "last_activity_desc", "scoring": "none"},
            "prompt": {"text": prompt, "chars": len(prompt), "max_chars": PROMPT_MAX_CHARS,
                       "contains_body": False},
        }
        if export_info:
            payload["export"] = export_info
        emit(json.dumps(payload, ensure_ascii=False, indent=2))
        return EXIT_OK

    emit("可接续会话（按时间倒序 ｜ 时间 ｜ 首句 ｜ 轮数 ｜ 账号）：")
    for i, it in enumerate(items, 1):
        emit("%d. %s ｜ %s ｜ %s 轮 ｜ %s" % (
            i, it["time"], it["snippet"], it["rounds"], it["account"]))
    emit("")
    emit("接续提示词（整段复制，贴到新会话即可）：")
    emit("-" * 56)
    emit(prompt)
    emit("-" * 56)
    if export_info:
        emit("")
        emit("已导出交接件：%s" % export_info["path"])
        emit("（%d 字符 ｜ 自包含，可贴给任意 Agent）" % export_info["chars"])
    return EXIT_OK


def cmd_selftest(_args):
    checks = []

    def chk(name, cond, detail=""):
        checks.append((name, bool(cond), detail))

    def skip(name, why):
        checks.append((name, None, why))

    try:
        idx = load_index()
        chk("能读取本机会话表", isinstance(idx, dict), "%d 条会话" % len(idx))
        chk("能发现 WorkBuddy 数据根", bool(ROOTS), "、".join(r["edition"] for r in ROOTS))
    except SystemExit:
        raise
    except Exception as e:
        chk("能读取本机会话表", False, "%s: %s" % (type(e).__name__, e))
        idx = {}

    table = load_aliases()
    if table:
        chk("别名表非空", len(table) >= 1, "、".join(sorted(table.keys())))
        chk("别名均为全码形式", all(re.match(r"^[A-Za-z]+[0-9]{3,}$", a) for a in table),
            "、".join(sorted(table.keys())))
        chk("无裸尾号别名", not any(re.match(r"^[0-9]+$", a) for a in table))
    else:
        skip("别名表校验", "尚未初始化（运行 init 自动登记本机账号）")

    picked = None
    for cand in idx.values():
        pp = jsonl_path(cand["id"])
        if pp:
            picked = (cand["id"], pp)
            break
    if picked:
        try:
            turns, _ = parse_turns(picked[1])
            chk("能解析会话正文", isinstance(turns, list), "%s 共 %d 轮" % (picked[0][:8], len(turns)))
        except Exception as e:
            chk("能解析会话正文", False, "%s" % e)
    else:
        skip("会话正文解析校验", "本机没有正文文件")

    chk("脱敏命中 JWT", redact("eyJhbGciOiJIUzUxMiIsInR5cCI6IkpXVCJ9abc") == "[REDACTED]")
    chk("脱敏命中 sk-", redact("sk-abcdefghijklmnopqrstuvwxyz01") == "[REDACTED]")
    chk("脱敏命中 Bearer", redact("Bearer abc.def.ghi") == "[REDACTED]")

    blocks = [["## 2026-12-31 14:25 · 会话接续记录", "- 结论：A", "- 待决：X", "- 会话：aaaaaaaa"],
              ["## 2026-12-31 14:30 · 会话接续记录", "- 结论：B", "- 待确认：第48轮 ｜ 「…」",
               "- 根会话：aaaaaaaa", "- 会话：bbbbbbbb"]]
    f = _ledger_facts(blocks)
    chk("账本聚合：结论跨记录累积", f["conclusion"] == ["A", "B"], str(f["conclusion"]))
    chk("账本聚合：待决不被新记录盖掉", f["open"] == ["X"], str(f["open"]))
    chk("账本聚合：根会话不漂移", f["root"] == "aaaaaaaa", str(f["root"]))
    chk("接力链按会话去重保序",
        [c["session"] for c in _ledger_chain(blocks)] == ["aaaaaaaa", "bbbbbbbb"],
        str([c["session"] for c in _ledger_chain(blocks)]))
    chk("待确认候选扫得出收尾问句",
        bool(_pending_candidates([{"no": 3, "assistant": ["方案 A/B 都行。\n\n你选哪个？"]}])))

    ok = all(c[1] is not False for c in checks)
    for name, passed, detail in checks:
        tag = "SKIP" if passed is None else ("PASS" if passed else "FAIL")
        emit("[%s] %s%s" % (tag, name, ("  — " + detail) if detail else ""))
    passed_n = sum(1 for c in checks if c[1] is True)
    skip_n = sum(1 for c in checks if c[1] is None)
    emit("")
    emit("自检结果：%s（%d 通过 / %d 跳过 / 共 %d 项）" % (
        "全部通过" if ok else "存在失败", passed_n, skip_n, len(checks)))
    return EXIT_OK if ok else 1


def build_parser():
    p = argparse.ArgumentParser(
        prog="wbctx.py",
        description="WorkBuddy 跨账号会话接续 · 只读内核（不写任何账号数据文件）")
    p.add_argument("--selftest", action="store_true", help="运行内部断言自检")
    sub = p.add_subparsers(dest="cmd")

    ini = sub.add_parser("init", help="首次初始化：生成本机账号别名表（只补缺，不改已登记）")
    ini.add_argument("--json", action="store_true")
    ini.set_defaults(func=cmd_init)

    w = sub.add_parser("whoami", help="识别当前账号")
    w.add_argument("--self", help="覆盖识别：别名 | uuid | uuid 前缀")
    w.add_argument("--json", action="store_true")
    w.set_defaults(func=cmd_whoami)

    a = sub.add_parser("accounts", help="列出本机可见账号及统计")
    a.add_argument("--json", action="store_true")
    a.set_defaults(func=cmd_accounts)

    lg = sub.add_parser("ledger", help="会话台账")
    lg.add_argument("--account", help="账号别名 / uuid / uuid 前缀")
    lg.add_argument("--since", help="YYYY-MM-DD")
    lg.add_argument("--until", help="YYYY-MM-DD")
    lg.add_argument("--grep", help="标题 + 首条提问全文匹配")
    lg.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    lg.add_argument("--fast", action="store_true", help="不读正文文件，不算轮数")
    lg.add_argument("--include-empty", action="store_true", help="含无正文文件的会话")
    lg.add_argument("--include-deleted", action="store_true", help="含已删除会话")
    lg.add_argument("--json", action="store_true")
    lg.set_defaults(func=cmd_ledger)

    s = sub.add_parser("show", help="读取某条会话的原文片段")
    s.add_argument("session", help="会话 ID 前缀(>=6) 或 标题")
    s.add_argument("--account", help="归属校验：账号别名 / uuid / uuid 前缀")
    s.add_argument("--last", type=int, help="取最后 N 轮（默认 %d）" % DEFAULT_LAST)
    s.add_argument("--rounds", help="取第 A-B 轮（1 起）")
    s.add_argument("--grep", help="在正文里搜关键词")
    s.add_argument("--ctx", type=int, default=200, help="grep 命中行的上下文长度")
    s.add_argument("--role", choices=["user", "assistant", "both"], default="both")
    s.add_argument("--with-tools", action="store_true", help="附带工具调用名")
    s.add_argument("--with-tool-output", action="store_true",
                   help="附带工具产出原文（搜索结果/命令输出/文件内容，来自 function_call_result）")
    s.add_argument("--with-summary", action="store_true", help="附带历史压缩摘要")
    s.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    s.add_argument("--redact", action="store_true", help="输出前脱敏令牌样式串（默认不脱敏：内容只留在本机上下文）")
    s.add_argument("--no-redact", action="store_true", help="（兼容旧参数）等同默认行为")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_show)

    pf = sub.add_parser("projects", help="列出已标记的项目账本")
    pf.add_argument("--json", action="store_true")
    pf.set_defaults(func=cmd_projects)

    pd = sub.add_parser("pending", help="扫会话全部轮次，找「还等用户确认」的候选")
    pd.add_argument("session", help="会话 ID 前缀(>=6) 或 标题")
    pd.add_argument("--max", type=int, default=50, help="最多返回多少条候选（默认 50）")
    pd.add_argument("--json", action="store_true")
    pd.set_defaults(func=cmd_pending)

    h = sub.add_parser("handoff", help="可接续清单 + 接续提示词 + 交接件导出")
    h.add_argument("--account", help="只看某个账号")
    h.add_argument("--limit", type=int, default=12, help="清单条数（默认 12）")
    h.add_argument("--since", help="只看该日期之后 YYYY-MM-DD")
    h.add_argument("--export", metavar="SESSION", help="把指定会话导出为交接件")
    h.add_argument("--format", choices=["markdown", "json"], default="markdown")
    h.add_argument("--out", help="交接件文件名（不含路径）")
    h.add_argument("--max-chars", type=int, default=20000, help="交接件正文字符上限")
    h.add_argument("--project", help="交接件的项目名（默认取会话标题）")
    h.add_argument("--no-redact", action="store_true", help="导出件关闭脱敏（默认脱敏）")
    h.add_argument("--json", action="store_true")
    h.set_defaults(func=cmd_handoff)

    r = sub.add_parser("resume", help="把「上次那个」接到当前会话（三段输出）")
    r.add_argument("--back", type=int, default=0, help="回溯更早的第 N 个会话（0 = 最近）")
    r.add_argument("--rounds", help="只取第 A-B 轮（1 起）")
    r.add_argument("--project", help="读取该项目账本的断点与待决（并取账本指向的会话）")
    r.add_argument("--account", help="只在某个账号的会话里选")
    r.add_argument("--max-chars", type=int, default=40000, help="正文字符上限")
    r.add_argument("--redact", action="store_true", help="输出前脱敏（默认不脱敏）")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_resume)

    n = sub.add_parser("note", help="把结论 / 待确认 / 待决 / 产出物追加到项目账本")
    n.add_argument("--project", required=True, help="项目名（决定账本文件）")
    n.add_argument("--conclusion", action="append", help="一条已确认结论（可重复）")
    n.add_argument("--pending", action="append", help="一条待用户确认的候选（可重复，来自 pending 子命令）")
    n.add_argument("--open", action="append", help="一条待决事项（可重复）")
    n.add_argument("--artifact", action="append", help="一个产出物路径（可重复）")
    n.add_argument("--next", action="append", help="下一步（可重复）")
    n.add_argument("--breakpoint", help="断点标记（本次干到哪）")
    n.add_argument("--session", help="显式指定本棒会话（id 前缀或标题）；默认自动取最近写入的会话")
    n.add_argument("--json", action="store_true")
    n.set_defaults(func=cmd_note)

    return p


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.selftest:
        return cmd_selftest(args)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return EXIT_ARG
    try:
        return args.func(args)
    except SystemExit:
        raise
    except BrokenPipeError:
        return EXIT_OK
    except Exception as e:
        die(EXIT_ARG, "%s: %s" % (type(e).__name__, e))


if __name__ == "__main__":
    sys.exit(main())
