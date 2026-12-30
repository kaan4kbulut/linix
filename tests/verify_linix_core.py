#!/usr/bin/env python3
"""Linix-Computer v4.0 İzole Geçici-Klon Sözleşme & Güvenlik Doğrulama Paketi (Win/Linux/macOS).

Canlı depoya ve gerçek $HOME dizinine SIFIR bayt yazar; tüm testleri tempfile.TemporaryDirectory()
içindeki izole klon ve sahte HOME üzerinde çalıştırır.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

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
        print(f"  [HATA]  {msg}" + (f" -> {detail}" if detail else ""))


def main() -> int:
    print("=== LINIX-COMPUTER v4.0 IZOLE GECICI-KLON SOZLESME TEST PAKETI ===")
    if sys.version_info < (3, 10):
        print(f"HATA: Python 3.10+ gerekli (bulunan: {sys.version})")
        return 1

    with tempfile.TemporaryDirectory(prefix="linix_v4_iso_") as td:
        td_p = pathlib.Path(td)
        clone_dir = td_p / "repo"
        fake_home = td_p / "home"
        fake_home.mkdir()
        (fake_home / ".claude").mkdir()
        (fake_home / ".codex").mkdir()
        (fake_home / ".gemini").mkdir()
        (fake_home / ".codex" / "config.toml").write_text('[projects."demo"]\ntrust_level = "trusted"\n', encoding="utf-8")

        # 1. Canli calisma agacini izole gecici dizine kopyala (var/generations, backups, worktrees, run haric)
        def _ignore_heavy(src, names):
            rel = pathlib.Path(src).relative_to(REPO_ROOT).as_posix()
            ignored = {"__pycache__"}
            if rel == "var":
                ignored.update({"generations", "backups", "worktrees", "run"})
            return [n for n in names if n in ignored]

        shutil.copytree(REPO_ROOT, clone_dir, ignore=_ignore_heavy, symlinks=True)
        check((clone_dir / "system.toml").exists(), "Canli calisma agaci izole gecici dizine kopyalandi (canli repoya 0 bayt dokunus)")

        linix_bin = str(clone_dir / "linix") if os.name != "nt" else "powershell"
        def run_linix(args_list, env_extra=None):
            env = os.environ.copy()
            env["PYTHONUTF8"] = "1"
            if env_extra:
                env.update(env_extra)
            if os.name != "nt":
                cmd = [str(clone_dir / "linix")] + args_list
            else:
                fmap = {"--dry-run": "-DryRun", "--preset": "-Preset", "--global": "-Global", "--home-root": "-HomeRoot", "--target-dir": "-TargetDir", "--task": "-Task"}
                ps_args = [fmap.get(a, a) for a in args_list]
                cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(clone_dir / "sbin" / "linixctl.ps1")] + ps_args
            return subprocess.run(cmd, cwd=str(clone_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=120)

        # 2. P0-2: Gitleaks PATH'te yokken check kesin fail-closed (exit != 0) vermeli
        if os.name != "nt":
            # Sadece git/python/bash olan ama gitleaks olmayan PATH kur
            no_gl_bin = td_p / "no_gl_bin"
            no_gl_bin.mkdir()
            for tool in ("bash", "sh", "git", "python3", "sed", "awk", "grep", "tr", "cut", "sort", "head", "tail", "mkdir", "rm", "cp", "mv", "cat", "uname", "basename", "dirname", "readlink", "date", "printf", "find", "chmod", "wc"):
                p = shutil.which(tool)
                if p:
                    try:
                        (no_gl_bin / tool).symlink_to(p)
                    except FileExistsError:
                        pass
            r_no_gl = run_linix(["check"], env_extra={"PATH": str(no_gl_bin)})
            check(r_no_gl.returncode != 0 and "gitleaks" in ((r_no_gl.stdout or "") + (r_no_gl.stderr or "")).lower(),
                  "P0-2: Gitleaks PATH'te yokken 'linix check' fail-closed (exit != 0) verdi", (r_no_gl.stdout or "") + (r_no_gl.stderr or ""))

        # 3. P1-04: system.lock.json silindiginde check fail-closed vermeli
        lock_p = clone_dir / "system.lock.json"
        lock_bak = lock_p.read_bytes()
        lock_p.unlink()
        r_nolock = run_linix(["check"])
        lock_p.write_bytes(lock_bak)
        check(r_nolock.returncode != 0, "P1-04: system.lock.json eksik oldugunda 'linix check' fail-closed verdi", (r_nolock.stdout or "") + (r_nolock.stderr or ""))

        # 4. P1-03: sbin/linix-mcp.py kurcalandiginda system.lock.json sapmayi yakalamali
        mcp_p = clone_dir / "sbin" / "linix-mcp.py"
        mcp_orig = mcp_p.read_bytes()
        mcp_p.write_text(mcp_orig.decode("utf-8") + "\n# tamper test\n", encoding="utf-8")
        r_tamper = run_linix(["check"])
        mcp_p.write_bytes(mcp_orig)
        check(r_tamper.returncode != 0, "P1-03: sbin/linix-mcp.py kurcalamasi system.lock.json tarafindan yakalandi", (r_tamper.stdout or "") + (r_tamper.stderr or ""))

        # 5. P0-2 & P0-4: switch --dry-run hicbir dosya degistirmemeli
        r_dry = run_linix(["switch", "--dry-run"])
        check(r_dry.returncode == 0 and "DRY-RUN" in r_dry.stdout, "P0-2: switch --dry-run salt-okunur calisti", (r_dry.stdout or "") + (r_dry.stderr or ""))

        # 6. P0-3 & P1-10: Izole fake_home'a global switch + codex yedegi + mutlak skill yolu + git_commit kaydi
        r_sw = run_linix(["switch", "--preset", "hyperscale", "--global", "--home-root", str(fake_home)])
        check(r_sw.returncode == 0, "Izole fake_home uzerinde switch --global basarili", (r_sw.stdout or "") + (r_sw.stderr or ""))
        cur_j = json.loads((clone_dir / "var" / "generations" / "current.json").read_text(encoding="utf-8"))
        gen_j = json.loads((clone_dir / "var" / "generations" / cur_j["current_generation"] / "generation.json").read_text(encoding="utf-8"))
        check(bool(gen_j.get("git_commit")), f"P0-4: generation.json kaynak git_commit SHA kaydetti ({gen_j.get('git_commit')})")
        sk00 = (fake_home / ".claude" / "skills" / "linix-00-core-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
        check("../../usr/share/atlas/DIL_SECIM_MATRISI.md" not in sk00 and "usr/share/atlas/DIL_SECIM_MATRISI.md" in sk00,
              "P1-10: Kuresel becerideki goreli ../../usr/ yolu mutlak depo yoluna donusturuldu")
        codex_backed = any(True for _ in (clone_dir / "var" / "backups").rglob("codex-config.toml.bak"))
        check(codex_backed, "P0-3: ~/.codex/config.toml degistirilmeden once yedeklendi")

        # 7. P1-06: nano profili bagimlilik kapanisi (62 -> 61 ve 31 -> 64)
        nano_txt = (clone_dir / "etc" / "presets" / "nano.toml").read_text(encoding="utf-8")
        check("61-ai-context-rag-memory" in nano_txt and "64-creative-visual-design" in nano_txt,
              "P1-06: nano.toml 62->61 ve 31->64 dogrudan bagimliliklarini iceriyor")

        # 8. P0-1: project build .claude/settings.json icine onFailure:block + permissions.deny yazmali
        proj_out = td_p / "proj_out"
        proj_out.mkdir()
        p_id = "co-up" if (clone_dir / "projects" / "games-and-netcode" / "co-up").exists() else ""
        if not p_id:
            run_linix(["project", "init", "systems", "iso-demo"])
            p_id = "iso-demo"
        r_pb = run_linix(["project", "build", p_id, "--target-dir", str(proj_out)])
        cl_set_p = proj_out / ".claude" / "settings.json"
        cl_set_ok = False
        if cl_set_p.exists():
            cs = json.loads(cl_set_p.read_text(encoding="utf-8"))
            deny_list = (cs.get("permissions") or {}).get("deny") or []
            pre_hooks = ((cs.get("hooks") or {}).get("PreToolUse") or [])
            cl_set_ok = bool(deny_list) and bool(pre_hooks) and "onFailure" in json.dumps(pre_hooks)
        check(r_pb.returncode == 0 and cl_set_ok,
              "P0-1: project build .claude/settings.json icine PreToolUse (onFailure:block) ve permissions.deny derledi", (r_pb.stdout or "") + (r_pb.stderr or ""))

        # 9. P0-6: automation run mevcut gorev dalinin commit gecmisini sifirlamamali (-b vs -B)
        wt_repo = td_p / "wt_repo"
        wt_repo.mkdir()
        subprocess.run(["git", "init", "-b", "main"], cwd=str(wt_repo), capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@local"], cwd=str(wt_repo), capture_output=True)
        subprocess.run(["git", "config", "user.name", "T"], cwd=str(wt_repo), capture_output=True)
        (wt_repo / "a.txt").write_text("v1\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=str(wt_repo), capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=str(wt_repo), capture_output=True)
        branch_name = f"wt/{p_id}/keep-me"
        subprocess.run(["git", "checkout", "-b", branch_name], cwd=str(wt_repo), capture_output=True)
        (wt_repo / "work.txt").write_text("important\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=str(wt_repo), capture_output=True)
        subprocess.run(["git", "commit", "-m", "keep-commit"], cwd=str(wt_repo), capture_output=True)
        keep_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(wt_repo), capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
        subprocess.run(["git", "checkout", "main"], cwd=str(wt_repo), capture_output=True)
        r_auto = run_linix(["automation", "run", p_id, "--task", "keep-me", "--target-dir", str(wt_repo)])
        after_sha = subprocess.run(["git", "rev-parse", branch_name], cwd=str(wt_repo), capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
        check(r_auto.returncode == 0 and after_sha == keep_sha,
              f"P0-6: automation run mevcut dalin commit gecmisini korudu ({keep_sha[:7]} == {after_sha[:7]})", (r_auto.stdout or "") + (r_auto.stderr or ""))

        # 10. Guardrail & MCP evals (genisletilmis paket)
        r_ev = subprocess.run([sys.executable, str(clone_dir / "tests" / "evals" / "run-guardrail-evals.py")],
                              cwd=str(clone_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        check(r_ev.returncode == 0, "Genisletilmis run-guardrail-evals.py %100 gecti", (r_ev.stdout or "") + (r_ev.stderr or ""))

    print(f"\nIZOLE SOZLESME TEST SONUCU: {PASSED} GECTI | {FAILED} BASARISIZ")
    return 1 if FAILED > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
