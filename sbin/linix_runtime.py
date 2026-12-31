#!/usr/bin/env python3
"""Linix-Computer — Çekirdek Çalışma Zamanı Motoru (linix_runtime.py).

Yapay zekâ modellerini Linix kuralları, iş ağacı izolasyonu (git worktree),
429 kota soğuma/devir (failover), 2-strike salınım kesici, zorunlu kapılar
ve kör denetçi (linix-reviewer) ile yönetilen alt süreçler olarak çalıştırır.
Python 3.10+ yalnızca standart kütüphane.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import os
import pathlib
import platform
import re
import subprocess
import sys
import time
import uuid
from typing import Any

SBIN_DIR = pathlib.Path(__file__).resolve().parent


def _load_sibling(module_name: str, filename: str) -> Any:
    path = SBIN_DIR / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Kardes modul yuklenemedi: {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


_mcp = _load_sibling("_linix_mcp_rt", "linix-mcp.py")
REPO_ROOT: pathlib.Path = _mcp.REPO_ROOT
read_linix_toml = _mcp.read_linix_toml
tool_project_studio = _mcp.tool_project_studio
tool_recommend_model = _mcp.tool_recommend_model

RUNS_DIR = REPO_ROOT / "var" / "run" / "runs"
WORKTREES_DIR = REPO_ROOT / "var" / "worktrees"
COOLDOWNS_FILE = REPO_ROOT / "var" / "run" / "quota-cooldowns.local.json"
TELEMETRY_FILE = REPO_ROOT / "var" / "run" / "telemetry.local.json"
LANGUAGE_MATRIX_FILE = REPO_ROOT / "usr" / "share" / "atlas" / "DIL_SECIM_MATRISI.md"
REVIEWER_SPEC_FILE = REPO_ROOT / "etc" / "agents" / "reviewer.md"
QUOTA_POLICY_FILE = REPO_ROOT / "etc" / "accounts" / "quota-policy.toml"

VALID_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
VALID_EFFORTS = ("minimal", "low", "medium", "high", "xhigh", "max")
DEFAULT_DRIVER_ORDER = ("claude", "codex", "opencode", "ollama")

PROVIDER_TO_DRIVER = {
    "anthropic": "claude",
    "openai": "codex",
    "opencode": "opencode",
    "ollama": "ollama",
    "ollama_local": "ollama",
}
DRIVER_TO_PROVIDER = {
    "claude": "anthropic",
    "codex": "openai",
    "opencode": "opencode",
    "ollama": "ollama_local",
}

LOG_FILE_MAP = {
    "manifest": "manifest.json",
    "prompt": "prompt.txt",
    "diff": "diff.patch",
    "gates": "gates.json",
    "transcript": "transcript.log",
    "review": "review.md",
}

COMMAND_MAP_SHORTCUTS = ("linix map", "linix h", "linix help", "linix ?")

COMMAND_MAP: tuple[dict[str, Any], ...] = (
    {
        "title": "CEKIRDEK MOTOR & AJAN KOSUMU",
        "commands": (
            ("linix run \"<gorev>\" [--driver ...] [--review]", "Yonetilen AI gorev kosumu (worktree, kapi, failover, kor denetim)"),
            ("linix ps [--json]", "Son cekirdek kosumlarini ve kapi durumlarini listeler"),
            ("linix logs <run_id> [--file ...]", "Kosum kaydi (transcript|prompt|diff|gates|manifest|review)"),
            ("linix review <run_id>", "Kayitli diff.patch uzerinde bagimsiz kor denetci calistirir"),
        ),
    },
    {
        "title": "SISTEM ACILISI, SAGLIK & TELEMETRI",
        "commands": (
            ("linix  /  linix boot [--json]", "Bilgisayar acilis ekrani (canli durum + suruculer + komut haritasi)"),
            ("linix map  /  linix h  /  linix ?", "Komut haritasi kisayolu (--json destekli)"),
            ("linix status", "Aktif nesil, olcek profili, 27 modul, hafiza ve Git ozeti"),
            ("linix telemetry", "Canli saat/tarih, cihaz kimligi, CPU/RAM/Disk/GPU (/proc)"),
            ("linix doctor", "Donanim, OS, AI suruculeri ve arac zinciri hazirlik denetimi"),
            ("linix check", "Anti-Sprawl, 10 yasa, 27 modul, skills-lock, SHA-256 ve gitleaks"),
        ),
    },
    {
        "title": "NESIL & SISTEM DERLEME (NIXOS-TARZI)",
        "commands": (
            ("linix build [--preset <ad>]", "Yeni atomik nesil (gen-NNNN) ve 15 ajan surucusu derler"),
            ("linix switch [--preset <ad>] [--global]", "Yeni nesil derler ve etkinlestirir (--dry-run onizleme)"),
            ("linix rollback", "Atomik olarak bir onceki saglam nesle geri doner"),
            ("linix upgrade [--offline] [--global]", "GitHub cekme + migrate + radar-audit + switch"),
            ("linix migrate", "Surum sema gecislerini (sbin/migrations/) idempotent uygular"),
        ),
    },
    {
        "title": "MODEL, HESAP & KOTA YONETIMI",
        "commands": (
            ("linix models [list|sync|recommend|set]", "Model/efor yonlendirme ve benchmark senkronizasyonu"),
            ("linix accounts", "Sifir-sir AI CLI, ortam anahtari (Var/Yok) ve oturum kesfi"),
            ("linix login <saglayici>", "Saglayicinin resmi OAuth/CLI oturum acma akisini baslatir"),
            ("linix quota [status|hit|reset]", "Yerel token muhasebesi, 429 soguma sayaci ve selale"),
        ),
    },
    {
        "title": "PROJE STUDYOSU, SURU & OTOMASYON",
        "commands": (
            ("linix project [list|init|audit|build|capture]", "/projects/ agaci, owned_paths denetimi ve .ai/ derleyici"),
            ("linix swarm [topologies|init|status|post|close]", "Karatahta (BOARD.md) + worktree cok-ajanli suru orkestratoru"),
            ("linix automation [list|run]", "Rutin bakim ve hibrit denetimli gorev dalgasi"),
            ("linix mount [<ad> <yol> <profil>]", "mnt/projects.toml proje baglamalari (Windows/PS1)"),
        ),
    },
    {
        "title": "MAKINE & DOTFILES UZLASTIRMA",
        "commands": (
            ("linix plan", "Kaynak kod (apps.toml + catalog.toml) ile canli makine farki"),
            ("linix apply [--target ...] [--yes]", "Fark raporundaki eksikleri onayli olarak kurar (Windows/PS1)"),
            ("linix capture", "Canli makinedeki yeni kardes repolari tarayip onerir"),
            ("linix dotfiles [plan]", "etc/dotfiles/ gelistirici sablonlari fark raporu"),
        ),
    },
    {
        "title": "HAFIZA, AR-GE, RADAR & SENKRONIZASYON",
        "commands": (
            ("linix learn \"<baslik>\" \"<not>\"", "var/memory/lessons.md kalici muhendislik dersi ekler"),
            ("linix experiment \"<hip>\" \"<GECTI|RED>\" \"<kanit>\"", "var/memory/experiments.md deney kaydi ekler"),
            ("linix radar \"<tek>\" \"<halka>\" \"<ozet>\"", "Teknoloji radarina tarihli kesif ekler"),
            ("linix radar-audit [--strict]", "Radar TOML semasi, 180 gun vade ve 27/27 kapsam denetimi"),
            ("linix sync [--message \"...\"] [--no-push]", "check + gitleaks sonrasi commit ve GitHub yedegi"),
        ),
    },
)

MODULE_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("70-sec-verification-redblue", ("güvenlik", "guvenlik", "security", "secret", "sır", "gitleaks", "redteam", "pentest", "tla+", "kani")),
    ("62-ai-agent-harness-swarm", ("ajan", "agent", "swarm", "mcp", "hook", "harness", "koşum", "orchestrat")),
    ("61-ai-context-rag-memory", ("rag", "embedding", "vektör", "fts5", "sqlite-vec", "bellek", "memory", "codemap")),
    ("60-ai-foundation-training-inference", ("pytorch", "llm", "inference", "çıkarım", "training", "rlvr", "lora")),
    ("63-ai-evals-obs-guardrails", ("eval", "promptfoo", "guardrail", "injection", "otel")),
    ("31-client-ui-craft", ("ui", "ux", "react", "tailwind", "arayüz", "bileşen", "tauri", "gpui", "slint", "frontend", "web")),
    ("64-creative-visual-design", ("tasarım", "tasarim", "design", "svg", "ikon", "logo", "pbr", "estetik")),
    ("20-os-kernel-baremetal", ("kernel", "çekirdek", "cekirdek", "uefi", "limine", "ebpf", "bare-metal", "scheduler")),
    ("21-sys-platform-native", ("rust", "win32", "windows-rs", "bwrap", "landlock", "systemd", "io_uring", "ipc", "cli", "tui", "ratatui", "native")),
    ("30-dist-software-data", ("api", "backend", "postgres", "sqlite", "crdt", "iroh", "servis", "veritaban", "go ", "golang")),
    ("50-cloud-sre-netops", ("docker", "kubernetes", "k8s", "cilium", "bgp", "tailscale", "terraform", "opentofu", "gitops", "restic")),
    ("40-game-engine-netcode", ("oyun", "game", "ecs", "shader", "vulkan", "dx12", "netcode", "rollback", "bevy")),
    ("10-hw-silicon-rtl", ("rtl", "fpga", "systemverilog", "chisel", "verilator", "gdsii")),
    ("11-hw-embedded-ecad", ("pcb", "kicad", "ngspice", "embassy", "firmware", "mcu", "esp32", "stm32")),
    ("12-mcad-fea-robotics", ("cad", "build123d", "freecad", "fea", "mujoco", "ros2", "robot")),
    ("13-iot-physical-edge", ("mqtt", "zigbee", "matter", "esphome", "modbus", "canbus", "home assistant")),
    ("32-media-mobile-field", ("android", "adb", "kotlin", "swift", "webrtc", "livekit", "ffmpeg")),
    ("65-voice-audio-music", ("ses", "audio", "tts", "whisper", "müzik", "music", "duplex")),
    ("66-video-motion-world", ("video", "remotion", "manim", "blender", "obs", "vfx")),
    ("67-computer-browser-workspace", ("playwright", "cdp", "browser", "tarayıcı", "tarayici")),
    ("71-re-binary-modding", ("reverse", "binary", "pe ", "elf", "imhex", "bepinex", "ue4ss")),
    ("81-science-math-analytics", ("sympy", "scipy", "numpy", "duckdb", "polars", "z3", "or-tools", "analiz", "matematik")),
    ("82-knowledge-publishing-edu", ("readme", "doküman", "dokuman", "typst", "latex", "pandoc", "obsidian", "kitap", "müfredat")),
    ("83-quant-finance-legal", ("beancount", "muhasebe", "backtest", "stripe", "kvkk", "gdpr", "zkp", "kripto")),
    ("80-product-finops-gov", ("finops", "lisans", "maliyet", "wbs", "bütçe", "yol haritası")),
    ("01-research-radar", ("araştır", "arastir", "research", "radar", "benchmark", "kıyas")),
    ("00-core-orchestrator", ("mimari", "architect", "sözleşme", "sozlesme", "adr", "plan")),
)

COMPACT_L0_RULES = """\
## L0 Cekirdek Kurallari (Linix-Computer)
- Yasa 00 (Dil & Tek Dogruluk): Aksi istenmedikce Turkce yanit ver; tek dogruluk kaynagi ilkesine uy.
- Yasa 02 (Kapsam Disiplini): Yalnizca istenen gorevi yap; kapsam disi ozellik veya refactoring uydurma.
- Yasa 05 (FHS & Sifir-Cop): Kok dizine sahipsiz/gecici dosya birakma; yalnizca izinli yollara yaz.
- Yasa 10 (Guvenlik & Sifir-Sir): API anahtari, token, parola, ozel IP asla koda girmez; .env* dosyalarina dokunma.
- Yasa 20 (Dogruluk): Surum/API/benchmark uydurma; sayisal hesabi deterministik araclarla dogrula.
- Yasa 25 (5-Eksenli Derinlik): Kenar durumlari, guvenlik, performans butcesi ve bagimsiz dogrulamayi gozet.
- Yasa 30 (Minimal Kod & Kalite): Once sozlesme ve Red->Green TDD. Test hilesi yasak.
  - Rule of Three (Ucler Kurali): Tek kullanimlik soyutlama, gereksiz yardimci ve savunmaci ic kopya yasak.
  - Diff-Trim: Teslim oncesi gorev disi her satiri buda; atomik gorev sinirlarina uy.
  - Build vs Reuse: Mevcut acik kaynak/standart kutuphane cozumunu yeniden yazma.
  - Yalnizca dosya:satir kanitli [P0] bulgusu engeller.
