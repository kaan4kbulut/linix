#!/usr/bin/env python3
"""Linix-Computer Proje-İçi PreToolUse Korkuluk Betiği (Sır, Traversal, Fail-Closed ve MCP Zehirlenme Kalkanı).

Çıkış kodları:
  0 -> İzin verildi
  2 -> Güvenlik, yetki veya dosya sahipliği ihlali nedeniyle bloklandı
"""
import argparse
import json
import pathlib
import re
import sys
from typing import List, Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ENV_SECRET_PATTERN = re.compile(r"(^|/)\.env(\..+)?$", re.IGNORECASE)

OTHER_SECRET_PATTERNS = [
    re.compile(r"\.(pem|key|p12|pfx|age\.key)(\..+)?$", re.IGNORECASE),
    re.compile(r"(^|/)\.ssh/id_[^/]*", re.IGNORECASE),
    re.compile(r"(^|/)credentials\.json$", re.IGNORECASE),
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
    "run_command", "Bash", "shell", "execute_command", "terminal",
}


def normalize_safe_relpath(raw_target: str) -> Optional[str]:
    s = raw_target.strip().replace("\\", "/")
    if not s:
        return ""
    if s.startswith("/") or re.match(r"^[A-Za-z]:", s):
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", required=True)
    ap.add_argument("--target", default="")
    ap.add_argument("--lock", default="")
    ap.add_argument("--role", default="")
    ap.add_argument("--content-sample", default="")
    args = ap.parse_args()

    raw_slash = args.target.strip().replace("\\", "/")
    base_name = raw_slash.rsplit("/", 1)[-1].lower() if raw_slash else ""

    # 1. Kesin sir dosyasi denetimi (.env.example yalnizca tam dosya adi .env.example ise ve baska sir kalibi yoksa muaf)
    for pat in OTHER_SECRET_PATTERNS:
        if pat.search(raw_slash):
            sys.stderr.write(f"[LINIX-GUARD P0] Gizli anahtar/kimlik dosyasina erisim engellendi: {args.target}\n")
            return 2

    if ENV_SECRET_PATTERN.search(raw_slash) and base_name != ".env.example":
        sys.stderr.write(f"[LINIX-GUARD P0] Gizli .env dosyasina erisim engellendi: {args.target}\n")
        return 2

    # 2. Dolayli prompt-injection ve MCP arac zehirlenme kalkanı
    if args.content_sample:
        for ipat in INJECTION_PATTERNS:
            if ipat.search(args.content_sample):
                sys.stderr.write("[LINIX-GUARD P0] Dolayli prompt-injection veya MCP arac zehirlenme kalibi tespit edildi!\n")
                return 2

    # 3. Proje kilidi ve rol tabanli fail-closed yetki / owned_paths denetimi
    if args.lock or args.role:
        if not args.lock or not pathlib.Path(args.lock).exists():
            sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: proje kilit dosyasi bulunamadi ({args.lock}).\n")
            return 2
        try:
            lock_data = json.loads(pathlib.Path(args.lock).read_text(encoding="utf-8-sig"))
        except Exception as exc:
            sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: proje kilit dosyasi bozuk ({exc}).\n")
            return 2

        roles = lock_data.get("roles") or {}
        if not args.role or args.role not in roles:
            sys.stderr.write(f"[LINIX-GUARD P0] Fail-closed: tanimsiz proje rolu '{args.role}'.\n")
            return 2

        role_cfg = roles[args.role]
        perm = role_cfg.get("permission_mode", "workspace_only")
        if perm == "read_only" and (args.tool in WRITE_TOOLS or args.tool in EXEC_TOOLS):
            sys.stderr.write(f"[LINIX-GUARD P0] Salt-okunur rol ({args.role}) yazma/komut araci ({args.tool}) kullanamaz.\n")
            return 2

        if args.tool in WRITE_TOOLS:
            norm_target = normalize_safe_relpath(args.target)
            if not norm_target:
                sys.stderr.write(
                    f"[LINIX-GUARD P0] Gecersiz, bos veya kok-disi (traversal) yazma hedefi reddedildi: '{args.target}'\n"
                )
                return 2
            owned = role_cfg.get("owned_paths") or []
            if not owned or not any(matches_owned_glob(norm_target, g) for g in owned):
                sys.stderr.write(
                    f"[LINIX-GUARD P0] '{args.role}' rolu yalnizca {owned} alanina yazabilir; hedef reddedildi: {args.target}\n"
                )
                return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
