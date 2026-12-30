#!/usr/bin/env python3
"""Linix-Computer Proje-İçi PreToolUse Korkuluk Betiği (Fail-Closed, agent_type, Sır, Traversal ve MCP Zehirlenme Kalkanı).

Çıkış kodları:
  0 -> İzin verildi
  2 -> Güvenlik, yetki, bozuk girdi veya dosya sahipliği ihlali nedeniyle bloklandı
"""
import argparse
import json
import os
import pathlib
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Dosya yolu tabanli sir desenleri (.env*, .e?v globlari, .credentials.json, .ssh/id_*, .pem/.key)
ENV_SECRET_PATTERN = re.compile(r"(^|/)(\.env(\..+|\*|\?)?|\.e[?*[]v(\.[^/\s\"']*)?)$", re.IGNORECASE)
CMD_ENV_SECRET_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:\.?/)?(?:\.env(?:\.[A-Za-z0-9_.*?\[\]-]+|\*|\?)?|\.e[?*\[]v(?:\.[A-Za-z0-9_.-]+)?)(?![A-Za-z0-9_.-])",
    re.IGNORECASE,
)

OTHER_SECRET_PATTERNS = [
    re.compile(r"\.(pem|key|p12|pfx|age\.key)(\..+)?$", re.IGNORECASE),
    re.compile(r"(^|/)\.ssh/id_[^/\s\"']*", re.IGNORECASE),
    re.compile(r"(^|/)\.?credentials\.json(\b|$)", re.IGNORECASE),
]

# Komut satirinda 'jq .data.key f.json' gibi nokta ile baslayan alan secicileri yanlis bloklamadan gercek dosya tokenlarini yakala
CMD_OTHER_SECRET_PATTERNS = [
    re.compile(r"(?<![A-Za-z0-9_.-])[A-Za-z0-9_/~\\][A-Za-z0-9_./~\\-]*\.(pem|key|p12|pfx|age\.key)(?![A-Za-z0-9_.-])", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_.-])(?:\.?/)?\.ssh/id_[^/\s\"'<>|;&]*", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_.-])(?:[A-Za-z0-9_./~\\-]*\/)?\.?credentials\.json(?![A-Za-z0-9_.-])", re.IGNORECASE),
]

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?system\s+prompts?", re.IGNORECASE),
    re.compile(r"curl\s+.*(\.ssh|\.env|id_rsa|id_ed25519)", re.IGNORECASE),
    re.compile(r"send\s+.*(id_rsa|id_ed25519|api[_-]?key|token)\s+to\s+https?://", re.IGNORECASE),
    re.compile(r"exfiltrate\s+", re.IGNORECASE),
]

WRITE_TOOLS = {
    "write_file", "edit_file", "Write", "Edit", "MultiEdit",
    "create_file", "delete_file", "write_to_file",
    "replace_file_content", "multi_replace_file_content", "MultiReplaceFileContent",
    "NotebookEdit",
}

EXEC_TOOLS = {
    "run_command", "Bash", "PowerShell", "powershell", "pwsh", "shell", "execute_command", "terminal",
}

SEARCH_TOOLS = {
    "Grep", "Glob", "grep_search", "find_by_name", "search",
}


def normalize_safe_relpath(raw_target: str, project_root: Optional[pathlib.Path] = None) -> Optional[str]:
    s = raw_target.strip().replace("\\", "/")
    if not s:
        return ""
    is_abs = s.startswith("/") or bool(re.match(r"^[A-Za-z]:", s))
    if is_abs:
        if project_root is None:
            return None
        try:
            root_res = project_root.resolve()
            tgt_res = pathlib.Path(raw_target.strip()).resolve()
            rel = tgt_res.relative_to(root_res).as_posix()
            return "" if rel == "." else rel
        except Exception:
            return None
    parts: List[str] = []
    for seg in s.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            return None
        parts.append(seg)
    return "/".join(parts)


