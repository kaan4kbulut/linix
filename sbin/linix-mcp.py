#!/usr/bin/env python3
"""Linix-Computer v3.1 — Sıfır-Bağımlılıklı Yerel MCP Sunucusu ve CLI İstihbarat Motoru.

Hem MCP Stdio JSON-RPC (2025-03-26 satır-tabanlı ve Content-Length çerçeveleme)
hem '--cli / --cli-b64 <arac> <json>' doğrudan komut satırı çağrısını
hem de Promptfoo 'call_api(prompt, options, context)' değerlendirme arayüzünü destekler.
Sıfır üçüncü parti paket (yalnızca Python 3.8+ standart kütüphanesi) kullanır.
"""
import base64
import contextlib
import datetime
import json
import os
import pathlib
import re
import sqlite3
import sys
import time
from typing import Any, Dict, List, Optional, Set

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
VALID_SWARM_ID_RE = re.compile(r"^swarm-[A-Za-z0-9_-]{3,64}$")


def strip_toml_comment(line: str) -> str:
    in_q = False
    esc = False
    for idx, ch in enumerate(line):
        if esc:
            esc = False
            continue
        if ch == "\\":
            esc = True
            continue
        if ch == '"':
            in_q = not in_q
            continue
        if not in_q and ch == "#":
            return line[:idx].strip()
    return line.strip()