- Yasa 35/40/45 (Telemetri/Bellek/Kota): Canli telemetriyi esas al; is agaci ve kota soguma kurallarina uy."""


def _load_drivers() -> Any:
    return _load_sibling("_linix_drivers_rt", "linix_drivers.py")


def _load_gates() -> Any:
    return _load_sibling("_linix_gates_rt", "linix_gates.py")


def _now_iso() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _generate_run_id() -> str:
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{stamp}-{uuid.uuid4().hex[:6]}"


def _write_json_atomic(path: pathlib.Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _run_git(cwd: pathlib.Path, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _git_head(cwd: pathlib.Path) -> str:
    try:
        res = _run_git(cwd, ["rev-parse", "--short", "HEAD"])
        if res.returncode == 0:
            return res.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def _git_toplevel(cwd: pathlib.Path) -> pathlib.Path | None:
    if not cwd.exists():
        return None
    try:
        res = _run_git(cwd, ["rev-parse", "--show-toplevel"])
        if res.returncode == 0 and res.stdout.strip():
            return pathlib.Path(res.stdout.strip()).resolve()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def _provider_key(driver: str) -> str:
    key = driver.strip().lower()
    return DRIVER_TO_PROVIDER.get(key, key)


def _read_active_cooldowns(now_epoch: float | None = None) -> dict[str, dict[str, Any]]:
    ref_now = time.time() if now_epoch is None else now_epoch
    if not COOLDOWNS_FILE.exists():
        return {}
    try:
        raw = json.loads(COOLDOWNS_FILE.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    source = raw.get("cooldowns", raw) if isinstance(raw, dict) else {}
    if not isinstance(source, dict):
        return {}
    active: dict[str, dict[str, Any]] = {}
    for prov, entry in source.items():
        if not isinstance(entry, dict):
            continue
        until_ep = entry.get("until_epoch")
        if isinstance(until_ep, (int, float)) and float(until_ep) > ref_now:
            active[str(prov).lower()] = entry
    return active


def _record_cooldown(driver: str, reason: str, run_id: str) -> float:
    qpol = read_linix_toml(QUOTA_POLICY_FILE)
    mins = int((qpol.get("protection") or {}).get("default_cooldown_minutes_on_429", 60))
    now_ep = time.time()
    until_ep = round(now_ep + max(1, mins) * 60, 2)
    prov = _provider_key(driver)

    existing: dict[str, Any] = {}
    if COOLDOWNS_FILE.exists():
        try:
            loaded = json.loads(COOLDOWNS_FILE.read_text(encoding="utf-8-sig"))
            if isinstance(loaded, dict):
                existing = dict(loaded.get("cooldowns") or {})
        except (OSError, json.JSONDecodeError):
            existing = {}

    existing[prov] = {
        "provider": prov,
        "driver": driver,
        "until_epoch": until_ep,
        "reason": reason[:300],
        "run_id": run_id,
        "updated_at": _now_iso(),
    }
    _write_json_atomic(COOLDOWNS_FILE, {"cooldowns": existing})
    return until_ep


def _select_modules(task: str, explicit_modules: list[str], role_module: str) -> list[str]:
    selected: list[str] = []
    for cand in [*explicit_modules, *([role_module] if role_module else [])]:
        m = cand.strip()
        if m and m not in selected and (REPO_ROOT / "modules" / m / "SKILL.md").exists():
            selected.append(m)
        if len(selected) >= 2:
            return selected

    low = task.lower()
    for mod_id, keywords in MODULE_KEYWORDS:
        if mod_id in selected:
            continue
        if any(kw in low for kw in keywords):
            if (REPO_ROOT / "modules" / mod_id / "SKILL.md").exists():
                selected.append(mod_id)
                if len(selected) >= 2:
                    break
    return selected[:2]


def _extract_language_matrix_excerpt() -> str:
    if not LANGUAGE_MATRIX_FILE.exists():
        return (
            "## Dil Secim Matrisi (4 Cekirdek Dil)\n"
            "- Rust (2024) | TypeScript (strict) | Go | Python (tipli)"
        )
    text = LANGUAGE_MATRIX_FILE.read_text(encoding="utf-8-sig", errors="replace")
    marker = "## 2."
    excerpt = text.split(marker, 1)[0].strip()
    if len(excerpt) > 2200:
        excerpt = excerpt[:2200].rstrip() + "\n..."
    return excerpt


def _format_telemetry_block(workdir: pathlib.Path) -> str:
    head = _git_head(workdir) or "yok"
    if TELEMETRY_FILE.exists():
        try:
            tel = json.loads(TELEMETRY_FILE.read_text(encoding="utf-8-sig"))
            clock = tel.get("clock") or {}
            host = tel.get("host") or {}
            res = tel.get("resources") or {}
            return (
                "## Canli Telemetri\n"
                f"- Zaman: {clock.get('iso_local') or _now_iso()}\n"
                f"- Sistem: {host.get('os_version') or platform.platform()} ({host.get('arch') or platform.machine()})\n"
                f"- Donanim: {res.get('cpu_model', 'bilinmiyor')} | RAM Bos: {res.get('ram_free_gb', '?')}/{res.get('ram_total_gb', '?')} GB | Disk Bos: {res.get('disk_free_gb', '?')} GB\n"
                f"- Calisma Dizini: {workdir}\n"
                f"- Git HEAD: {head}"
            )
        except (OSError, json.JSONDecodeError):
            pass
    return (
        "## Canli Telemetri\n"
        f"- Zaman: {_now_iso()}\n"
        f"- Sistem: {platform.platform()} ({platform.machine()})\n"
        f"- Calisma Dizini: {workdir}\n"
        f"- Git HEAD: {head}"
    )


def _load_project_contract(project_id: str, role_name: str) -> dict[str, Any]:
    if not project_id:
        return {}
    studio = tool_project_studio({"project_id": project_id})
    if not studio.get("found"):
        return {"found": False, "project_id": project_id, "error": studio.get("error", "")}
    roles = studio.get("roles") or {}
    role_cfg: dict[str, Any] = {}
    chosen_role = role_name
    if role_name and role_name in roles:
        role_cfg = dict(roles[role_name])
    elif not role_name and len(roles) == 1:
        chosen_role = next(iter(roles.keys()))
        role_cfg = dict(roles[chosen_role])
    elif not role_name and roles:
        # Yazma izni olan ilk rolu sec
        for rname, rcfg in roles.items():
            if rcfg.get("permission_mode") == "workspace_only":
                chosen_role = rname
                role_cfg = dict(rcfg)
                break
        if not role_cfg:
            chosen_role = next(iter(roles.keys()))
            role_cfg = dict(roles[chosen_role])

    proj_cfg = studio.get("project") or {}
    gates = list(role_cfg.get("verification_gates") or proj_cfg.get("verification_gates") or [])
    owned = list(role_cfg.get("owned_paths") or [])
    return {
        "found": True,
        "project_id": studio.get("project_id", project_id),
        "dossier_path": studio.get("dossier_path", ""),
        "role": chosen_role,
        "base_module": str(role_cfg.get("base_module", "")),
        "permission_mode": str(role_cfg.get("permission_mode", "workspace_only")),
        "owned_paths": owned,
        "verification_gates": gates,
        "mission": str(role_cfg.get("mission", "")),
    }


def _build_boot_prompt(
    task: str,
    workdir: pathlib.Path,
    modules: list[str],
    contract: dict[str, Any],
    verify_cmds: list[str],
    feedback_prompt: str = "",
) -> str:
    sections = [
        "# Linix-Computer Yonetilen Ajan Oturumu",
        _format_telemetry_block(workdir),
        COMPACT_L0_RULES,
    ]

    for mod_id in modules[:2]:
        skill_path = REPO_ROOT / "modules" / mod_id / "SKILL.md"
        if skill_path.exists():
            content = skill_path.read_text(encoding="utf-8-sig", errors="replace").strip()
            if len(content) > 4000:
                content = content[:4000].rstrip() + "\n... [kisaltildi]"
            sections.append(f"## Secili Modul Becerisi: {mod_id} (SKILL.md)\n{content}")

    sections.append(_extract_language_matrix_excerpt())

    if contract.get("found"):
        owned_str = ", ".join(contract.get("owned_paths") or []) or "(kisit belirtilmedi)"
        gates_list = verify_cmds or contract.get("verification_gates") or []
        gates_str = " ; ".join(gates_list) if gates_list else "(otomatik kapilar)"
        sections.append(
            "## Proje ve Rol Sozlesmesi\n"
            f"- Proje: {contract['project_id']} ({contract.get('dossier_path', '')})\n"
            f"- Rol: {contract.get('role', '-')}\n"
            f"- Yetki Modu: {contract.get('permission_mode', 'workspace_only')}\n"
            f"- Sahiplik Yollari (owned_paths): {owned_str}\n"
            f"- Dogrulama Kapilari (verification_gates): {gates_str}\n"
            + (f"- Gorev Tanimi: {contract['mission']}\n" if contract.get("mission") else "")
        )
    elif verify_cmds:
        sections.append(
            "## Dogrulama Kapilari\n" + "\n".join(f"- `{cmd}`" for cmd in verify_cmds)
        )

    sections.append(f"## Gorev\n{task.strip()}")

    if feedback_prompt.strip():
        sections.append(
            "## Onceki Deneme Kapi Geri Bildirimi (Duzeltilmesi Zorunlu)\n"
            f"{feedback_prompt.strip()}"
        )

    return "\n\n".join(sections).strip() + "\n"


def _resolve_driver_chain(
    requested_driver: str,
    recommended_model: str,
    fallback_drivers_raw: str,
    installed: dict[str, str | None],
) -> list[str]:
    env_chain = os.environ.get("LINIX_DRIVER_CHAIN", "").strip()
    if env_chain:
        return [d.strip().lower() for d in env_chain.split(",") if d.strip()]

    fallbacks = [d.strip().lower() for d in fallback_drivers_raw.split(",") if d.strip()]
    mock_failovers = [
        d.strip().lower()
        for d in os.environ.get("LINIX_MOCK_FAILOVER_DRIVERS", "").split(",")
        if d.strip()
    ]

    if requested_driver != "auto":
        chain = [requested_driver]
        for extra in [*fallbacks, *(mock_failovers if requested_driver == "mock" else [])]:
            if extra not in chain:
                chain.append(extra)
        return chain

    rec_prov = recommended_model.split("/", 1)[0].strip().lower() if "/" in recommended_model else ""
    preferred = PROVIDER_TO_DRIVER.get(rec_prov, "")
    ordered: list[str] = []
    for cand in [preferred, *DEFAULT_DRIVER_ORDER, *fallbacks]:
        if cand and cand not in ordered:
            ordered.append(cand)

    cooldowns = _read_active_cooldowns()
    available = [d for d in ordered if installed.get(d)]
    not_cooled = [d for d in available if _provider_key(d) not in cooldowns]
    return not_cooled or available


def _capture_diff(workdir: pathlib.Path, base_ref: str) -> str:
    if _git_toplevel(workdir) is None:
        return ""
    parts: list[str] = []
    ref = base_ref or "HEAD"
    try:
        diff_res = _run_git(workdir, ["diff", ref])
        if diff_res.returncode != 0:
            diff_res = _run_git(workdir, ["diff"])
        if diff_res.stdout.strip():
            parts.append(diff_res.stdout.rstrip())
    except (OSError, subprocess.SubprocessError):
        pass

    try:
        untracked_res = _run_git(workdir, ["ls-files", "--others", "--exclude-standard"])
        if untracked_res.returncode == 0:
            for rel in sorted(ln.strip() for ln in untracked_res.stdout.splitlines() if ln.strip()):
                fp = workdir / rel
                parts.append(f"=== YENI DOSYA (UNTRACKED): {rel} ===")
                try:
                    raw = fp.read_bytes()
                    if b"\x00" in raw[:4096]:
                        parts.append("[ikili dosya icerigi gizlendi]")
                    else:
                        txt = raw[:20000].decode("utf-8", errors="replace")
                        parts.append(txt.rstrip())
                        if len(raw) > 20000:
                            parts.append("... [dosya ozeti kisaltildi]")
                except OSError as exc:
                    parts.append(f"[okunamadi: {exc}]")
    except (OSError, subprocess.SubprocessError):
        pass

    return ("\n\n".join(parts) + "\n") if parts else ""


def _resolve_safe_run_dir(run_id: str) -> pathlib.Path | None:
    if not VALID_RUN_ID_RE.match(run_id) or ".." in run_id:
        return None
    runs_resolved = RUNS_DIR.resolve()
    cand = (runs_resolved / run_id).resolve()
    if cand.parent != runs_resolved:
        return None
    return cand


def _setup_worktree(target_dir: pathlib.Path, run_id: str, no_worktree: bool) -> tuple[pathlib.Path, str, str]:
    git_root = _git_toplevel(target_dir)
    if no_worktree or git_root is None:
        base_commit = ""
        if git_root is not None:
            try:
                res = _run_git(target_dir, ["rev-parse", "HEAD"])
                if res.returncode == 0:
                    base_commit = res.stdout.strip()
            except (OSError, subprocess.SubprocessError):
                pass
        return target_dir, base_commit, ""

    # Ilk commit yoksa worktree acilamaz; dogrudan hedef dizinde calis
    head_res = _run_git(git_root, ["rev-parse", "HEAD"])
    if head_res.returncode != 0 or not head_res.stdout.strip():
        return target_dir, "", ""
    base_commit = head_res.stdout.strip()

    WORKTREES_DIR.mkdir(parents=True, exist_ok=True)
    wt_path = WORKTREES_DIR / f"run-{run_id}"
    branch = f"wt/run-{run_id}"
    # GUVENLIK: Asla -B kullanma; yalnizca -b ile yeni dal olustur
    wt_res = _run_git(git_root, ["worktree", "add", "-b", branch, str(wt_path), base_commit], timeout=60)
    if wt_res.returncode != 0:
        raise RuntimeError(f"git worktree olusturulamadi: {wt_res.stderr.strip() or wt_res.stdout.strip()}")

    try:
        rel = target_dir.resolve().relative_to(git_root)
        workdir = (wt_path / rel).resolve()
    except ValueError:
        workdir = wt_path.resolve()
    return workdir, base_commit, branch


def _build_blind_review_prompt(manifest: dict[str, Any], diff_text: str, contract: dict[str, Any]) -> str:
    spec_text = (
        REVIEWER_SPEC_FILE.read_text(encoding="utf-8-sig", errors="replace").strip()
        if REVIEWER_SPEC_FILE.exists()
        else "# Linix Kor Denetci (linix-reviewer)\nSalt-okunur olarak yalnizca diff uzerinden [P0]/[P1] denetimi yap."
    )
    owned = ", ".join(contract.get("owned_paths") or []) or "(belirtilmedi)"
    changed = ", ".join(manifest.get("changed_files") or []) or "(yok)"
    return (
        f"{spec_text}\n\n"
        "## Denetim Girdisi (Kor Baglam — Uretici Sohbet Gecmisi Gizlendi)\n"
        f"- Run ID: {manifest.get('run_id', '')}\n"
        f"- Gorev: {manifest.get('task', '')}\n"
        f"- Proje / Rol: {manifest.get('project_id') or '-'} / {manifest.get('role') or '-'}\n"
        f"- Sahiplik Yollari (owned_paths): {owned}\n"
        f"- Degisen Dosyalar: {changed}\n"
        f"- Kapi Durumu: {'GECTI' if manifest.get('gates_passed') else 'KALDI'}\n\n"
        "## git diff Ciktisi\n"
        f"{diff_text.strip() or '(diff bos)'}\n\n"
        "Yalnizca yukaridaki kanitlara gore [P0] ve [P1] bulgularini `dosya:satir` ile ozetle; bulgu yoksa kisa onay ver.\n"
    )


def _execute_blind_review(
    run_dir: pathlib.Path,
    manifest: dict[str, Any],
    driver: str,
    model: str,
    effort: str,
    timeout_sec: int,
) -> dict[str, Any]:
    drivers = _load_drivers()
    diff_path = run_dir / "diff.patch"
    diff_text = diff_path.read_text(encoding="utf-8", errors="replace") if diff_path.exists() else ""
    contract = _load_project_contract(str(manifest.get("project_id") or ""), str(manifest.get("role") or ""))
    review_prompt = _build_blind_review_prompt(manifest, diff_text, contract)

    workdir = pathlib.Path(str(manifest.get("workdir") or REPO_ROOT))
    if not workdir.exists():
        workdir = REPO_ROOT

    res = drivers.run_driver(
        driver=driver,
        prompt=review_prompt,
        cwd=workdir,
        model=model,
        effort=effort or "high",
        read_only=True,
        timeout_sec=timeout_sec,
        extra_env={"LINIX_ROLE": "reviewer", "LINIX_RUN_ID": str(manifest.get("run_id", ""))},
    )
    body = res.stdout.strip() or res.stderr.strip() or "(denetci cikti uretmedi)"
    (run_dir / "review.md").write_text(body + "\n", encoding="utf-8")

    has_p0 = bool(re.search(r"\[P0\]", body)) and not bool(
        re.search(r"(?:0\s*\[P0\]|\[P0\]\s*(?:bulgu\s*)?yok)", body, re.IGNORECASE)
    )
    review_result = {
        "status": "ok" if res.ok else "error",
        "driver": res.driver,
        "model": res.model,
        "effort": res.effort,
        "exit_code": res.exit_code,
        "has_p0": has_p0,
        "file": "review.md",
        "reviewed_at": _now_iso(),
    }
    manifest["review_result"] = review_result
    _write_json_atomic(run_dir / "manifest.json", manifest)
    return review_result


def cmd_run(args: argparse.Namespace) -> int:
    drivers = _load_drivers()
    gates_mod = _load_gates()

    run_id = _generate_run_id()
    started_at = _now_iso()
    run_dir = RUNS_DIR / run_id

    target_dir = pathlib.Path(args.target_dir).resolve() if args.target_dir else pathlib.Path.cwd().resolve()
    if not target_dir.exists():
        sys.stderr.write(f"Hedef dizin bulunamadi: {target_dir}\n")
        return 1

    contract = _load_project_contract(args.project or "", args.role or "")
    if args.project and not contract.get("found"):
        sys.stderr.write(f"Proje bulunamadi: {args.project}\n")
        return 1

    explicit_modules = list(args.module or [])
    modules = _select_modules(args.task, explicit_modules, str(contract.get("base_module", "")))
    primary_module = modules[0] if modules else ""

    rec: dict[str, Any] = {}
    if not args.model or not args.effort:
        rec = tool_recommend_model({"task": args.task, "module_id": primary_module, "mode": "interactive"})
    model = args.model or str(rec.get("recommended_model") or "")
    effort = args.effort or str(rec.get("effort") or "medium")

    installed = drivers.detect_drivers()
    driver_chain = _resolve_driver_chain(args.driver, model, args.fallback_drivers or "", installed)
    if not driver_chain:
        sys.stderr.write("Kullanilabilir ve soguma disi AI surucusu bulunamadi (claude/codex/opencode/ollama).\n")
        return 1

    try:
        workdir, base_commit, wt_branch = _setup_worktree(target_dir, run_id, args.no_worktree)
    except RuntimeError as exc:
        sys.stderr.write(f"{exc}\n")
        return 1

    run_dir.mkdir(parents=True, exist_ok=True)

    verify_cmds = list(args.verify or [])
    if not verify_cmds and contract.get("verification_gates"):
        verify_cmds = list(contract["verification_gates"])
    owned_paths = list(contract.get("owned_paths") or []) if contract.get("found") else []

    max_retries = max(0, int(args.max_retries))
    max_gate_attempts = 1 + max_retries

    transcript_lines: list[str] = [
        f"=== LINIX RUNTIME RUN {run_id} ===",
        f"started_at={started_at} target_dir={target_dir} workdir={workdir} base_commit={base_commit or '-'}",
        f"driver_chain={','.join(driver_chain)} model={model or '-'} effort={effort} modules={','.join(modules) or '-'}",
    ]
    fallback_events: list[dict[str, Any]] = []
    driver_idx = 0
    active_driver = driver_chain[0]
    status = "failed_oscillation_breaker"
    gates_passed = False
    last_gate_report: dict[str, Any] = {"passed": False, "checks": [], "changed_files": [], "net_lines": 0, "feedback_prompt": ""}
    feedback_prompt = ""
    final_prompt = ""
    final_diff = ""
    gate_attempt = 0
    failover_steps = 0
    mock_attempt_offset = 0
    max_failovers = len(driver_chain) + 2

    while gate_attempt < max_gate_attempts:
        gate_attempt_num = gate_attempt + 1
        final_prompt = _build_boot_prompt(
            task=args.task,
            workdir=workdir,
            modules=modules,
            contract=contract,
            verify_cmds=verify_cmds,
            feedback_prompt=feedback_prompt,
        )
        (run_dir / "prompt.txt").write_text(final_prompt, encoding="utf-8")

        active_driver = driver_chain[driver_idx]
        env_attempt = gate_attempt_num + (mock_attempt_offset if active_driver == "mock" else 0)
        env = {
            "LINIX_ATTEMPT": str(env_attempt),
            "LINIX_RUN_ID": run_id,
            "LINIX_DRIVER": active_driver,
            "LINIX_FAILOVER_INDEX": str(failover_steps),
        }
        transcript_lines.append(
            f"\n--- DENEME {gate_attempt_num}/{max_gate_attempts} | driver={active_driver} model={model or '-'} effort={effort} ---"
        )
        dres = drivers.run_driver(
            driver=active_driver,
            prompt=final_prompt,
            cwd=workdir,
            model=model,
            effort=effort,
            read_only=(contract.get("permission_mode") == "read_only"),
            timeout_sec=int(args.timeout),
            extra_env=env,
        )
        transcript_lines.append(
            f"exit_code={dres.exit_code} ok={dres.ok} rate_limited={dres.rate_limited} duration_sec={dres.duration_sec:.2f}"
        )
        if dres.stdout.strip():
            transcript_lines.append(f"[STDOUT]\n{dres.stdout.rstrip()}")
        if dres.stderr.strip():
            transcript_lines.append(f"[STDERR]\n{dres.stderr.rstrip()}")

        if dres.rate_limited:
            reason = (dres.stderr or dres.stdout or "429 rate limit exceeded").strip()
            until_ep = _record_cooldown(active_driver, reason, run_id)
            next_idx = driver_idx + 1
            next_driver = driver_chain[next_idx] if next_idx < len(driver_chain) else ""
            fallback_events.append(
                {
                    "attempt": gate_attempt_num,
                    "from_driver": active_driver,
                    "to_driver": next_driver or None,
                    "provider": _provider_key(active_driver),
                    "reason": reason[:200],
                    "cooldown_until_epoch": until_ep,
                    "timestamp": _now_iso(),
                }
            )
            transcript_lines.append(
                f"[429 FAILOVER] {active_driver} sogumaya alindi (until_epoch={until_ep}); siradaki={next_driver or 'YOK'}"
            )
            if next_driver and failover_steps < max_failovers:
                if next_driver == active_driver == "mock":
                    mock_attempt_offset += 1
                driver_idx = next_idx
                failover_steps += 1
                continue
            status = "failed_rate_limit"
            gate_attempt = gate_attempt_num
            break

        gate_attempt = gate_attempt_num
        final_diff = _capture_diff(workdir, base_commit)

        if not dres.ok:
            feedback_prompt = (
                f"Surucu ({active_driver}) hata ile sonlandi (exit_code={dres.exit_code}): "
                f"{(dres.stderr or dres.stdout or 'bilinmeyen hata')[:600]}"
            )
            status = "failed_driver" if gate_attempt >= max_gate_attempts else status
            continue

        report = gates_mod.evaluate_gates(
            repo_root=REPO_ROOT,
            workdir=workdir,
            base_ref=base_commit or "HEAD",
            owned_paths=owned_paths or None,
            verification_cmds=verify_cmds or None,
            max_files=args.max_files,
            max_net_lines=args.max_net_lines,
            require_gitleaks=bool(args.require_gitleaks),
            timeout_sec=min(int(args.timeout), 180),
        )
        last_gate_report = report.to_dict()
        gates_passed = bool(report.passed)
        transcript_lines.append(
            f"[GATES] passed={gates_passed} changed_files={len(report.changed_files)} net_lines={report.net_lines}"
        )
        for chk in report.checks:
            mark = "GECTI" if chk.passed else f"KALDI({chk.severity})"
            transcript_lines.append(f"  - {chk.name}: {mark} | {chk.detail}")

        if gates_passed:
            status = "passed"
            break
        feedback_prompt = report.feedback_prompt
        status = "failed_oscillation_breaker"

    (run_dir / "diff.patch").write_text(final_diff, encoding="utf-8")
    (run_dir / "gates.json").write_text(json.dumps(last_gate_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (run_dir / "transcript.log").write_text("\n".join(transcript_lines) + "\n", encoding="utf-8")

    exit_code = 0 if status == "passed" else 2
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "status": status,
        "task": args.task,
        "project_id": contract.get("project_id", args.project or ""),
        "role": contract.get("role", args.role or ""),
        "driver": active_driver,
        "fallback_events": fallback_events,
        "model": model,
        "effort": effort,
        "modules": modules,
        "target_dir": str(target_dir),
        "workdir": str(workdir),
        "worktree_branch": wt_branch,
        "base_commit": base_commit,
        "attempts": gate_attempt,
        "max_retries": max_retries,
        "gates_passed": gates_passed,
        "changed_files": last_gate_report.get("changed_files", []),
        "net_lines": last_gate_report.get("net_lines", 0),
        "review_result": None,
        "exit_code": exit_code,
        "started_at": started_at,
        "finished_at": _now_iso(),
    }
    _write_json_atomic(run_dir / "manifest.json", manifest)

    if args.review and gates_passed:
        rev_driver = active_driver if bool(installed.get(active_driver)) or active_driver == "mock" else "auto"
        if rev_driver == "auto":
            rev_chain = _resolve_driver_chain("auto", model, "", installed)
            rev_driver = rev_chain[0] if rev_chain else active_driver
        _execute_blind_review(run_dir, manifest, rev_driver, model, "high", int(args.timeout))

    if args.json:
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    else:
        print(
            f"[LINIX RUN] {run_id} | durum={manifest['status']} | surucu={manifest['driver']} "
            f"| model={manifest['model']}#{manifest['effort']} | deneme={manifest['attempts']} "
            f"| kapi={'GECTI' if manifest['gates_passed'] else 'KALDI'}"
        )
        print(f"  Calisma dizini: {manifest['workdir']}")
        print(f"  Kayitlar: {run_dir}")
        if manifest["fallback_events"]:
            print(f"  429 Devir Sayisi: {len(manifest['fallback_events'])}")
        if manifest["review_result"]:
            rv = manifest["review_result"]
            print(f"  Kor Denetim: {rv['status']} | has_p0={rv['has_p0']} | {run_dir / 'review.md'}")
    return exit_code


def cmd_ps(args: argparse.Namespace) -> int:
    entries: list[dict[str, Any]] = []
    if RUNS_DIR.exists():
        for mf in RUNS_DIR.glob("*/manifest.json"):
            try:
                entries.append(json.loads(mf.read_text(encoding="utf-8-sig")))
            except (OSError, json.JSONDecodeError):
                continue
    entries.sort(key=lambda e: (str(e.get("started_at", "")), str(e.get("run_id", ""))), reverse=True)

    if args.json:
        print(json.dumps({"runs": entries}, ensure_ascii=False, indent=2))
        return 0

    header = f"{'RUN_ID':<22} | {'STATUS':<26} | {'DRIVER':<8} | {'MODEL#EFFORT':<30} | {'ATT':<3} | {'GATES':<5} | TASK"
    print(header)
    print("-" * len(header))
    for e in entries:
        me = f"{e.get('model') or '-'}#{e.get('effort') or '-'}"
        if len(me) > 30:
            me = me[:27] + "..."
        task_short = str(e.get("task") or "").replace("\n", " ")
        if len(task_short) > 48:
            task_short = task_short[:45] + "..."
        gates_txt = "PASS" if e.get("gates_passed") else "FAIL"
        print(
            f"{str(e.get('run_id', '')):<22} | {str(e.get('status', '')):<26} | "
            f"{str(e.get('driver', '')):<8} | {me:<30} | {str(e.get('attempts', 0)):<3} | "
            f"{gates_txt:<5} | {task_short}"
        )
    if not entries:
        print("(kayitli calistirma yok)")
    return 0


def cmd_logs(args: argparse.Namespace) -> int:
    run_dir = _resolve_safe_run_dir(args.run_id)
    if run_dir is None:
        sys.stderr.write(f"Gecersiz run_id (path traversal engellendi): {args.run_id}\n")
        return 1
    if not run_dir.exists():
        sys.stderr.write(f"Calistirma bulunamadi: {args.run_id}\n")
        return 1
    filename = LOG_FILE_MAP[args.file]
    target = run_dir / filename
    if not target.exists():
        sys.stderr.write(f"Kayit dosyasi bulunamadi: {filename} ({args.run_id})\n")
        return 1
    sys.stdout.write(target.read_text(encoding="utf-8", errors="replace"))
    return 0


def cmd_review(args: argparse.Namespace) -> int:
    run_dir = _resolve_safe_run_dir(args.run_id)
    if run_dir is None:
        sys.stderr.write(f"Gecersiz run_id (path traversal engellendi): {args.run_id}\n")
        return 1
    manifest_path = run_dir / "manifest.json"
    if not manifest_path.exists():
        sys.stderr.write(f"Calistirma manifesti bulunamadi: {args.run_id}\n")
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))

    drivers = _load_drivers()
    installed = drivers.detect_drivers()
    req_driver = args.driver or str(manifest.get("driver") or "auto")
    if req_driver == "auto":
        chain = _resolve_driver_chain("auto", str(manifest.get("model") or ""), "", installed)
        if not chain:
            sys.stderr.write("Denetim icin kullanilabilir surucu bulunamadi.\n")
            return 1
        driver = chain[0]
    else:
        driver = req_driver

    model = args.model or str(manifest.get("model") or "")
    effort = args.effort or "high"
    review_result = _execute_blind_review(run_dir, manifest, driver, model, effort, int(args.timeout))

    if args.json:
        print(json.dumps(review_result, ensure_ascii=False, indent=2))
    else:
        print(f"[LINIX REVIEW] {args.run_id} | durum={review_result['status']} | surucu={review_result['driver']} | has_p0={review_result['has_p0']}")
        print(f"  Rapor: {run_dir / 'review.md'}")
    return 0 if review_result["status"] == "ok" else 1


def _read_boot_snapshot() -> dict[str, Any]:
    version = "unknown"
    preset = "default"
    sys_toml = REPO_ROOT / "system.toml"
    if sys_toml.exists():
        try:
            sys_cfg = read_linix_toml(sys_toml)
            if isinstance(sys_cfg.get("version"), str):
                version = sys_cfg["version"]
            elif isinstance(sys_cfg.get("system"), dict):
                version = str(sys_cfg["system"].get("version") or version)
                preset = str(sys_cfg["system"].get("preset") or preset)
            if isinstance(sys_cfg.get("profile"), dict) and sys_cfg["profile"].get("preset"):
                preset = str(sys_cfg["profile"]["preset"])
            elif isinstance(sys_cfg.get("preset"), str):
                preset = sys_cfg["preset"]
        except Exception:
            pass

    generation = "-"
    modules_count = 0
    current_json = REPO_ROOT / "var" / "generations" / "current.json"
    if current_json.exists():
        try:
            cur = json.loads(current_json.read_text(encoding="utf-8-sig"))
            generation = str(cur.get("current_generation") or cur.get("generation") or cur.get("id") or "-")
            if cur.get("preset"):
                preset = str(cur["preset"])
            if isinstance(cur.get("module_count"), int):
                modules_count = cur["module_count"]
            elif isinstance(cur.get("enabled_modules"), list):
                modules_count = len(cur["enabled_modules"])
            elif isinstance(cur.get("modules"), list):
                modules_count = len(cur["modules"])
        except Exception:
            pass

    agents_dir = REPO_ROOT / "etc" / "agents"
    agents_count = len(list(agents_dir.glob("*.md"))) if agents_dir.exists() else 0
    modules_dir = REPO_ROOT / "modules"
    skills_count = len(list(modules_dir.glob("*/SKILL.md"))) if modules_dir.exists() else 0
    if modules_count == 0:
        modules_count = skills_count

    runs_count = 0
    if RUNS_DIR.exists():
        runs_count = sum(1 for p in RUNS_DIR.iterdir() if p.is_dir() and (p / "manifest.json").exists())

    hostname = platform.node() or "local"
    os_label = f"{platform.system()} {platform.release()}".strip()
    ram_label = ""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if TELEMETRY_FILE.exists():
        try:
            tel = json.loads(TELEMETRY_FILE.read_text(encoding="utf-8-sig"))
            host_info = tel.get("host")
            if isinstance(host_info, dict):
                hostname = str(host_info.get("matched_profile") or hostname)
                os_label = str(host_info.get("os_version") or os_label)
            elif isinstance(host_info, str) and host_info.strip():
                hostname = host_info.strip()
            res_info = tel.get("resources")
            if isinstance(res_info, dict) and res_info.get("ram_total_gb"):
                ram_free = res_info.get("ram_free_gb")
                if ram_free is not None:
                    ram_label = f"{float(ram_free):.1f}/{float(res_info['ram_total_gb']):.1f} GB RAM bos"
                else:
                    ram_label = f"{float(res_info['ram_total_gb']):.1f} GB RAM"
        except Exception:
            pass

    drivers = _load_drivers().detect_drivers()
    driver_status = {
        name: bool(drivers.get(name))
        for name in DEFAULT_DRIVER_ORDER
    }

    return {
        "version": version,
        "generation": generation,
        "preset": preset,
        "hostname": hostname,
        "os": os_label,
        "ram": ram_label,
        "timestamp": timestamp,
        "agents_count": agents_count,
        "skills_count": skills_count,
        "modules_count": modules_count,
        "runs_count": runs_count,
        "drivers": driver_status,
    }


def _command_map_payload() -> dict[str, Any]:
    return {
        "shortcuts": list(COMMAND_MAP_SHORTCUTS),
        "groups": [
            {
                "title": grp["title"],
                "commands": [{"usage": usage, "summary": desc} for usage, desc in grp["commands"]],
            }
            for grp in COMMAND_MAP
        ],
    }


def _format_command_map(include_header: bool = True) -> str:
    width = 100
    lines: list[str] = []
    if include_header:
        lines.append("=" * width)
        lines.append("  LINIX-COMPUTER  //  KOMUT HARITASI")
        lines.append("=" * width)
    for grp in COMMAND_MAP:
        lines.append("")
        lines.append(f"[{grp['title']}]")
        lines.append("-" * width)
        for usage, desc in grp["commands"]:
            lines.append(f"  {usage:<49} {desc}")
    lines.append("")
    lines.append("-" * width)
    lines.append("KISAYOLLAR: linix (acilis) | linix map | linix h | linix help | linix ? | linix status")
    lines.append("=" * width)
    return "\n".join(lines)


def cmd_map(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps(_command_map_payload(), ensure_ascii=False, indent=2))
    else:
        print(_format_command_map(include_header=True))
    return 0


def cmd_boot(args: argparse.Namespace) -> int:
    snap = _read_boot_snapshot()
    if args.json:
        print(json.dumps({"boot": snap, "command_map": _command_map_payload()["groups"]}, ensure_ascii=False, indent=2))
        return 0

    width = 100
    sys_parts = [snap["hostname"], snap["os"]]
    if snap["ram"]:
        sys_parts.append(snap["ram"])
    sys_parts.append(snap["timestamp"])
    drivers_txt = "  ".join(
        f"{name}:{'OK' if ok else '--'}"
        for name, ok in snap["drivers"].items()
    )
    ver_tag = f"v{snap['version']}" if not str(snap["version"]).startswith("v") else str(snap["version"])
    lines = [
        "=" * width,
        f"  LINIX-COMPUTER {ver_tag}  //  AI-NATIVE DECLARATIVE OPERATING SYSTEM",
        "=" * width,
        f"  SISTEM     : {' | '.join(sys_parts)}",
        f"  CEKIRDEK   : {snap['generation']} | profil={snap['preset']} | {snap['agents_count']} cekirdek ajan | {snap['skills_count']} beceri",
        f"  SURUCULER  : {drivers_txt}",
        f"  KOSUMLAR   : {snap['runs_count']} kayitli calistirma (linix ps ile goruntule)",
        "-" * width,
        _format_command_map(include_header=False),
    ]
    print("\n".join(lines))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="linix", description="Linix-Computer Cekirdek Calisma Zamani Motoru")
    sub = parser.add_subparsers(dest="command", required=True)

    p_boot = sub.add_parser("boot", help="Bilgisayar acilis ekrani ve komut haritasi")
    p_boot.add_argument("--json", action="store_true", help="JSON cikti uret")
    p_boot.set_defaults(func=cmd_boot)

    p_map = sub.add_parser("map", help="Komut haritasini goster")
    p_map.add_argument("--json", action="store_true", help="JSON cikti uret")
    p_map.set_defaults(func=cmd_map)

    p_run = sub.add_parser("run", help="Yonetilen AI gorev calistirmasi baslat")
    p_run.add_argument("task", help="Calistirilacak gorev metni")
    p_run.add_argument("--project", default="", help="Proje kimligi (or. ornek-proje)")
    p_run.add_argument("--role", default="", help="team.toml icindeki rol adi")
    p_run.add_argument("--driver", choices=("auto", "claude", "codex", "opencode", "ollama", "mock"), default="auto")
    p_run.add_argument("--fallback-drivers", default="", help="429 devri icin virgulle ayrilmis yedek suruculer")
    p_run.add_argument("--model", default="", help="Model kimligi")
    p_run.add_argument("--effort", choices=("", *VALID_EFFORTS), default="", help="Akil yurutme eforu")
    p_run.add_argument("--module", action="append", default=[], help="Zorunlu yuklenecek modul kimligi (tekrarlanabilir)")
    p_run.add_argument("--target-dir", default="", help="Hedef depo/dizin")
    p_run.add_argument("--no-worktree", action="store_true", help="Git worktree izolasyonu acma")
    p_run.add_argument("--review", action="store_true", help="Kapi gecince kor linix-reviewer calistir")
    p_run.add_argument("--max-retries", type=int, default=2, help="Kapi basarisizliginda ek deneme sayisi")
    p_run.add_argument("--max-files", type=int, default=None, help="Atomik gorev dosya siniri")
    p_run.add_argument("--max-net-lines", type=int, default=None, help="Atomik gorev net satir siniri")
    gl_group = p_run.add_mutually_exclusive_group()
    gl_group.add_argument("--require-gitleaks", dest="require_gitleaks", action="store_true", default=True)
    gl_group.add_argument("--allow-no-gitleaks", dest="require_gitleaks", action="store_false")
    p_run.add_argument("--timeout", type=int, default=300, help="Surucu zaman asimi (saniye)")
    p_run.add_argument("--verify", action="append", default=[], help="Dogrulama komutu (tekrarlanabilir)")
    p_run.add_argument("--json", action="store_true", help="JSON cikti uret")
    p_run.set_defaults(func=cmd_run)

    p_ps = sub.add_parser("ps", help="Son calistirmalari listele")
    p_ps.add_argument("--json", action="store_true", help="JSON cikti uret")
    p_ps.set_defaults(func=cmd_ps)

    p_logs = sub.add_parser("logs", help="Calistirma kayitlarini goster")
    p_logs.add_argument("run_id", help="Calistirma kimligi")
    p_logs.add_argument("--file", choices=tuple(LOG_FILE_MAP.keys()), default="transcript")
    p_logs.set_defaults(func=cmd_logs)

    p_rev = sub.add_parser("review", help="Kayitli diff uzerinde kor linix-reviewer calistir")
    p_rev.add_argument("run_id", help="Calistirma kimligi")
    p_rev.add_argument("--driver", choices=("auto", "claude", "codex", "opencode", "ollama", "mock"), default="")
    p_rev.add_argument("--model", default="")
    p_rev.add_argument("--effort", choices=("", *VALID_EFFORTS), default="")
    p_rev.add_argument("--timeout", type=int, default=300)
    p_rev.add_argument("--json", action="store_true")
    p_rev.set_defaults(func=cmd_review)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