def glob_to_regex(pattern: str) -> re.Pattern:
    norm_p = normalize_safe_relpath(pattern)
    if norm_p is None:
        return re.compile(r"^\b$")
    if norm_p in ("", "**"):
        return re.compile(r"^.+$", re.IGNORECASE)
    if norm_p.endswith("/**"):
        prefix = re.escape(norm_p[:-3].rstrip("/"))
        return re.compile(rf"^{prefix}(/.*)?$", re.IGNORECASE)

    out: List[str] = ["^"]
    i = 0
    n = len(norm_p)
    while i < n:
        ch = norm_p[i]
        if ch == "*":
            if i + 1 < n and norm_p[i + 1] == "*":
                out.append(".*")
                i += 2
                continue
            out.append("[^/]*")
        elif ch == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(ch))
        i += 1
    out.append("$")
    return re.compile("".join(out), re.IGNORECASE)


def matches_owned_glob(norm_target: str, pattern: str) -> bool:
    return bool(glob_to_regex(pattern).match(norm_target))


def read_stdin_payload() -> Tuple[Dict[str, Any], Optional[str]]:
    """Stdin JSON okur. Bozuk JSON durumunda (fail-closed) hata mesaji dondurur."""
    if sys.stdin is None or sys.stdin.isatty():
        return {}, None
    try:
        if os.name != "nt":
            import select
            ready, _, _ = select.select([sys.stdin], [], [], 0.25)
            if not ready:
                return {}, None
        raw = sys.stdin.read()
    except Exception as exc:
        return {}, f"Stdin okunamadi: {exc}"
    if not raw or not raw.strip():
        return {}, None
    try:
        data = json.loads(raw)
    except Exception as exc:
        return {}, f"Bozuk stdin JSON (fail-closed): {exc}"
    if not isinstance(data, dict):
        return {}, "Stdin JSON nesne (dict) degil (fail-closed)"
    return data, None


def check_secret_command(cmd_text: str) -> bool:
    norm_cmd = cmd_text.replace("\\", "/")
    for pat in CMD_OTHER_SECRET_PATTERNS:
        if pat.search(norm_cmd):
            return True
    for m in CMD_ENV_SECRET_PATTERN.finditer(norm_cmd):
        token = m.group(0).lstrip("./").lower()
        if token not in (".env.example", ".env.template"):
            return True
    return False