def parse_toml_array(inner: str) -> List[str]:
    return [m.group(1).replace('\\"', '"').replace("\\\\", "\\") for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', inner)]


def read_linix_toml(path: pathlib.Path) -> Dict[str, Dict[str, Any]]:
    if not path.exists():
        return {}
    res: Dict[str, Dict[str, Any]] = {"_root": {}}
    sec = "_root"
    in_arr = False
    arr_key = ""
    arr_buf = ""
    for raw_ln in path.read_text(encoding="utf-8-sig").splitlines():
        clean = strip_toml_comment(raw_ln)
        if not clean:
            continue
        if in_arr:
            arr_buf += " " + clean
            if clean.endswith("]"):
                res[sec][arr_key] = parse_toml_array(arr_buf)
                in_arr = False
                arr_key = ""
                arr_buf = ""
            continue
        msec = re.match(r"^\[([A-Za-z0-9_.-]+)\]$", clean)
        if msec:
            sec = msec.group(1)
            res.setdefault(sec, {})
            continue
        mkv = re.match(r"^([A-Za-z0-9_-]+)\s*=\s*(.+)$", clean)
        if mkv:
            k, v = mkv.group(1), mkv.group(2).strip()
            if v.startswith("[") and not v.endswith("]"):
                in_arr = True
                arr_key = k
                arr_buf = v
            elif v.startswith("[") and v.endswith("]"):
                res[sec][k] = parse_toml_array(v[1:-1])
            elif v.startswith('"') and v.endswith('"'):
                res[sec][k] = v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
            elif v == "true":
                res[sec][k] = True
            elif v == "false":
                res[sec][k] = False
            elif re.match(r"^-?\d+$", v):
                res[sec][k] = int(v)
            else:
                res[sec][k] = v
    return res


def parse_iso_epoch(ts: Any) -> Optional[float]:
    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        val = float(ts)
        return val / 1000.0 if val > 1e11 else val
    s = str(ts).strip()
    if not s:
        return None
    if re.match(r"^\d+(\.\d+)?$", s):
        val = float(s)
        return val / 1000.0 if val > 1e11 else val
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.datetime.fromisoformat(s).timestamp()
    except Exception:
        return None


def empty_bucket() -> Dict[str, Any]:
    return {"input_tokens": 0, "output_tokens": 0, "cache_read_tokens": 0, "reasoning_tokens": 0, "turns": 0}


def add_to_buckets(buckets: Dict[str, Dict[str, Any]], ts_epoch: Optional[float], now_s: float,
                   inp: int, out: int, cache_r: int = 0, reas: int = 0) -> None:
    if ts_epoch is None:
        return
    age = now_s - ts_epoch
    if age < -300:
        return
    for key, max_age in (("window_5h", 5 * 3600), ("window_24h", 24 * 3600), ("window_7d", 7 * 86400)):
        if age <= max_age:
            b = buckets[key]
            b["input_tokens"] += max(0, int(inp or 0))
            b["output_tokens"] += max(0, int(out or 0))
            b["cache_read_tokens"] += max(0, int(cache_r or 0))
            b["reasoning_tokens"] += max(0, int(reas or 0))
            b["turns"] += 1


def read_active_cooldowns(now_s: Optional[float] = None) -> Dict[str, str]:
    ref_now = now_s if now_s is not None else time.time()
    cooldowns: Dict[str, str] = {}
    q_state_file = REPO_ROOT / "var" / "run" / "quota.local.json"
    if q_state_file.exists():
        try:
            raw_cd = json.loads(q_state_file.read_text(encoding="utf-8-sig")).get("cooldowns") or {}
            for k, v in raw_cd.items():
                exp = parse_iso_epoch(v)
                if exp and exp > ref_now:
                    cooldowns[k] = v
        except Exception:
            pass
    return cooldowns


def open_sqlite_ro(db_path: pathlib.Path):
    uri = db_path.resolve().as_uri() + "?mode=ro"
    return contextlib.closing(sqlite3.connect(uri, uri=True, timeout=1.5))


def tool_quota_status(args: Dict[str, Any]) -> Dict[str, Any]:
    home = pathlib.Path(args["home_override"]) if args.get("home_override") else pathlib.Path.home()
    now_s = time.time()
    warnings: List[str] = []
    usage: Dict[str, Any] = {
        "claude": {"window_5h": empty_bucket(), "window_24h": empty_bucket(), "window_7d": empty_bucket()},
        "codex": {"window_5h": empty_bucket(), "window_24h": empty_bucket(), "window_7d": empty_bucket()},
        "opencode": {"window_5h": empty_bucket(), "window_24h": empty_bucket(), "window_7d": empty_bucket()},
    }

    # 1. Claude Code JSONL (.claude/projects & .claude/sessions) — sifir mesaj metni okuma!
    cutoff_7d = now_s - 7 * 86400
    for sub in ("projects", "sessions"):
        base = home / ".claude" / sub
        if not base.exists():
            continue
        for jf in base.rglob("*.jsonl"):
            try:
                jf_mtime = jf.stat().st_mtime
                if jf_mtime < cutoff_7d:
                    continue
                with jf.open("r", encoding="utf-8", errors="ignore") as fh:
                    for ln in fh:
                        if '"usage"' not in ln:
                            continue
                        try:
                            obj = json.loads(ln)
                        except Exception:
                            continue
                        if not isinstance(obj, dict):
                            continue
                        msg = obj.get("message") if isinstance(obj.get("message"), dict) else obj
                        u = msg.get("usage") if isinstance(msg, dict) else None
                        if not isinstance(u, dict):
                            continue
                        ts = parse_iso_epoch(obj.get("timestamp") or obj.get("created_at")) or jf_mtime
                        add_to_buckets(
                            usage["claude"], ts, now_s,
                            u.get("input_tokens", 0),
                            u.get("output_tokens", 0),
                            u.get("cache_read_input_tokens", 0),
                            0,
                        )
            except Exception:
                continue

    # 2. Codex (.codex/state_*.sqlite threads.tokens_used + .codex/sessions/**/*.jsonl)
    codex_dir = home / ".codex"
    if codex_dir.exists():
        state_dbs = sorted(codex_dir.glob("state_*.sqlite"), reverse=True)
        if state_dbs:
            try:
                with open_sqlite_ro(state_dbs[0]) as con:
                    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                    if "threads" in tables:
                        cols = {c[1] for c in con.execute("PRAGMA table_info(threads)").fetchall()}
                        if {"tokens_used", "updated_at_ms"}.issubset(cols):
                            min_ms = int(cutoff_7d * 1000)
                            for tok, up_ms in con.execute(
                                "SELECT tokens_used, updated_at_ms FROM threads WHERE updated_at_ms >= ? AND tokens_used > 0",
                                (min_ms,)
                            ).fetchall():
                                add_to_buckets(usage["codex"], parse_iso_epoch(up_ms), now_s, int(tok or 0), 0)
            except Exception as exc:
                warnings.append(f"codex sqlite okuma uyarisi: {exc}")
        sess_dir = codex_dir / "sessions"
        if sess_dir.exists() and usage["codex"]["window_7d"]["turns"] == 0:
            for jf in sess_dir.rglob("*.jsonl"):
                try:
                    jf_mtime = jf.stat().st_mtime
                    if jf_mtime < cutoff_7d:
                        continue
                    with jf.open("r", encoding="utf-8", errors="ignore") as fh:
                        for ln in fh:
                            if "token" not in ln:
                                continue
                            try:
                                obj = json.loads(ln)
                                if not isinstance(obj, dict):
                                    continue
                                payload_obj = obj.get("payload") if isinstance(obj.get("payload"), dict) else {}
                                info_obj = payload_obj.get("info") if isinstance(payload_obj.get("info"), dict) else {}
                                tu = info_obj.get("last_token_usage") or obj.get("usage")
                                if isinstance(tu, dict):
                                    ts = parse_iso_epoch(obj.get("timestamp")) or jf_mtime
                                    add_to_buckets(
                                        usage["codex"], ts, now_s,
                                        tu.get("input_tokens", 0), tu.get("output_tokens", 0),
                                        tu.get("cached_input_tokens", 0), tu.get("reasoning_output_tokens", 0)
                                    )
                            except Exception:
                                continue
                except Exception:
                    continue

    # 3. OpenCode (.local/share/opencode/opencode.db — salt-okunur session_v2 veya message, ASLA account/credential degil!)
    oc_db = home / ".local" / "share" / "opencode" / "opencode.db"
    if oc_db.exists():
        try:
            with open_sqlite_ro(oc_db) as con:
                tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                min_ms = int(cutoff_7d * 1000)
                if "session_v2" in tables:
                    cols = {c[1] for c in con.execute("PRAGMA table_info(session_v2)").fetchall()}
                    if {"tokens_input", "tokens_output", "time_updated"}.issubset(cols):
                        for tin, tout, treas, tcr, tup in con.execute(
                            "SELECT tokens_input, tokens_output, tokens_reasoning, tokens_cache_read, time_updated "
                            "FROM session_v2 WHERE time_updated >= ?", (min_ms,)
                        ).fetchall():
                            if (tin or 0) + (tout or 0) > 0:
                                add_to_buckets(usage["opencode"], parse_iso_epoch(tup), now_s, tin or 0, tout or 0, tcr or 0, treas or 0)
                elif "message" in tables:
                    cols = {c[1] for c in con.execute("PRAGMA table_info(message)").fetchall()}
                    if {"input_tokens", "output_tokens", "time_created"}.issubset(cols):
                        for tin, tout, tcr in con.execute(
                            "SELECT input_tokens, output_tokens, time_created FROM message WHERE time_created >= ?", (min_ms,)
                        ).fetchall():
                            add_to_buckets(usage["opencode"], parse_iso_epoch(tcr), now_s, tin or 0, tout or 0)
        except Exception as exc:
            warnings.append(f"opencode sqlite okuma uyarisi: {exc}")

    q_pol = read_linix_toml(REPO_ROOT / "etc" / "accounts" / "quota-policy.toml")
    cooldowns = read_active_cooldowns(now_s)

    wf = q_pol.get("waterfalls", {})
    inter_order = [p for p in wf.get("interactive_priority", []) if p not in cooldowns]
    auto_order = [p for p in wf.get("automation_priority", []) if p not in cooldowns]

    result = {
        "privacy": "zero_secret_numeric_only",
        "active_cooldowns": cooldowns,
        "protected_interactive_models": q_pol.get("protection", {}).get("protected_interactive_models", []),
        "interactive_waterfall": inter_order,
        "automation_waterfall": auto_order,
        "active_interactive_waterfall": inter_order,
        "active_automation_waterfall": auto_order,
        "warnings": warnings,
        "usage": usage,
    }
    return result


def is_protected_model(model_id: str, protected_tokens: List[str]) -> bool:
    low = model_id.lower()
    return any(tok.lower() in low for tok in protected_tokens)


def normalize_provider_key(model_id: str) -> str:
    prov = model_id.split("/", 1)[0].strip().lower()
    return "ollama_local" if prov == "ollama" else prov


DOC_TYPO_RE = re.compile(r"\b(readme|yaz[ıi]m\s+hatas[ıi]|typo|imla|yorum\s+sat[ıi]r[ıi])\b", re.IGNORECASE)
XHIGH_RE = re.compile(
    r"\b(formal|tla\+|kani|race\s+condition|yar[ıi][şs]\s+durumu|deadlock|kilitlenm\w*|veri\s+bozulm\w*|rtl|[çc]ekirde[kğ]\w*|kernel|kriptograf\w*|k[öo]r\s+nokta|blindspot|2-strike|sal[ıi]n[ıi]m)\b",
    re.IGNORECASE,
)
HIGH_RE = re.compile(
    r"\b(mimari|architect\w*|s[öo]zle[şs]me|contract|ara[şs]t[ıi]r\w*|research|g[üu]venlik|security|migrasyon|migration|dag)\b",
    re.IGNORECASE,
)
FAST_RE = re.compile(
    r"\b(tara|scan|listele|[öo]zetle|format|lint|log|ba[şs]l[ıi]k|izci|scout)\b",
    re.IGNORECASE,
)
TIER_RANK = {"fast": 1, "workhorse": 2, "frontier": 3}


def tool_recommend_model(args: Dict[str, Any]) -> Dict[str, Any]:
    task = str(args.get("task", "")).strip()
    module_id = str(args.get("module_id", "")).strip()
    mode = str(args.get("mode", "interactive")).strip().lower()

    reg = read_linix_toml(REPO_ROOT / "etc" / "models" / "registry.toml")
    dom = read_linix_toml(REPO_ROOT / "etc" / "models" / "domain-routing.toml")
    qpol = read_linix_toml(REPO_ROOT / "etc" / "accounts" / "quota-policy.toml")
    protected = list(qpol.get("protection", {}).get("protected_interactive_models", ["neon", "carbon", "helium", "hydrogen"]))
    cooldowns: Set[str] = set(read_active_cooldowns().keys())

    domain_name = ""
    domain_tier = "workhorse"
    tier = "workhorse"
    effort = "medium"
    domain_candidates: List[str] = []

    for sec, cfg in dom.items():
        if not sec.startswith("domains."):
            continue
        if module_id and module_id in (cfg.get("modules") or []):
            domain_name = sec.split(".", 1)[1]
            domain_tier = str(cfg.get("primary_tier", tier))
            tier = domain_tier
            effort = str(cfg.get("default_effort", effort))
            domain_candidates = list(cfg.get("preferred_models") or [])
            break

    reason_parts: List[str] = []
    if domain_name:
        reason_parts.append(f"Alan={domain_name} ({module_id})")

    escalated = False
    if XHIGH_RE.search(task) and not DOC_TYPO_RE.search(task):
        escalated = TIER_RANK["frontier"] > TIER_RANK.get(domain_tier, 2)
        tier = "frontier"
        effort = "xhigh"
        reason_parts.append("yuksek kaldiracli formal/cekirdek/kor-nokta eskalasyonu (frontier#xhigh)")
    elif HIGH_RE.search(task):
        escalated = TIER_RANK["frontier"] > TIER_RANK.get(domain_tier, 2)
        tier = "frontier"
        effort = "high"
        reason_parts.append("mimari sozlesme, guvenlik veya derin arastirma sentezi (frontier#high)")
    elif not domain_name and FAST_RE.search(task):
        tier = "fast"
        effort = "low"
        reason_parts.append("hizli kesif/tarama gorevi (asiri-dusunme engeli fast#low)")
    else:
        reason_parts.append(f"statik alan/kural tabanli {tier}#{effort} profili")

    tier_cfg = reg.get(f"tiers.{tier}", {})
    if mode == "automation":
        tier_auto = list(tier_cfg.get("automation_safe_candidates") or [])
        base_pool = (tier_auto + domain_candidates) if escalated else (domain_candidates + tier_auto)
        filtered_pool = [m for m in base_pool if not is_protected_model(m, protected)]
        # quota-policy.toml automation_priority siralamasina gore kararlı (stable) onceliklendir
        auto_prio = list(qpol.get("waterfalls", {}).get("automation_priority", []))
        prio_rank = {p: idx for idx, p in enumerate(auto_prio)}
        dedup_pool: List[str] = []
        for m in filtered_pool:
            if m not in dedup_pool:
                dedup_pool.append(m)
        pool = sorted(dedup_pool, key=lambda m: prio_rank.get(normalize_provider_key(m), 999))
        reason_parts.append("otomasyon kisisel model kalkani + automation_priority aktif")
    else:
        tier_rec = list(tier_cfg.get("recommended_candidates") or [])
        raw_pool = (tier_rec + domain_candidates) if escalated else (domain_candidates + tier_rec)
        pool = []
        for m in raw_pool:
            if m not in pool:
                pool.append(m)

    chosen = None
    for cand in pool:
        if normalize_provider_key(cand) not in cooldowns:
            chosen = cand
            break
    if chosen is None:
        return {
            "status": "unavailable",
            "task": task,
            "module_id": module_id,
            "mode": mode,
            "error": "Tum aday saglayicilar 429 soguma durumunda.",
            "active_cooldowns": read_active_cooldowns(),
            "recommended_model": "",
            "recommended_with_effort": "",
            "rationale": " | ".join(reason_parts + ["tum adaylar sogumada (unavailable)"]),
        }

    live_cache_path = REPO_ROOT / "var" / "run" / "models-live.local.json"
    live_meta: Dict[str, Any] = {"synced": False}
    if live_cache_path.exists():
        try:
            lc = json.loads(live_cache_path.read_text(encoding="utf-8-sig"))
            live_meta = {"synced": True, "synced_at": lc.get("synced_at", ""), "total_models": lc.get("total_models", 0)}
        except Exception:
            pass

    budget = reg.get(f"effort_levels.{effort}", {}).get("thinking_budget_tokens", 8192)
    with_effort = f"{chosen}#{effort}"
    rationale = " | ".join(reason_parts)
    return {
        "task": task,
        "module_id": module_id,
        "mode": mode,
        "tier": tier,
        "effort": effort,
        "thinking_budget_tokens": budget,
        "recommended_model": chosen,
        "model_with_effort": with_effort,
        "recommended_model_with_effort": with_effort,
        "rationale": rationale,
        "protected_models_filtered": mode == "automation",
        "live_catalog": live_meta,
    }


def tool_project_studio(args: Dict[str, Any]) -> Dict[str, Any]:
    pid = str(args.get("project_id", "")).strip()
    proj_root = REPO_ROOT / "projects"
    found_dir: Optional[pathlib.Path] = None
    for pt in proj_root.rglob("project.toml"):
        if pt.parent.name == "_blueprint":
            continue
        cfg = read_linix_toml(pt)
        if cfg.get("project", {}).get("id") == pid or pt.parent.name == pid:
            found_dir = pt.parent
            break
    if not found_dir:
        return {"found": False, "project_id": pid, "error": f"Proje kaydi bulunamadi: {pid}"}

    pcfg = read_linix_toml(found_dir / "project.toml").get("project", {})
    tcfg = read_linix_toml(found_dir / "team.toml")
    roles = {}
    for sec, val in tcfg.items():
        if sec.startswith("roles."):
            roles[sec.split(".", 1)[1]] = val
    return {
        "found": True,
        "project_id": pcfg.get("id", pid),
        "category": pcfg.get("category", found_dir.parent.name),
        "dossier_path": str(found_dir.relative_to(REPO_ROOT).as_posix()),
        "project": pcfg,
        "roles": roles,
    }


SYMBOL_PATTERNS = [
    re.compile(r"^\s*(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?(fn|struct|enum|trait|mod|type)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(function|class|interface|type|enum)\s+([A-Za-z_$][A-Za-z0-9_$]*)"),
    re.compile(r"^\s*(?:async\s+)?(def|class)\s+([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"^\s*(func|type)\s+(?:\([^)]+\)\s*)?([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"^\s*(function)\s+([A-Za-z_][A-Za-z0-9_-]*)", re.IGNORECASE),
]
CODE_EXTS = {".rs", ".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".c", ".h", ".cpp", ".hpp", ".sv", ".ps1"}
SKIP_DIR_NAMES = {".git", "node_modules", "target", ".venv", "__pycache__", "var"}


def tool_code_map(args: Dict[str, Any]) -> Dict[str, Any]:
    target = pathlib.Path(str(args.get("target_path", "."))).resolve()
    max_files = max(1, min(int(args.get("max_files", 40)), 200))
    if not target.exists():
        return {"error": f"Yol bulunamadi: {target}"}
    if target.is_file():
        files = [target]
    else:
        files = []
        for dirpath, dirnames, filenames in os.walk(str(target)):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIR_NAMES)
            for fname in sorted(filenames):
                fp = pathlib.Path(dirpath) / fname
                if fp.suffix.lower() not in CODE_EXTS:
                    continue
                files.append(fp)
                if len(files) >= max_files:
                    break
            if len(files) >= max_files:
                break

    outline: Dict[str, List[str]] = {}
    for fp in files:
        syms: List[str] = []
        try:
            for idx, ln in enumerate(fp.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                for pat in SYMBOL_PATTERNS:
                    m = pat.match(ln)
                    if m:
                        syms.append(f"L{idx}: {m.group(1)} {m.group(2)}")
                        break
        except Exception:
            continue
        rel = fp.name if target.is_file() else str(fp.relative_to(target).as_posix())
        outline[rel] = syms[:50]
    return {"target": str(target), "file_count": len(outline), "files_scanned": len(outline), "symbols": outline}


def resolve_safe_swarm_dir(sw_root: pathlib.Path, sid: str) -> Optional[pathlib.Path]:
    if not VALID_SWARM_ID_RE.match(sid):
        return None
    cand = (sw_root / sid).resolve()
    if cand.parent != sw_root.resolve():
        return None
    return cand


def tool_swarm_board(args: Dict[str, Any]) -> Dict[str, Any]:
    action = str(args.get("action", "list")).lower()
    sw_root = REPO_ROOT / "var" / "run" / "swarm"
    sid = str(args.get("swarm_id", "")).strip()

    if action in ("post", "read") and sid:
        sdir = resolve_safe_swarm_dir(sw_root, sid)
        if sdir is None:
            return {"error": f"Gecersiz swarm_id (path traversal engellendi): {sid}"}
        bp = sdir / "BOARD.md"
        if not bp.exists():
            return {"error": f"Swarm bulunamadi: {sid}"}
        if action == "post":
            role = re.sub(r"[^A-Za-z0-9_.-]", "_", str(args.get("role", "agent")))[:40]
            msg = str(args.get("message", "")).strip()
            stamp = time.strftime("%H:%M:%S")
            ev_line = json.dumps({"time": stamp, "role": role, "message": msg}, ensure_ascii=False) + "\n"
            with (sdir / "events.jsonl").open("a", encoding="utf-8") as ef:
                ef.write(ev_line)
            with bp.open("a", encoding="utf-8") as bf:
                bf.write(f"- `[{stamp}] [{role}]` {msg}\n")
            return {"ok": True, "swarm_id": sid, "posted_by": role}
        return {"swarm_id": sid, "board_markdown": bp.read_text(encoding="utf-8-sig")}

    swarms = []
    if not sw_root.exists():
        return {"active_swarms": []}
    for d in sorted(sw_root.glob("swarm-*"), reverse=True):
        rp = d / "roster.json"
        if rp.exists():
            try:
                swarms.append(json.loads(rp.read_text(encoding="utf-8-sig")))
            except Exception:
                continue
    return {"active_swarms": swarms}


def call_api(prompt: str, options: Optional[Dict[str, Any]] = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Promptfoo python provider arayüzü (tests/evals/promptfooconfig.yaml)."""
    try:
        payload = json.loads(prompt) if prompt.strip().startswith("{") else {"task": prompt}
    except Exception:
        payload = {"task": prompt}
    res = tool_recommend_model(payload)
    return {"output": json.dumps(res, ensure_ascii=False)}


TOOLS_SPEC = [
    {
        "name": "linix_recommend_model",
        "description": "Görevin zorluğuna, 27 modül alan karnesine, SWE-bench/Aider kıyaslamalarına ve aktif kota durumuna göre en doğru model ve akıl yürütme eforunu (minimal..xhigh) önerir.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task": {"type": "string", "description": "Yapılacak mühendislik veya araştırma görevi"},
                "module_id": {"type": "string", "description": "Opsiyonel Linix modül kimliği (ör. 21-sys-platform-native)"},
                "mode": {"type": "string", "enum": ["interactive", "automation"], "description": "Çalışma modu (automation kişisel sınır modelleri korur)"},
            },
            "required": ["task"],
        },
    },
    {
        "name": "linix_quota_status",
        "description": "Yerel Claude JSONL, Codex SQLite/JSONL ve OpenCode opencode.db kayıtlarından son 5 saat ve 24 saatlik gerçek token kullanımını ve aktif kota şelalesini döndürür.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "linix_project_studio",
        "description": "Bağlı bir projenin (/projects/<kategori>/<id>/) modüler ekip rollerini, owned_paths dosya sahipliği sınırlarını ve doğrulama kapılarını döndürür.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string", "description": "Proje kimliği (ör. ornek-proje)"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "linix_code_map",
        "description": "Hedef klasördeki kaynak kodların fonksiyon, struct, trait ve sınıf imzalarını çıkararak %60-80 daha düşük tokenla yapısal kod haritası (RepoMap) sunar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string", "description": "Taranacak klasör veya dosya yolu"},
                "max_files": {"type": "integer", "description": "Maksimum dosya sayısı (varsayılan 40)"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "linix_swarm_board",
        "description": "Aktif çok-ajanlı sürülerin paylaşımlı karatahtasını (BOARD.md) listeler, okur veya yeni durum mesajı yazar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "read", "post"]},
                "swarm_id": {"type": "string"},
                "role": {"type": "string"},
                "message": {"type": "string"},
            },
        },
    },
]

DISPATCH = {
    "linix_recommend_model": tool_recommend_model,
    "linix_quota_status": tool_quota_status,
    "linix_project_studio": tool_project_studio,
    "linix_code_map": tool_code_map,
    "linix_swarm_board": tool_swarm_board,
}


def handle_rpc(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    method = str(msg.get("method", ""))
    req_id = msg.get("id")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if method == "initialize":
        proto_ver = str(params.get("protocolVersion") or "2025-03-26")
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": proto_ver,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "linix-os-mcp", "version": str((read_linix_toml(REPO_ROOT / "system.toml").get("system") or {}).get("version", "3.2.0"))},
            },
        }
    if method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        tname = str(params.get("name", ""))
        targs = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if tname not in DISPATCH:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Bilinmeyen arac: {tname}"}}
        if tname == "linix_quota_status" and "home_override" in targs:
            targs = {k: v for k, v in targs.items() if k != "home_override"}
        try:
            res = DISPATCH[tname](targs)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
            }
    if req_id is not None:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Desteklenmeyen metot: {method}"}}
    return None


def serve_stdio() -> int:
    stdin_b = sys.stdin.buffer
    stdout_b = sys.stdout.buffer
    while True:
        first = stdin_b.readline()
        if not first:
            break
        stripped = first.strip()
        if not stripped:
            continue
        use_headers = False
        low_first = stripped.lower()
        if low_first.startswith((b"content-length:", b"content-type:")):
            headers: Dict[str, str] = {}
            line_b = first
            while line_b and line_b not in (b"\r\n", b"\n"):
                if b":" in line_b:
                    hk, hv = line_b.split(b":", 1)
                    headers[hk.strip().decode("latin-1").lower()] = hv.strip().decode("latin-1")
                line_b = stdin_b.readline()
            cl_raw = headers.get("content-length")
            if not cl_raw:
                continue
            use_headers = True
            try:
                length = int(cl_raw)
            except ValueError:
                continue
            if length <= 0 or length > 16 * 1024 * 1024:
                continue
            body = stdin_b.read(length)
        else:
            body = stripped

        def send_msg(obj: Dict[str, Any]) -> None:
            pl = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            if use_headers:
                stdout_b.write(f"Content-Length: {len(pl)}\r\n\r\n".encode("ascii") + pl)
            else:
                stdout_b.write(pl + b"\n")
            stdout_b.flush()

        try:
            req = json.loads(body.decode("utf-8"))
        except Exception:
            send_msg({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        if not isinstance(req, dict):
            send_msg({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request (batch/non-object unsupported)"}})
            continue

        resp = handle_rpc(req)
        if resp is not None:
            payload = json.dumps(resp, ensure_ascii=False).encode("utf-8")
            if use_headers:
                stdout_b.write(f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii") + payload)
            else:
                stdout_b.write(payload + b"\n")
            stdout_b.flush()
    return 0


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] in ("--cli", "--cli-b64"):
        tname = sys.argv[2]
        if sys.argv[1] == "--cli-b64":
            raw_json = base64.b64decode(sys.argv[3]).decode("utf-8") if len(sys.argv) >= 4 and sys.argv[3].strip() else "{}"
            targs = json.loads(raw_json)
        else:
            targs = json.loads(sys.argv[3]) if len(sys.argv) >= 4 and sys.argv[3].strip() else {}
        if tname not in DISPATCH:
            sys.stderr.write(f"Bilinmeyen CLI araci: {tname}\n")
            return 1
        out = DISPATCH[tname](targs)
        payload = (json.dumps(out, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        sys.stdout.buffer.write(payload)
        sys.stdout.buffer.flush()
        return 0
    return serve_stdio()


if __name__ == "__main__":
    sys.exit(main())
