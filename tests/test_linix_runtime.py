#!/usr/bin/env python3
"""Linix-Computer Cekirdek Calisma Zamani Motoru Deterministik Test Paketi.

Tamami tempfile.TemporaryDirectory() icinde izole olarak calisir.
Canli depoya ve gercek $HOME dizinine SIFIR bayt yazar; yalnizca Python 3.10+ stdlib kullanir.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PASSED = 0
FAILED = 0


def check(cond: bool, msg: str, detail: str = "") -> None:
    global PASSED, FAILED
    if cond:
        PASSED += 1
        print(f"  [GECTI] {msg}")
    else:
        FAILED += 1
        suffix = f" -> {detail[:400]}" if detail else ""
        print(f"  [HATA]  {msg}{suffix}")


def _copy_isolated_repo(dest: pathlib.Path) -> None:
    ignore_fn = shutil.ignore_patterns("__pycache__", "*.pyc", "*.tmp", "*.local.json", "*.local.toml")
    for rel in ("sbin", "etc", "modules", "usr/share/atlas", "projects"):
        src = REPO_ROOT / rel
        if src.exists():
            shutil.copytree(src, dest / rel, ignore=ignore_fn)
    gl_cfg = REPO_ROOT / ".gitleaks.toml"
    if gl_cfg.exists():
        shutil.copy2(gl_cfg, dest / ".gitleaks.toml")


def _init_git_repo(repo_dir: pathlib.Path) -> None:
    repo_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-C", str(repo_dir), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo_dir), "config", "user.name", "Linix Test"], check=True)
    subprocess.run(["git", "-C", str(repo_dir), "config", "user.email", "test@linix.local"], check=True)
    (repo_dir / "README.md").write_text("# Test Depo\n", encoding="utf-8")
    (repo_dir / "src").mkdir(exist_ok=True)
    (repo_dir / "src" / "main.py").write_text("print('baslangic')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo_dir), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo_dir), "commit", "-q", "-m", "ilk commit"], check=True)


def _create_test_project(iso_root: pathlib.Path, project_id: str, owned_paths: list[str]) -> None:
    proj_dir = iso_root / "projects" / "systems" / project_id
    proj_dir.mkdir(parents=True, exist_ok=True)
    owned_toml = ", ".join(f'"{p}"' for p in owned_paths)
    (proj_dir / "project.toml").write_text(
        f'[project]\nid = "{project_id}"\ntitle = "Test Projesi"\nstatus = "active"\n'
        f'verification_gates = []\n',
        encoding="utf-8",
    )
    (proj_dir / "team.toml").write_text(
        '[roles.builder]\n'
        'base_module = "21-sys-platform-native"\n'
        'permission_mode = "workspace_only"\n'
        f'owned_paths = [{owned_toml}]\n'
        'mission = "Izole test gorevi"\n',
        encoding="utf-8",
    )


def _run_runtime(
    iso_root: pathlib.Path,
    fake_home: pathlib.Path,
    args: list[str],
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["HOME"] = str(fake_home)
    env["USERPROFILE"] = str(fake_home)
    env.pop("LINIX_MOCK_SCENARIO", None)
    env.pop("LINIX_DRIVER_CHAIN", None)
    env.pop("LINIX_MOCK_FAILOVER_DRIVERS", None)
    if extra_env:
        env.update(extra_env)
    cmd = [sys.executable, str(iso_root / "sbin" / "linix_runtime.py"), *args]
    return subprocess.run(
        cmd,
        cwd=str(iso_root),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )


def _parse_json_stdout(proc: subprocess.CompletedProcess[str]) -> dict:
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {}


def main() -> int:
    print("=== LINIX-COMPUTER RUNTIME ENGINE TEST PAKETI ===")
    if sys.version_info < (3, 10):
        print(f"HATA: Python 3.10+ gerekli (bulunan: {sys.version})")
        return 1

    has_gitleaks = shutil.which("gitleaks") is not None
    gl_flag = "--require-gitleaks" if has_gitleaks else "--allow-no-gitleaks"

    with tempfile.TemporaryDirectory(prefix="linix_rt_test_") as td:
        td_path = pathlib.Path(td)
        iso_root = td_path / "linix_repo"
        fake_home = td_path / "fake_home"
        target_repo = td_path / "target_repo"
        fake_home.mkdir()

        _copy_isolated_repo(iso_root)
        _init_git_repo(target_repo)
        _create_test_project(iso_root, "rt-test", ["src/**"])

        # Test 1: Boot context injection
        print("\n[Test 1] Onyukleme baglami enjeksiyonu (telemetri, SKILL.md, 4 dil, Minimal Kod)")
        t1 = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "Guvenlik ve gitleaks sir taramasi incelemesi yap",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                gl_flag,
                "--json",
            ],
        )
        m1 = _parse_json_stdout(t1)
        run1_id = str(m1.get("run_id", ""))
        prompt1_p = iso_root / "var" / "run" / "runs" / run1_id / "prompt.txt"
        prompt1 = prompt1_p.read_text(encoding="utf-8") if prompt1_p.exists() else ""
        check(t1.returncode == 0 and m1.get("status") == "passed", "Test 1 temel mock kosumu basarili", t1.stderr)
        check("Canli Telemetri" in prompt1 and "Zaman:" in prompt1, "prompt.txt canli telemetri/zaman damgasi iceriyor")
        check("70-sec-verification-redblue" in prompt1 and "SKILL.md" in prompt1, "prompt.txt otomatik secilen SKILL.md iceriyor")
        check(
            all(lang in prompt1 for lang in ("Rust", "TypeScript", "Go", "Python")),
            "prompt.txt DIL_SECIM_MATRISI 4 cekirdek dili iceriyor",
        )
        check(
            "Minimal Kod" in prompt1 and "Diff-Trim" in prompt1 and "Rule of Three" in prompt1,
            "prompt.txt Minimal Kod / Rule of Three / Diff-Trim kurallarini iceriyor",
        )

        # Test 2: owned_paths ihlali yakalanir + retry dongusu feedback_prompt ile 2. denemede gecer
        print("\n[Test 2] owned_paths ihlali yakalama ve retry feedback_prompt aktarimi")
        sc2_owned = json.dumps({"attempts": [{"write_files": {"outside.txt": "ihlal\n"}}]})
        t2a = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "owned_paths ihlal testi",
                "--project",
                "rt-test",
                "--role",
                "builder",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-retries",
                "1",
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc2_owned},
        )
        m2a = _parse_json_stdout(t2a)
        run2a_id = str(m2a.get("run_id", ""))
        gates2a_p = iso_root / "var" / "run" / "runs" / run2a_id / "gates.json"
        gates2a = json.loads(gates2a_p.read_text(encoding="utf-8")) if gates2a_p.exists() else {}
        owned_chk = next((c for c in gates2a.get("checks", []) if c.get("name") == "owned_paths"), {})
        prompt2a_p = iso_root / "var" / "run" / "runs" / run2a_id / "prompt.txt"
        prompt2a = prompt2a_p.read_text(encoding="utf-8") if prompt2a_p.exists() else ""
        check(
            t2a.returncode == 2 and owned_chk.get("passed") is False and "outside.txt" in str(owned_chk.get("detail", "")),
            "owned_paths kapisi outside.txt ihlalini P0 olarak yakaladi",
            json.dumps(owned_chk, ensure_ascii=False),
        )
        check(
            "KAPI BASARISIZ" in prompt2a and "owned_paths" in prompt2a and "outside.txt" in prompt2a,
            "owned_paths feedback_prompt sonraki denemenin prompt.txt dosyasina aktarildi",
        )

        # Retry dongusunun 2. denemede gercekten gectigini ve feedback_prompt'u aldigini dogrula
        verify_ok = f'"{sys.executable}" -c "import pathlib,sys; sys.exit(0 if \'OK\' in pathlib.Path(\'src/fix.txt\').read_text(encoding=\'utf-8\') else 1)"'
        sc2_retry = json.dumps(
            {
                "attempts": [
                    {"write_files": {"src/fix.txt": "BAD\n"}},
                    {"write_files": {"src/fix.txt": "OK\n"}, "echo_prompt": True},
                ]
            }
        )
        t2b = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "retry feedback testi",
                "--project",
                "rt-test",
                "--role",
                "builder",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-retries",
                "2",
                "--verify",
                verify_ok,
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc2_retry},
        )
        m2b = _parse_json_stdout(t2b)
        run2b_id = str(m2b.get("run_id", ""))
        tr2b_p = iso_root / "var" / "run" / "runs" / run2b_id / "transcript.log"
        tr2b = tr2b_p.read_text(encoding="utf-8") if tr2b_p.exists() else ""
        check(
            t2b.returncode == 0 and m2b.get("status") == "passed" and m2b.get("attempts") == 2,
            "Retry dongusu 1. denemede yakaladi ve 2. denemede passed oldu",
            t2b.stdout + t2b.stderr,
        )
        check(
            "KAPI BASARISIZ" in tr2b and "verification_gates" in tr2b,
            "2. denemeye iletilen prompt feedback_prompt icerigini tasidi",
        )

        # Test 3: max_atomic_task_files butce ihlali
        print("\n[Test 3] max_atomic_task_files butce ihlali")
        sc3 = json.dumps({"write_files": {"src/a.txt": "a\n", "src/b.txt": "b\n", "src/c.txt": "c\n"}})
        t3 = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "dosya butcesi testi",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-files",
                "2",
                "--max-retries",
                "0",
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc3},
        )
        m3 = _parse_json_stdout(t3)
        gates3_p = iso_root / "var" / "run" / "runs" / str(m3.get("run_id", "")) / "gates.json"
        gates3 = json.loads(gates3_p.read_text(encoding="utf-8")) if gates3_p.exists() else {}
        bud_chk = next((c for c in gates3.get("checks", []) if c.get("name") == "atomic_budget"), {})
        check(
            t3.returncode == 2 and m3.get("status") == "failed_oscillation_breaker" and bud_chk.get("passed") is False,
            "max_atomic_task_files (2) ihlali kosumu engelledi",
            json.dumps(bud_chk, ensure_ascii=False),
        )

        # Test 4: .env sir yazimi secret_scan tarafindan engellenir
        print("\n[Test 4] .env sir yazimi secret_scan engeli")
        sc4 = json.dumps({"write_files": {".env": "DEMO_FLAG=1\n"}})
        t4 = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "sir dosyasi testi",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-retries",
                "0",
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc4},
        )
        m4 = _parse_json_stdout(t4)
        gates4_p = iso_root / "var" / "run" / "runs" / str(m4.get("run_id", "")) / "gates.json"
        gates4 = json.loads(gates4_p.read_text(encoding="utf-8")) if gates4_p.exists() else {}
        sec_chk = next((c for c in gates4.get("checks", []) if c.get("name") == "secret_scan"), {})
        check(
            t4.returncode == 2 and sec_chk.get("passed") is False and ".env" in str(sec_chk.get("detail", "")),
            "Mock ajanin .env yazimi secret_scan kapisi tarafindan engellendi",
            json.dumps(sec_chk, ensure_ascii=False),
        )

        # Test 5: verification_gates basarisizligi 2-strike salinim kesiciyi tetikler
        print("\n[Test 5] verification_gates 2-strike salinim kesici")
        fail_cmd = f'"{sys.executable}" -c "import sys; sys.exit(1)"'
        t5 = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "salinim kesici testi",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-retries",
                "2",
                "--verify",
                fail_cmd,
                gl_flag,
                "--json",
            ],
        )
        m5 = _parse_json_stdout(t5)
        check(
            t5.returncode == 2
            and m5.get("status") == "failed_oscillation_breaker"
            and m5.get("attempts") == 3,
            "verification_gates hatasi 1+max_retries (3) deneme sonunda kesiciyle durdu",
            t5.stdout + t5.stderr,
        )

        # Test 6: 429 rate_limited soguma kaydi ve failover
        print("\n[Test 6] 429 rate_limited soguma ve failover")
        sc6 = json.dumps(
            {
                "attempts": [
                    {"rate_limited": True, "stderr": "429 rate limit exceeded"},
                    {"exit_code": 0, "stdout": "[FAILOVER OK]"},
                ]
            }
        )
        t6 = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "429 failover testi",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                "--max-retries",
                "1",
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc6, "LINIX_DRIVER_CHAIN": "mock,mock"},
        )
        m6 = _parse_json_stdout(t6)
        cd_file = iso_root / "var" / "run" / "quota-cooldowns.local.json"
        cd_data = json.loads(cd_file.read_text(encoding="utf-8")) if cd_file.exists() else {}
        cd_entry = (cd_data.get("cooldowns") or {}).get("mock", {})
        fb_events = m6.get("fallback_events") or []
        check(
            t6.returncode == 0
            and m6.get("status") == "passed"
            and len(fb_events) == 1
            and isinstance(fb_events[0].get("cooldown_until_epoch"), (int, float)),
            "429 failover manifest.json icine fallback_events kaydetti ve devam etti",
            t6.stdout + t6.stderr,
        )
        check(
            isinstance(cd_entry.get("until_epoch"), (int, float)) and float(cd_entry["until_epoch"]) > time.time(),
            "quota-cooldowns.local.json gecerli until_epoch degeri kaydetti",
            json.dumps(cd_data, ensure_ascii=False),
        )

        # Test 7: ps, logs (path traversal engeli dahil) ve kor review <run_id>
        print("\n[Test 7] ps, logs (path-traversal reddi) ve kor review izolasyonu")
        diff_marker = "KOR_DENETIM_DIFF_ISARETI_7788"
        sc7 = json.dumps({"write_files": {"src/reviewed.py": f"VALUE = '{diff_marker}'\n"}})
        t7_run = _run_runtime(
            iso_root,
            fake_home,
            [
                "run",
                "kor denetim kaynak kosumu",
                "--driver",
                "mock",
                "--target-dir",
                str(target_repo),
                gl_flag,
                "--json",
            ],
            extra_env={"LINIX_MOCK_SCENARIO": sc7},
        )
        m7 = _parse_json_stdout(t7_run)
        run7_id = str(m7.get("run_id", ""))
        check(t7_run.returncode == 0 and bool(run7_id), "Test 7 kaynak kosumu tamamlandi", t7_run.stderr)

        t7_ps = _run_runtime(iso_root, fake_home, ["ps", "--json"])
        ps_ids = [r.get("run_id") for r in _parse_json_stdout(t7_ps).get("runs", [])]
        t7_ps_txt = _run_runtime(iso_root, fake_home, ["ps"])
        check(
            t7_ps.returncode == 0 and run7_id in ps_ids and "RUN_ID" in t7_ps_txt.stdout,
            "ps hem JSON hem tablo ciktisinda kosumu listeledi",
            t7_ps.stdout + t7_ps.stderr,
        )

        t7_log_ok = _run_runtime(iso_root, fake_home, ["logs", run7_id, "--file", "manifest"])
        check(
            t7_log_ok.returncode == 0 and _parse_json_stdout(t7_log_ok).get("run_id") == run7_id,
            "logs --file manifest gecerli manifest dondurdu",
        )

        traversal_ok = all(
            _run_runtime(iso_root, fake_home, ["logs", bad_id]).returncode != 0
            for bad_id in ("../manifest", "..\\..\\system.toml", "a/b")
        )
        check(traversal_ok, "logs path-traversal denemelerini reddetti")

        sc7_rev = json.dumps({"echo_prompt": True})
        t7_rev = _run_runtime(
            iso_root,
            fake_home,
            ["review", run7_id, "--driver", "mock", "--json"],
            extra_env={"LINIX_MOCK_SCENARIO": sc7_rev},
        )
        rev_meta = _parse_json_stdout(t7_rev)
        rev_path = iso_root / "var" / "run" / "runs" / run7_id / "review.md"
        rev_txt = rev_path.read_text(encoding="utf-8") if rev_path.exists() else ""
        check(
            t7_rev.returncode == 0
            and rev_meta.get("status") == "ok"
            and diff_marker in rev_txt
            and "src/reviewed.py" in rev_txt,
            "Kor review diff.patch icerigini denetciye iletti",
            rev_txt,
        )
        check(
            "## Canli Telemetri" not in rev_txt
            and "## L0 Cekirdek Kurallari" not in rev_txt
            and "## Secili Modul Becerisi:" not in rev_txt
            and "Bounded Polyglotism" not in rev_txt,
            "Kor review ureticinin prompt.txt baglamini SIZDIRMADI",
            rev_txt,
        )

        # 8. Boot ekrani ve komut haritasi (metin + JSON)
        t8_boot_txt = _run_runtime(iso_root, fake_home, ["boot"])
        t8_boot_json = _run_runtime(iso_root, fake_home, ["boot", "--json"])
        b8 = _parse_json_stdout(t8_boot_json)
        check(
            t8_boot_txt.returncode == 0
            and "LINIX-COMPUTER" in t8_boot_txt.stdout
            and "SURUCULER" in t8_boot_txt.stdout
            and "CEKIRDEK MOTOR" in t8_boot_txt.stdout
            and "linix map" in t8_boot_txt.stdout
            and t8_boot_json.returncode == 0
            and "drivers" in b8.get("boot", {})
            and "claude" in b8["boot"]["drivers"]
            and "codex" in b8["boot"]["drivers"],
            "boot ekrani metin ve JSON modunda canli durum + suruculer + haritayi dondurdu",
            t8_boot_txt.stdout + t8_boot_txt.stderr,
        )

        t8_map_txt = _run_runtime(iso_root, fake_home, ["map"])
        t8_map_json = _run_runtime(iso_root, fake_home, ["map", "--json"])
        m8 = _parse_json_stdout(t8_map_json)
        all_usages = " ".join(
            cmd.get("usage", "")
            for grp in m8.get("groups", [])
            for cmd in grp.get("commands", [])
        )
        req_cmds = ("run", "ps", "logs", "review", "status", "switch", "check", "models", "quota", "project", "sync")
        check(
            t8_map_txt.returncode == 0
            and t8_map_json.returncode == 0
            and len(m8.get("groups", [])) == 7
            and all(c in all_usages for c in req_cmds)
            and "KOMUT HARITASI" in t8_map_txt.stdout,
            "map komutu 7 kategori ve tum cekirdek komutlari metin + JSON dondurdu",
            t8_map_txt.stdout + t8_map_txt.stderr,
        )

    print(f"\nRUNTIME TEST SONUCU: {PASSED} GECTI | {FAILED} BASARISIZ")
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