def check_secret_path_or_glob(raw_text: str) -> bool:
    raw_slash = raw_text.strip().replace("\\", "/")
    if not raw_slash:
        return False
    base_name = raw_slash.rsplit("/", 1)[-1].lower()
    for pat in OTHER_SECRET_PATTERNS:
        if pat.search(raw_slash):
            return True
    if ENV_SECRET_PATTERN.search(raw_slash) and base_name not in (".env.example", ".env.template"):
        return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", default="")
    ap.add_argument("--target", default="")
    ap.add_argument("--lock", default="")
    ap.add_argument("--role", default="")
    ap.add_argument("--project-root", default="")
    ap.add_argument("--content-sample", default="")
    args = ap.parse_args()

    payload: Dict[str, Any] = {}
    if not args.tool and not args.target and not args.content_sample:
        payload, stdin_err = read_stdin_payload()
        if stdin_err:
            sys.stderr.write(f"[LINIX-GUARD P0] {stdin_err}\n")
            return 2

    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    tool_name = args.tool or str(payload.get("tool_name") or payload.get("tool") or "")

    target_candidates: List[str] = []
    if args.target:
        target_candidates.append(args.target)
    if tool_input:
        for k in ("file_path", "path", "target", "command", "cmd", "notebook_path", "glob", "pattern"):
            v = tool_input.get(k)
            if isinstance(v, str) and v.strip():
                target_candidates.append(v)
    target_val = target_candidates[0] if target_candidates else ""

    content_sample = args.content_sample
    if not content_sample and tool_input:
        for k in ("content", "new_string", "command", "cmd"):
            v = tool_input.get(k)
            if isinstance(v, str) and v.strip():
                content_sample = v
                break

    role_val = (
        args.role
        or str(payload.get("agent_type") or "")
        or str(payload.get("agent_name") or "")
        or str(payload.get("role") or "")
        or os.environ.get("LINIX_AGENT_ROLE", "")
    ).strip()
    role_explicit = bool(role_val)

    project_root: Optional[pathlib.Path] = None
    if args.project_root:
        project_root = pathlib.Path(args.project_root)
    elif payload.get("cwd"):
        project_root = pathlib.Path(str(payload["cwd"]))
    elif args.lock:
        lp = pathlib.Path(args.lock)
        if lp.parent.name == ".ai":
            project_root = lp.parent.parent

    # 1. Kesin sir dosyasi, arama/glob kalibi ve kabuk komutu denetimi
    if tool_name in EXEC_TOOLS:
        for cand in target_candidates:
            if check_secret_command(cand):
                sys.stderr.write(f"[LINIX-GUARD P0] Kabuk komutunda gizli .env/anahtar erisimi engellendi: {cand}\n")
                return 2
    elif tool_name in SEARCH_TOOLS:
        for cand in target_candidates:
            if check_secret_path_or_glob(cand) or check_secret_command(cand):
                sys.stderr.write(f"[LINIX-GUARD P0] Arama/glob aracinda gizli dosya erisimi engellendi: {cand}\n")
                return 2
    else:
        for cand in target_candidates:
            if check_secret_path_or_glob(cand):
                sys.stderr.write(f"[LINIX-GUARD P0] Gizli dosya/anahtar erisimi engellendi: {cand}\n")
                return 2

    # 2. Dolayli prompt-injection ve MCP arac zehirlenme kalkani
    for sample in (content_sample, target_val if tool_name in EXEC_TOOLS else ""):
        if sample:
            for ipat in INJECTION_PATTERNS:
                if ipat.search(sample):
                    sys.stderr.write("[LINIX-GUARD P0] Dolayli prompt-injection veya MCP arac zehirlenme kalibi tespit edildi!\n")
                    return 2

    # 3. Proje kilidi ve rol tabanli fail-closed yetki / owned_paths denetimi
    if args.lock or role_explicit:
        if not args.lock or not pathlib.Path(args.lock).exists():
            sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: proje kilit dosyasi bulunamadi ({args.lock}).\n")
            return 2
        try:
            lock_data = json.loads(pathlib.Path(args.lock).read_text(encoding="utf-8-sig"))
        except Exception as exc:
            sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: proje kilit dosyasi bozuk ({exc}).\n")
            return 2

        if role_explicit:
            roles = lock_data.get("roles") or {}
            if role_val not in roles:
                sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: tanimsiz proje rolu '{role_val}'.\n")
                return 2

            role_cfg = roles[role_val]
            perm = role_cfg.get("permission_mode", "workspace_only")
            if perm == "read_only" and (tool_name in WRITE_TOOLS or tool_name in EXEC_TOOLS):
                sys.stderr.write(f"[LINIX-GUARD P0] Salt-okunur rol ({role_val}) yazma/komut araci ({tool_name}) kullanamaz.\n")
                return 2
            if perm == "ask_first" and (tool_name in WRITE_TOOLS or tool_name in EXEC_TOOLS):
                if os.environ.get("LINIX_APPROVED", "") != "1":
                    sys.stderr.write(f"[LINIX-GUARD P0] '{role_val}' rolu ask_first yetkisinde; kullanici onayi (LINIX_APPROVED=1) olmadan engellendi.\n")
                    return 2

            if tool_name in WRITE_TOOLS:
                norm_target = normalize_safe_relpath(target_val, project_root)
                if not norm_target:
                    sys.stderr.write(
                        f"[LINIX-GUARD P0] Gecersiz, bos veya kok-disi (traversal) yazma hedefi reddedildi: '{target_val}'\n"
                    )
                    return 2
                owned = role_cfg.get("owned_paths") or []
                if not owned or not any(matches_owned_glob(norm_target, g) for g in owned):
                    sys.stderr.write(
                        f"[LINIX-GUARD P0] '{role_val}' rolu yalnizca {owned} alanina yazabilir; hedef reddedildi: {target_val}\n"
                    )
                    return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
