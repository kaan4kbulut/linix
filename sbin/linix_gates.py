#!/usr/bin/env python3
"""Linix-Computer — Zorunlu calisma-sonrasi cekirdek kapi motoru (stdlib-only).

Gelistirici/ajan calistirmasi sonrasi dort zorunlu kapiyi denetler:
  1. owned_paths        : Degisen dosyalarin izinli glob sinirlari icinde kalmasi
  2. atomic_budget      : Atomik gorev dosya sayisi ve net satir butcesi
  3. secret_scan        : Gizli dosya yolu desenleri + fail-closed gitleaks taramasi
  4. verification_gates : Tanimli dogrulama komutlarinin basariyla gecmesi
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import importlib.util
import pathlib
import re
import shutil
import subprocess
from typing import Any

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]

DEFAULT_MAX_FILES = 5
DEFAULT_MAX_NET_LINES = 350
BINARY_PROBE_LIMIT = 1_048_576  # 1 MiB
OUTPUT_TRUNCATE_LIMIT = 800

# ext/hooks/pre-tool-guard.py ile birebir tutarli gizli dosya desenleri
ENV_SECRET_PATTERN = re.compile(
    r"(^|/)(\.env(\..+|\*|\?)?|\.e[?*[]v(\.[^/\s\"']*)?)$",
    re.IGNORECASE,
)
OTHER_SECRET_PATTERNS = (
    re.compile(r"\.(pem|key|p12|pfx|age\.key)(\..+)?$", re.IGNORECASE),
    re.compile(r"(^|/)\.ssh/id_[^/\s\"']*", re.IGNORECASE),
    re.compile(r"(^|/)\.?credentials\.json(\b|$)", re.IGNORECASE),
)
ENV_ALLOWED_NAMES = frozenset({".env.example", ".env.template"})


@dataclass
class GateCheck:
    name: str
    passed: bool
    severity: str  # "P0" veya "P1"
    detail: str


@dataclass
class GateReport:
    passed: bool
    checks: list[GateCheck]
    changed_files: list[str]
    net_lines: int
    feedback_prompt: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "checks": [asdict(c) for c in self.checks],
            "changed_files": list(self.changed_files),
            "net_lines": self.net_lines,
            "feedback_prompt": self.feedback_prompt,
        }


def _load_read_linix_toml():
    """sbin/linix-mcp.py icindeki read_linix_toml islevini guvenle yukler."""
    mcp_path = pathlib.Path(__file__).resolve().with_name("linix-mcp.py")
    if mcp_path.exists():
        try:
            spec = importlib.util.spec_from_file_location("_linix_mcp_toml", mcp_path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                fn = getattr(mod, "read_linix_toml", None)
                if callable(fn):
                    return fn
        except Exception:
            pass
    return None


def _read_gates_toml(path: pathlib.Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    reader = _load_read_linix_toml()
    if reader is not None:
        try:
            data = reader(path)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if tomllib is not None:
        try:
            with path.open("rb") as fh:
                data = tomllib.load(fh)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def normalize_safe_relpath(raw_target: str, project_root: pathlib.Path | None = None) -> str | None:
    """ext/hooks/pre-tool-guard.py ile tutarli guvenli goreli POSIX yol normalizasyonu."""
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
    parts: list[str] = []
    for seg in s.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            return None
        parts.append(seg)
    return "/".join(parts)


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    """ext/hooks/pre-tool-guard.py ile tutarli glob -> regex derleyici."""
    norm_p = normalize_safe_relpath(pattern)
    if norm_p is None:
        return re.compile(r"^\b$")
    if norm_p in ("", "**"):
        return re.compile(r"^.+$", re.IGNORECASE)
    if norm_p.endswith("/**"):
        prefix = re.escape(norm_p[:-3].rstrip("/"))
        return re.compile(rf"^{prefix}(/.*)?$", re.IGNORECASE)

    out: list[str] = ["^"]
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


def check_secret_path_or_glob(raw_text: str) -> bool:
    """ext/hooks/pre-tool-guard.py ile tutarli gizli dosya yolu denetimi."""
    raw_slash = raw_text.strip().replace("\\", "/")
    if not raw_slash:
        return False
    base_name = raw_slash.rsplit("/", 1)[-1].lower()
    for pat in OTHER_SECRET_PATTERNS:
        if pat.search(raw_slash):
            return True
    if ENV_SECRET_PATTERN.search(raw_slash) and base_name not in ENV_ALLOWED_NAMES:
        return True
    return False


def _truncate(text: str, limit: int = OUTPUT_TRUNCATE_LIMIT) -> str:
    clean = text.strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rstrip() + "... (kesildi)"


def _run_git(workdir: pathlib.Path, args: list[str], timeout_sec: int) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            ["git", "-C", str(workdir), "-c", "core.quotepath=false", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired):
        return None


def _normalize_git_path(line: str) -> str:
    s = line.strip().replace("\\", "/")
    while s.startswith("./"):
        s = s[2:]
    return s


def _count_untracked_lines(file_path: pathlib.Path) -> int:
    try:
        if not file_path.is_file():
            return 0
        with file_path.open("rb") as fh:
            data = fh.read(BINARY_PROBE_LIMIT)
        if not data or b"\x00" in data:
            return 0
        return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)
    except OSError:
        return 0


def _sum_numstat(output: str) -> int:
    total = 0
    for line in output.splitlines():
        parts = line.split("\t", 2)
        if len(parts) < 3:
            continue
        added_s, deleted_s = parts[0], parts[1]
        if added_s.isdigit():
            total += int(added_s)
        if deleted_s.isdigit():
            total += int(deleted_s)
    return total


def _collect_git_changes(
    workdir: pathlib.Path,
    base_ref: str,
    timeout_sec: int,
) -> tuple[list[str], int]:
    probe = _run_git(workdir, ["rev-parse", "--is-inside-work-tree"], timeout_sec)
    if probe is None or probe.returncode != 0 or probe.stdout.strip().lower() != "true":
        return [], 0

    ref_proc = _run_git(workdir, ["rev-parse", "--verify", "--quiet", base_ref], timeout_sec)
    ref_valid = ref_proc is not None and ref_proc.returncode == 0

    changed_set: set[str] = set()
    diff_cmds: list[list[str]] = []
    if ref_valid:
        diff_cmds.append(["diff", "--name-only", base_ref])
    else:
        diff_cmds.append(["diff", "--name-only"])
    diff_cmds.append(["diff", "--name-only", "--cached"])

    for cmd in diff_cmds:
        proc = _run_git(workdir, cmd, timeout_sec)
        if proc and proc.returncode == 0:
            for ln in proc.stdout.splitlines():
                norm = _normalize_git_path(ln)
                if norm:
                    changed_set.add(norm)

    untracked_files: list[str] = []
    ut_proc = _run_git(workdir, ["ls-files", "--others", "--exclude-standard"], timeout_sec)
    if ut_proc and ut_proc.returncode == 0:
        for ln in ut_proc.stdout.splitlines():
            norm = _normalize_git_path(ln)
            if norm:
                changed_set.add(norm)
                untracked_files.append(norm)

    net_lines = 0
    if ref_valid:
        ns_proc = _run_git(workdir, ["diff", "--numstat", base_ref], timeout_sec)
        if ns_proc and ns_proc.returncode == 0:
            net_lines += _sum_numstat(ns_proc.stdout)
    else:
        for cmd in (["diff", "--numstat", "--cached"], ["diff", "--numstat"]):
            ns_proc = _run_git(workdir, cmd, timeout_sec)
            if ns_proc and ns_proc.returncode == 0:
                net_lines += _sum_numstat(ns_proc.stdout)

    for rel in sorted(set(untracked_files)):
        net_lines += _count_untracked_lines(workdir / rel)

    return sorted(changed_set), net_lines


def _check_owned_paths(changed_files: list[str], owned_paths: list[str]) -> GateCheck:
    violations: list[str] = []
    for rel in changed_files:
        norm = normalize_safe_relpath(rel)
        if not norm or not any(matches_owned_glob(norm, pat) for pat in owned_paths):
            violations.append(rel)
    if violations:
        return GateCheck(
            name="owned_paths",
            passed=False,
            severity="P0",
            detail=f"Sahiplik disi dosyalar: {', '.join(violations)} (izinli: {owned_paths})",
        )
    return GateCheck(
        name="owned_paths",
        passed=True,
        severity="P0",
        detail=f"Degisen {len(changed_files)} dosya owned_paths siniri icinde.",
    )


def _check_atomic_budget(
    changed_files: list[str],
    net_lines: int,
    max_files: int,
    max_net_lines: int,
) -> GateCheck:
    issues: list[str] = []
    if len(changed_files) > max_files:
        issues.append(f"dosya sayisi {len(changed_files)} > limit {max_files}")
    if net_lines > max_net_lines:
        issues.append(f"net satir {net_lines} > limit {max_net_lines}")
    if issues:
        return GateCheck(
            name="atomic_budget",
            passed=False,
            severity="P0",
            detail="Atomik butce asildi: " + ", ".join(issues),
        )
    return GateCheck(
        name="atomic_budget",
        passed=True,
        severity="P0",
        detail=f"Butce uygun: {len(changed_files)}/{max_files} dosya, {net_lines}/{max_net_lines} satir.",
    )


def _check_secret_scan(
    repo_root: pathlib.Path,
    workdir: pathlib.Path,
    changed_files: list[str],
    require_gitleaks: bool,
    timeout_sec: int,
) -> GateCheck:
    secret_paths = [p for p in changed_files if check_secret_path_or_glob(p)]
    issues: list[str] = []
    if secret_paths:
        issues.append(f"Gizli dosya deseni tespit edildi: {', '.join(secret_paths)}")

    gitleaks_bin = shutil.which("gitleaks")
    if not gitleaks_bin:
        if require_gitleaks:
            detail = "Fail-closed: gitleaks kurulu degil"
            if issues:
                detail = "; ".join(issues + [detail])
            return GateCheck(name="secret_scan", passed=False, severity="P0", detail=detail)
        if issues:
            return GateCheck(name="secret_scan", passed=False, severity="P0", detail="; ".join(issues))
        return GateCheck(
            name="secret_scan",
            passed=True,
            severity="P0",
            detail="Yol bazli sir taramasi temiz (gitleaks kurulu degil, zorunlu tutulmadigi icin atlandi).",
        )

    cmd = [gitleaks_bin, "dir", str(workdir)]
    cfg_path = repo_root / ".gitleaks.toml"
    if cfg_path.exists():
        cmd.extend(["--config", str(cfg_path)])
    cmd.extend(["--redact", "--no-banner", "--log-level", "error"])

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
        if proc.returncode != 0:
            raw_err = "\n".join(x for x in (proc.stdout, proc.stderr) if x and x.strip())
            err_msg = _truncate(raw_err) or f"cikis kodu {proc.returncode}"
            issues.append(f"gitleaks bulgusu/hatasi: {err_msg}")
    except subprocess.TimeoutExpired:
        issues.append(f"gitleaks zaman asimina ugradi ({timeout_sec}s)")
    except OSError as exc:
        issues.append(f"gitleaks calistirilamadi: {exc}")

    if issues:
        return GateCheck(name="secret_scan", passed=False, severity="P0", detail="; ".join(issues))
    return GateCheck(name="secret_scan", passed=True, severity="P0", detail="Sir dosyasi ve gitleaks taramasi temiz.")


def _check_verification_gates(
    workdir: pathlib.Path,
    verification_cmds: list[str],
    timeout_sec: int,
) -> GateCheck:
    failures: list[str] = []
    for raw_cmd in verification_cmds:
        cmd = raw_cmd.strip()
        if not cmd:
            continue
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(workdir),
                shell=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
                check=False,
            )
            if proc.returncode != 0:
                combined = "\n".join(x for x in (proc.stdout, proc.stderr) if x and x.strip())
                detail = _truncate(combined) or "(cikti yok)"
                failures.append(f"`{cmd}` (exit {proc.returncode}): {detail}")
        except subprocess.TimeoutExpired as exc:
            out_s = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err_s = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            detail = _truncate("\n".join(x for x in (out_s, err_s) if x and x.strip()))
            msg = f"`{cmd}` zaman asimi ({timeout_sec}s)"
            if detail:
                msg += f": {detail}"
            failures.append(msg)
        except OSError as exc:
            failures.append(f"`{cmd}` calistirilamadi: {exc}")

    if failures:
        return GateCheck(
            name="verification_gates",
            passed=False,
            severity="P0",
            detail=" | ".join(failures),
        )
    return GateCheck(
        name="verification_gates",
        passed=True,
        severity="P0",
        detail=f"Tum dogrulama komutlari ({len(verification_cmds)}) basarili.",
    )


def _build_feedback_prompt(checks: list[GateCheck]) -> str:
    failed = [c for c in checks if not c.passed]
    if not failed:
        return ""
    lines = [
        "[KAPI BASARISIZ - YENIDEN DENEME GERIBILDIRIMI]",
        "Asagidaki zorunlu cekirdek kapilari basarisiz oldu. Yalnizca bu ihlalleri duzelt:",
    ]
    for chk in failed:
        lines.append(f"- [{chk.severity}] {chk.name}: {chk.detail}")
    lines.append(
        "Kurallar: owned_paths disina cikma, atomik butceyi asma, sir dosyasi/anahtar birakma ve dogrulama komutlarini gec."
    )
    return "\n".join(lines)


def evaluate_gates(
    repo_root: pathlib.Path,
    workdir: pathlib.Path,
    base_ref: str = "HEAD",
    owned_paths: list[str] | None = None,
    verification_cmds: list[str] | None = None,
    max_files: int | None = None,
    max_net_lines: int | None = None,
    require_gitleaks: bool = True,
    timeout_sec: int = 120,
) -> GateReport:
    """Calisma dizininde zorunlu cekirdek kapilarini degerlendirip GateReport dondurur."""
    repo_path = pathlib.Path(repo_root)
    work_path = pathlib.Path(workdir)

    gates_cfg = _read_gates_toml(repo_path / "etc" / "gates.toml")
    qg = gates_cfg.get("quality_gates") if isinstance(gates_cfg.get("quality_gates"), dict) else {}

    eff_max_files = max_files if max_files is not None else int(qg.get("max_atomic_task_files", DEFAULT_MAX_FILES))
    eff_max_net_lines = (
        max_net_lines if max_net_lines is not None else int(qg.get("max_atomic_task_net_lines", DEFAULT_MAX_NET_LINES))
    )

    changed_files, net_lines = _collect_git_changes(work_path, base_ref, timeout_sec)

    checks: list[GateCheck] = []
    if owned_paths:
        checks.append(_check_owned_paths(changed_files, owned_paths))

    checks.append(_check_atomic_budget(changed_files, net_lines, eff_max_files, eff_max_net_lines))
    checks.append(_check_secret_scan(repo_path, work_path, changed_files, require_gitleaks, timeout_sec))

    clean_cmds = [c for c in (verification_cmds or []) if isinstance(c, str) and c.strip()]
    if clean_cmds:
        checks.append(_check_verification_gates(work_path, clean_cmds, timeout_sec))

    overall_passed = all(c.passed for c in checks)
    return GateReport(
        passed=overall_passed,
        checks=checks,
        changed_files=changed_files,
        net_lines=net_lines,
        feedback_prompt=_build_feedback_prompt(checks),
    )
