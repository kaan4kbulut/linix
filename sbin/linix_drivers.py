#!/usr/bin/env python3
"""Linix-Computer v3.1 — Stdlib-only AI CLI ve Yerel Model Surucu Adaptor Katmani.

Desteklenen suruculer: claude, codex, opencode, ollama, mock.
Yalnizca Python 3.10+ standart kutuphanesi kullanilir.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
import pathlib
import re
import shutil
import subprocess
import time
from typing import Any
import urllib.error
import urllib.request

VALID_EFFORTS = {"low", "medium", "high", "xhigh", "max"}
CLAUDE_MODEL_ALIASES = ("opus", "sonnet", "haiku")
CLI_DRIVERS = ("claude", "codex", "opencode", "ollama")
OLLAMA_GENERATE_URL = "http://127.0.0.1:11434/api/generate"

RATE_LIMIT_RE = re.compile(
    r"429|rate[ _-]?limit|quota[ _-]?exceeded|too many requests"
    r"|resource_exhausted|usage limit|overloaded",
    re.IGNORECASE,
)


@dataclass
class DriverResult:
    """Bir surucu calistirmasinin normalize edilmis sonucu."""

    ok: bool
    exit_code: int
    stdout: str
    stderr: str
    rate_limited: bool
    driver: str
    model: str
    effort: str
    duration_sec: float


def detect_drivers() -> dict[str, str | None]:
    """Kurulu AI CLI surucu yollarini ve yerlesik mock surucusunu dondurur."""
    found: dict[str, str | None] = {name: shutil.which(name) for name in CLI_DRIVERS}
    found["mock"] = "builtin"
    return found


def _normalize_effort(effort: str) -> str:
    val = (effort or "medium").strip().lower()
    if val == "minimal":
        return "low"
    return val if val in VALID_EFFORTS else "medium"


def _map_claude_model(model: str) -> str:
    lowered = model.lower()
    for alias in CLAUDE_MODEL_ALIASES:
        if alias in lowered:
            return alias
    return model


def _clean_codex_model(model: str) -> str | None:
    cleaned = model.strip()
    if not cleaned:
        return None
    if cleaned.lower().startswith("openai/"):
        cleaned = cleaned[len("openai/") :]
    if not cleaned or "/" in cleaned:
        return None
    return cleaned


def _decode_bytes(data: bytes | str | None) -> str:
    if data is None:
        return ""
    if isinstance(data, str):
        return data
    return data.decode("utf-8", errors="replace")


def _is_rate_limited(exit_code: int, stdout: str, stderr: str) -> bool:
    if exit_code == 0:
        return False
    return bool(RATE_LIMIT_RE.search(f"{stdout}\n{stderr}"))


def _run_subprocess(
    cmd: list[str],
    prompt: str,
    cwd: pathlib.Path,
    env: dict[str, str],
    timeout_sec: int,
    driver: str,
    model: str,
    effort: str,
    started: float,
) -> DriverResult:
    resolved = shutil.which(cmd[0])
    exec_cmd = [resolved, *cmd[1:]] if resolved else cmd
    try:
        proc = subprocess.run(
            exec_cmd,
            input=prompt.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(cwd),
            env=env,
            timeout=timeout_sec,
            check=False,
        )
    except FileNotFoundError:
        return DriverResult(
            ok=False,
            exit_code=127,
            stdout="",
            stderr=f"Surucu calistirilabilir dosyasi bulunamadi: {cmd[0]}",
            rate_limited=False,
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )
    except subprocess.TimeoutExpired as exc:
        out = _decode_bytes(exc.stdout)
        err = _decode_bytes(exc.stderr)
        msg = f"Surucu zaman asimina ugradi ({timeout_sec}s): {driver}"
        stderr = f"{err}\n{msg}".strip() if err else msg
        return DriverResult(
            ok=False,
            exit_code=124,
            stdout=out,
            stderr=stderr,
            rate_limited=_is_rate_limited(124, out, stderr),
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )

    out = _decode_bytes(proc.stdout)
    err = _decode_bytes(proc.stderr)
    rc = proc.returncode
    return DriverResult(
        ok=rc == 0,
        exit_code=rc,
        stdout=out,
        stderr=err,
        rate_limited=_is_rate_limited(rc, out, err),
        driver=driver,
        model=model,
        effort=effort,
        duration_sec=time.monotonic() - started,
    )


def _run_ollama_http(
    model_name: str,
    prompt: str,
    timeout_sec: int,
    driver: str,
    model: str,
    effort: str,
    started: float,
) -> DriverResult:
    payload = json.dumps(
        {"model": model_name, "prompt": prompt, "stream": False}
    ).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_GENERATE_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = _decode_bytes(resp.read())
            data = json.loads(body) if body else {}
            out = str(data.get("response", ""))
            return DriverResult(
                ok=True,
                exit_code=0,
                stdout=out,
                stderr="",
                rate_limited=False,
                driver=driver,
                model=model,
                effort=effort,
                duration_sec=time.monotonic() - started,
            )
    except urllib.error.HTTPError as exc:
        err_body = _decode_bytes(exc.read())
        err = f"HTTP {exc.code}: {err_body}".strip()
        return DriverResult(
            ok=False,
            exit_code=exc.code,
            stdout="",
            stderr=err,
            rate_limited=_is_rate_limited(exc.code, "", err),
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        err = f"Ollama HTTP hatasi: {exc}"
        return DriverResult(
            ok=False,
            exit_code=1,
            stdout="",
            stderr=err,
            rate_limited=_is_rate_limited(1, "", err),
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )


def _load_mock_scenario(raw: str) -> dict[str, Any]:
    stripped = raw.strip()
    if stripped.startswith("{"):
        parsed = json.loads(stripped)
    else:
        parsed = json.loads(pathlib.Path(stripped).read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("LINIX_MOCK_SCENARIO bir JSON nesnesi olmali")
    return parsed


def _run_mock(
    prompt: str,
    cwd: pathlib.Path,
    model: str,
    effort: str,
    read_only: bool,
    env: dict[str, str],
    driver: str,
    started: float,
) -> DriverResult:
    raw_scenario = env.get("LINIX_MOCK_SCENARIO", "").strip()
    if not raw_scenario:
        out = f"[MOCK OK] prompt_len={len(prompt)} effort={effort} read_only={read_only}"
        return DriverResult(
            ok=True,
            exit_code=0,
            stdout=out,
            stderr="",
            rate_limited=False,
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )

    try:
        scenario = _load_mock_scenario(raw_scenario)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return DriverResult(
            ok=False,
            exit_code=2,
            stdout="",
            stderr=f"Gecersiz LINIX_MOCK_SCENARIO: {exc}",
            rate_limited=False,
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )

    try:
        attempt = max(1, int(env.get("LINIX_ATTEMPT", "1")))
    except ValueError:
        attempt = 1

    attempts = scenario.get("attempts")
    if isinstance(attempts, list) and attempts:
        idx = min(attempt - 1, len(attempts) - 1)
        cfg = attempts[idx]
        if not isinstance(cfg, dict):
            return DriverResult(
                ok=False,
                exit_code=2,
                stdout="",
                stderr="Mock attempt girdisi bir JSON nesnesi olmali",
                rate_limited=False,
                driver=driver,
                model=model,
                effort=effort,
                duration_sec=time.monotonic() - started,
            )
    else:
        cfg = scenario

    rl_drivers = cfg.get("rate_limit_drivers", scenario.get("rate_limit_drivers"))
    driver_matches_rl = rl_drivers is None or (
        isinstance(rl_drivers, list) and driver in rl_drivers
    )
    if bool(cfg.get("rate_limited")) and driver_matches_rl:
        out = str(cfg.get("stdout", ""))
        err = str(cfg.get("stderr") or "429 rate limit exceeded")
        return DriverResult(
            ok=False,
            exit_code=429,
            stdout=out,
            stderr=err,
            rate_limited=True,
            driver=driver,
            model=model,
            effort=effort,
            duration_sec=time.monotonic() - started,
        )

    write_files = cfg.get("write_files")
    if isinstance(write_files, dict) and write_files:
        if read_only:
            return DriverResult(
                ok=False,
                exit_code=2,
                stdout="",
                stderr="Salt-okunur (read_only) modda dosya yazma engellendi",
                rate_limited=False,
                driver=driver,
                model=model,
                effort=effort,
                duration_sec=time.monotonic() - started,
            )
        cwd_resolved = cwd.resolve()
        for rel_path, content in write_files.items():
            target = (cwd_resolved / rel_path).resolve()
            if not target.is_relative_to(cwd_resolved):
                return DriverResult(
                    ok=False,
                    exit_code=2,
                    stdout="",
                    stderr=f"Guvenli olmayan dosya yolu reddedildi: {rel_path}",
                    rate_limited=False,
                    driver=driver,
                    model=model,
                    effort=effort,
                    duration_sec=time.monotonic() - started,
                )
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(str(content), encoding="utf-8")

    exit_code = int(cfg.get("exit_code", 0))
    out = str(cfg.get("stdout", ""))
    err = str(cfg.get("stderr", ""))
    if cfg.get("echo_prompt", scenario.get("echo_prompt", False)):
        out = f"{out}\n{prompt}" if out else prompt
    elif exit_code == 0 and "stdout" not in cfg:
        out = f"[MOCK OK] prompt_len={len(prompt)} effort={effort} read_only={read_only}"

    return DriverResult(
        ok=exit_code == 0,
        exit_code=exit_code,
        stdout=out,
        stderr=err,
        rate_limited=_is_rate_limited(exit_code, out, err),
        driver=driver,
        model=model,
        effort=effort,
        duration_sec=time.monotonic() - started,
    )


def run_driver(
    driver: str,
    prompt: str,
    cwd: pathlib.Path,
    model: str = "",
    effort: str = "medium",
    read_only: bool = False,
    timeout_sec: int = 300,
    extra_env: dict[str, str] | None = None,
) -> DriverResult:
    """Belirtilen AI surucusunu yonetilen bir alt surec veya yerlesik adaptor olarak calistirir."""
    started = time.monotonic()
    norm_driver = (driver or "").strip().lower()
    norm_effort = _normalize_effort(effort)
    work_dir = pathlib.Path(cwd)
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)

    if norm_driver == "mock":
        return _run_mock(prompt, work_dir, model, norm_effort, read_only, env, norm_driver, started)

    if norm_driver == "claude":
        cmd = ["claude", "-p", "--no-session-persistence"]
        if model.strip():
            cmd.extend(["--model", _map_claude_model(model.strip())])
        cmd.extend(["--effort", norm_effort])
        cmd.extend(["--permission-mode", "plan" if read_only else "acceptEdits"])
        return _run_subprocess(cmd, prompt, work_dir, env, timeout_sec, norm_driver, model, norm_effort, started)

    if norm_driver == "codex":
        sandbox = "read-only" if read_only else "workspace-write"
        cmd = [
            "codex",
            "exec",
            "-C",
            str(work_dir),
            "-s",
            sandbox,
            "-c",
            f'model_reasoning_effort="{norm_effort}"',
        ]
        codex_model = _clean_codex_model(model)
        if codex_model:
            cmd.extend(["-m", codex_model])
        cmd.append("-")
        return _run_subprocess(cmd, prompt, work_dir, env, timeout_sec, norm_driver, model, norm_effort, started)

    if norm_driver == "opencode":
        cmd = ["opencode", "run", "--variant", norm_effort]
        if model.strip():
            cmd.extend(["-m", model.strip()])
        return _run_subprocess(cmd, prompt, work_dir, env, timeout_sec, norm_driver, model, norm_effort, started)

    if norm_driver == "ollama":
        model_name = model.strip()
        if model_name.lower().startswith("ollama/"):
            model_name = model_name[len("ollama/") :]
        if not model_name:
            return DriverResult(
                ok=False,
                exit_code=2,
                stdout="",
                stderr="Ollama modeli belirtilmedi",
                rate_limited=False,
                driver=norm_driver,
                model=model,
                effort=norm_effort,
                duration_sec=time.monotonic() - started,
            )
        if shutil.which("ollama"):
            return _run_subprocess(
                ["ollama", "run", model_name],
                prompt,
                work_dir,
                env,
                timeout_sec,
                norm_driver,
                model,
                norm_effort,
                started,
            )
        return _run_ollama_http(model_name, prompt, timeout_sec, norm_driver, model, norm_effort, started)

    return DriverResult(
        ok=False,
        exit_code=2,
        stdout="",
        stderr=f"Bilinmeyen surucu: {driver}",
        rate_limited=False,
        driver=norm_driver,
        model=model,
        effort=norm_effort,
        duration_sec=time.monotonic() - started,
    )
