#!/usr/bin/env bash
# ============================================================================
# linixctl.sh — Linix-Computer v3.1 Tam Pariteli Linux / macOS / Termux / Bash Motoru
# ============================================================================
# Windows sbin/linixctl.ps1 ile %100 aynı komut sözleşmesini, FHS Anti-Sprawl kapısını,
# skills-lock.json doğrulamasını, Proje Stüdyosunu ve LF-normalize SHA-256 kilidini uygular.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMD="${1:-boot}"
shift || true

resolve_python3() {
  for cand in python3 python; do
    if command -v "$cand" >/dev/null 2>&1; then
      local p
      p="$(command -v "$cand")"
      if [[ "$p" != *"WindowsApps"* ]] && "$p" -c "import sys; assert sys.version_info >= (3, 10)" >/dev/null 2>&1; then
        echo "$p"
        return 0
      fi
    fi
  done
  if command -v uv >/dev/null 2>&1; then
    local uv_py
    uv_py="$(uv python find 2>/dev/null | tr -d '\r' | head -n 1 || true)"
    if [[ -n "$uv_py" && -x "$uv_py" ]]; then
      echo "$uv_py"
      return 0
    fi
  fi
  return 1
}

PY_BIN="$(resolve_python3 || true)"

has_real_python3() {
  [[ -n "$PY_BIN" ]]
}

sha256_lf() {
  local f="$1"
  if has_real_python3; then
    "$PY_BIN" -c '
import hashlib, pathlib, sys
p = pathlib.Path(sys.argv[1])
raw = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
print(hashlib.sha256(raw.encode("utf-8")).hexdigest())
' "$f"
  elif command -v sha256sum >/dev/null 2>&1; then
    awk 'NR==1{sub(/^\357\273\277/,"")} {sub(/\r$/,""); lines[NR]=$0} END{max=NR; while(max>0 && lines[max]=="") max--; for(i=1;i<=max;i++) printf "%s\n", lines[i]}' "$f" | sha256sum | awk '{print $1}'
  else
    awk 'NR==1{sub(/^\357\273\277/,"")} {sub(/\r$/,""); lines[NR]=$0} END{max=NR; while(max>0 && lines[max]=="") max--; for(i=1;i<=max;i++) printf "%s\n", lines[i]}' "$f" | shasum -a 256 | awk '{print $1}'
  fi
}

active_preset() {
  awk -F'"' '/^active_preset[[:space:]]*=/ {print $2; exit}' "${REPO_ROOT}/system.toml"
}

host_profile() {
  local u_s
  u_s="$(uname -s)"
  if [[ -n "${PREFIX:-}" && "${PREFIX}" == *"com.termux"* ]]; then
    echo "mobile-android"
  elif [[ "$u_s" == MINGW* || "$u_s" == MSYS* || "$u_s" == CYGWIN* ]]; then
    echo "workstation-win11"
  elif [[ "$u_s" == "Darwin" ]]; then
    echo "workstation-macos"
  else
    echo "server-linux"
  fi
}

preset_modules() {
  local preset="$1"
  local pfile="${REPO_ROOT}/etc/presets/${preset}.toml"
  [[ -f "$pfile" ]] || { echo "Preset bulunamadi: $pfile" >&2; exit 1; }
  awk '
    { sub(/\r$/, "") }
    /^\[modules\]/ {in_mod=1; next}
    /^\[/ {in_mod=0}
    in_mod && /"/ {
      while (match($0, /"[^"]+"/)) {
        val = substr($0, RSTART+1, RLENGTH-2)
        print val
        $0 = substr($0, RSTART+RLENGTH)
      }
    }
  ' "$pfile"
}

cmd_telemetry() {
  local quiet="${1:-0}"
  mkdir -p "${REPO_ROOT}/var/run"
  local out="${REPO_ROOT}/var/run/telemetry.local.json"
  local hprof
  hprof="$(host_profile)"
  local iso_now
  iso_now="$(date +%Y-%m-%dT%H:%M:%S%z)"
  local cores
  cores="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 1)"
  local disk_free="0"
  disk_free="$(df -Pk "$REPO_ROOT" 2>/dev/null | awk 'NR==2 {printf "%.0f", $4/1048576}' || echo 0)"
  [[ -n "$disk_free" ]] || disk_free="0"
  local ram_free="0"
  if [[ -f /proc/meminfo ]]; then
    ram_free="$(awk '/MemAvailable:/ {printf "%.2f", $2/1048576}' /proc/meminfo)"
  elif command -v vm_stat >/dev/null 2>&1; then
    ram_free="$(vm_stat | awk '/page size of/ {ps=$8} /Pages free:/ {pf=$3+0} /Pages inactive:/ {pi=$3+0} END {if (ps>0) printf "%.2f", (pf+pi)*ps/1073741824; else print "0"}')"
  fi
  local ts_online="false"
  if command -v tailscale >/dev/null 2>&1 && tailscale status >/dev/null 2>&1; then
    ts_online="true"
  fi
  cat > "$out" <<EOF
{
  "schema_version": "3.1",
  "privacy_scope": "local_only_gitignored_zero_ip",
  "clock": {
    "iso_local": "${iso_now}",
    "date": "$(date +%Y-%m-%d)",
    "time": "$(date +%H:%M:%S)"
  },
  "host": {
    "matched_profile": "${hprof}",
    "uname": "$(uname -srm)"
  },
  "resources": {
    "cpu_threads": ${cores},
    "ram_free_gb": ${ram_free},
    "disk_free_gb": ${disk_free}
  },
  "mesh": {
    "tailscale_running": ${ts_online}
  }
}
EOF
  if [[ "$quiet" != "1" ]]; then
    echo "=== LINIX-COMPUTER v3.1 CANLI TELEMETRI (/proc) ==="
    echo "Canli Zaman  : ${iso_now}"
    echo "Cihaz Profili: ${hprof} ($(uname -srm))"
    echo "Kaynaklar    : ${cores} izlek | Bos RAM: ${ram_free} GB | Bos Disk: ${disk_free} GB | Tailscale=${ts_online}"
    echo "Yerel Dosya  : var/run/telemetry.local.json (.gitignore korumali, sifir IP)"
  fi
}

cmd_status() {
  cmd_telemetry 1
  local preset
  preset="$(active_preset)"
  local mod_count
  mod_count="$(preset_modules "$preset" | wc -l | tr -d ' ')"
  local gen_label="(henuz derlenmedi)"
  if [[ -f "${REPO_ROOT}/var/generations/current.json" ]]; then
    gen_label="$(awk -F'"' '/"current_generation"/ {print $4; exit}' "${REPO_ROOT}/var/generations/current.json")"
  fi
  echo "=== LINIX-COMPUTER v3.1 BILGI, FHS AGAC TERTIBI VE PROJE STUDYOSU OS ==="
  echo "Canli Saat & Cihaz : $(date +%Y-%m-%dT%H:%M:%S%z) | Profil: $(host_profile)"
  echo "Aktif Nesil        : ${gen_label}"
  echo "Olcek Profili      : ${preset} (${mod_count} etkin modul)"
}

cmd_doctor() {
  echo "=== LINIX-COMPUTER v3.1 CIHAZ VE ARAC ZINCIRI DOKTORU ==="
  echo "Isletim Sistemi    : $(uname -srm) -> Profil: $(host_profile)"
  echo "Gercek Python 3.8+ : ${PY_BIN:-YOK}"
  local ai_status=""
  for b in agy claude codex opencode ollama; do
    if command -v "$b" >/dev/null 2>&1; then ai_status+="${b}=HAZIR "; else ai_status+="${b}=YOK "; fi
  done
  echo "AI Kosumlari       : ${ai_status}"
}

cmd_plan() {
  local hprof
  hprof="$(host_profile)"
  echo "=== LINIX-COMPUTER v3.1 KAYNAK KOD -> CANLI SISTEM FARK RAPORU (BASH) ==="
  echo "Hedef Cihaz Profili: ${hprof} | Olcek: $(active_preset)"
  echo "[1] Programlar (pkg/apps.toml):"
  while IFS='|' read -r app_id probe_cmd apt_pkg; do
    [[ -n "$app_id" ]] || continue
    if [[ -n "$probe_cmd" ]] && command -v "$probe_cmd" >/dev/null 2>&1; then
      echo "  [=] ${app_id} : Canli sistemde kurulu"
    else
      echo "  [+] ${app_id} : EKSIK (recete: ${apt_pkg:-paket-yoneticisi})"
    fi
  done < <(awk -v target="$hprof" '
    { sub(/\r$/, "") }
    /^\[apps\./ {
      if (id != "" && match_host) print id "|" probe "|" apt
      id = $0; sub(/^\[apps\./, "", id); sub(/\]$/, "", id)
      probe = ""; apt = ""; match_host = 0
      next
    }
    /^hosts[[:space:]]*=/ && index($0, "\"" target "\"") > 0 { match_host = 1 }
    /^probe_cmd[[:space:]]*=/ { split($0, a, "\""); probe = a[2] }
    /^apt[[:space:]]*=/ { split($0, a, "\""); apt = a[2] }
    END { if (id != "" && match_host) print id "|" probe "|" apt }
  ' "${REPO_ROOT}/pkg/apps.toml")

  echo "[2] Aktif Repolar (repos/catalog.toml):"
  while IFS='|' read -r repo_id rel_path repo_url; do
    [[ -n "$repo_id" ]] || continue
    if [[ -d "${REPO_ROOT}/${rel_path}/.git" ]]; then
      echo "  [=] ${repo_id} : Mevcut (${rel_path})"
    else
      echo "  [+] ${repo_id} : KLONLANACAK -> git clone ${repo_url} ${rel_path}"
    fi
  done < <(awk -v target="$hprof" '
    { sub(/\r$/, "") }
    /^\[repos\./ {
      if (id != "" && match_host && active) print id "|" rel "|" url
      id = $0; sub(/^\[repos\./, "", id); sub(/\]$/, "", id)
      rel = ""; url = ""; match_host = 0; active = 0
      next
    }
    /^hosts[[:space:]]*=/ && index($0, "\"" target "\"") > 0 { match_host = 1 }
    /^target_rel_path[[:space:]]*=/ { split($0, a, "\""); rel = a[2] }
    /^url[[:space:]]*=/ { split($0, a, "\""); url = a[2] }
    /^active[[:space:]]*=[[:space:]]*true/ { active = 1 }
    END { if (id != "" && match_host && active) print id "|" rel "|" url }
  ' "${REPO_ROOT}/repos/catalog.toml")
}

cmd_capture() {
  echo "=== LINIX-COMPUTER CANLIDAN KAYNAK KODA YAKALAMA (BASH) ==="
  local parent_dir
  parent_dir="$(cd "${REPO_ROOT}/.." && pwd)"
  local self_leaf
  self_leaf="$(basename "$REPO_ROOT")"
  for d in "${parent_dir}"/*; do
    [[ -d "${d}/.git" ]] || continue
    local bname
    bname="$(basename "$d")"
    if ! grep -Fq "../${bname}\"" "${REPO_ROOT}/repos/catalog.toml" && [[ "$bname" != "linix-computer" ]] && [[ "$bname" != "$self_leaf" ]]; then
      echo "  [?] Kayitsiz kardes repo bulundu: ${bname} (../${bname})"
    fi
  done
  echo "  [=] Tarama tamamlandi."
}

cmd_check() {
  local preset
  preset="$(active_preset)"
  local errors=0

  # 1. FHS Anti-Sprawl (kernel/05)
  local entry bname
  shopt -s dotglob nullglob
  for entry in "${REPO_ROOT}"/*; do
    bname="$(basename "$entry")"
    [[ "$bname" == "." || "$bname" == ".." || "$bname" == *.linix.tmp ]] && continue
    if [[ -d "$entry" ]]; then
      case "$bname" in
        .git|.github|boot|etc|ext|harnesses|kernel|mnt|modules|pkg|projects|repos|sbin|tests|usr|var|workflows) ;;
        *) echo "HATA: FHS Dizin Tertibi Ihlali (Anti-Sprawl - kernel/05): Kok dizinde izinsiz klasor '${bname}'" >&2; errors=$((errors+1)) ;;
      esac
    else
      case "$bname" in
        .git|.cursorrules|.gitattributes|.gitignore|.gitleaks.toml|AGENTS.md|CLAUDE.md|GEMINI.md|LICENSE|README.md|linix|linix.cmd|mise.toml|system.lock.json|system.toml) ;;
        *) echo "HATA: FHS Dizin Tertibi Ihlali (Anti-Sprawl - kernel/05): Kok dizinde sahipsiz dosya '${bname}'" >&2; errors=$((errors+1)) ;;
      esac
    fi
  done
  shopt -u dotglob nullglob

  # 2. 10 Cekirdek Yasasi
  for kf in 00-anayasa.md 02-derin-anlama-ve-istek-cozumleme.md 05-dizin-tertibi-ve-agac-yasasi.md 10-guvenlik-ve-sirlar.md 20-dogruluk-ve-arastirma.md 25-niyet-genisletme-ve-proje-dogumu.md 30-kalite-ve-yakinsama.md 35-oz-farkindalik-ve-canli-telemetri.md 40-bellek-ve-evrim.md 45-model-efor-kota-ve-suru.md; do
    [[ -f "${REPO_ROOT}/kernel/${kf}" ]] || { echo "HATA: kernel/${kf} eksik" >&2; errors=$((errors+1)); }
  done

  # 3. Etkin Moduller
  while IFS= read -r m; do
    [[ -n "$m" ]] || continue
    for req in module.toml AGENT.md SKILL.md ROADMAP.md; do
      [[ -f "${REPO_ROOT}/modules/${m}/${req}" ]] || { echo "HATA: modules/${m}/${req} eksik" >&2; errors=$((errors+1)); }
    done
  done < <(preset_modules "$preset")

  # 4. skills-lock.json ve system.lock.json Dogrulamasi (fail-closed: Python 3.8+ zorunlu)
  if ! has_real_python3; then
    echo "HATA: Fail-closed — skills-lock.json ve system.lock.json dogrulamasi icin Python 3.8+ gerekli." >&2
    exit 1
  fi
  if [[ ! -f "${REPO_ROOT}/ext/skills-lock.json" ]]; then
    echo "HATA: ext/skills-lock.json eksik" >&2
    errors=$((errors+1))
  else
    "$PY_BIN" - "$REPO_ROOT" "$preset" <<'PY' || errors=$((errors+1))
import hashlib, json, pathlib, sys
root, preset = pathlib.Path(sys.argv[1]), sys.argv[2]
errs = []
sk_obj = json.loads((root / "ext" / "skills-lock.json").read_text(encoding="utf-8-sig"))
skills = sk_obj.get("skills") or {}
for mdir in sorted((root / "modules").iterdir()):
    if not mdir.is_dir(): continue
    sk_f = mdir / "SKILL.md"
    if not sk_f.exists(): continue
    norm = sk_f.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
    sha = hashlib.sha256(norm.encode("utf-8")).hexdigest()
    key = f"linix-{mdir.name}"
    if key not in skills or skills[key].get("sha256") != sha:
        errs.append(f"skills-lock.json SHA-256 uyusmazligi: {key}")

lock_p = root / "system.lock.json"
if not lock_p.exists():
    errs.append("Fail-closed: system.lock.json bulunamadi.")
else:
    lobj = json.loads(lock_p.read_text(encoding="utf-8-sig"))
    if lobj.get("active_preset") != preset:
        errs.append(f"Sapma: system.toml={preset} ama system.lock.json={lobj.get('active_preset')}")
    locked = lobj.get("files") or {}
    targets = [p for p in (root / "system.toml", root / "mise.toml", root / "linix", root / "linix.cmd") if p.exists()]
    for sub in ("boot", "kernel", "etc", "ext", "harnesses", "modules", "pkg", "projects", "repos", "workflows", "sbin", "tests", ".github"):
        b = root / sub
        if b.exists():
            for f in sorted(b.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith((".local.toml", ".tmp", ".pyc")):
                    targets.append(f)
    seen = set()
    for f in targets:
        rel = f.relative_to(root).as_posix()
        seen.add(rel)
        norm = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
        sha = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        if locked.get(rel) != sha:
            errs.append(f"Sapma (drift): {rel}")
    for lf in locked:
        if lf not in seen:
            errs.append(f"Sapma (silinmis dosya): {lf}")
if errs:
    for e in errs:
        sys.stderr.write("HATA: " + e + "\n")
    sys.exit(1)
PY
  fi

  if ! command -v gitleaks >/dev/null 2>&1; then
    echo "HATA: Fail-closed — gitleaks kurulu degil; sir kapisi atlanamaz." >&2
    errors=$((errors+1))
  else
    gitleaks dir "$REPO_ROOT" --config "${REPO_ROOT}/.gitleaks.toml" --redact --no-banner --log-level error >/dev/null 2>&1 || {
      echo "HATA: Gitleaks sir bulgusu tespit etti!" >&2
      errors=$((errors+1))
    }
  fi

  [[ "$errors" -eq 0 ]] || exit 1
  echo "SISTEM DENETIMI GECTI (BASH): Profil=${preset} | Anti-Sprawl, skills-lock, SHA-256 kilit ve sir kapisi temiz."
}

cmd_build_or_switch() {
  local mode="$1"
  shift || true
  local new_preset=""
  local apply_global=0
  local dry_run=0
  local home_override=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --preset|-Preset) shift; new_preset="${1:-}" ;;
      --global|-Global) apply_global=1 ;;
      --dry-run|-DryRun) dry_run=1 ;;
      --home-root|-HomeRoot) shift; home_override="${1:-}" ;;
    esac
    shift || true
  done
  if [[ "$dry_run" -eq 1 ]]; then
    local preview_preset="${new_preset:-$(active_preset)}"
    echo "[DRY-RUN] Salt-okunur onizleme (hicbir dosya veya nesil degistirilmedi): mode=${mode} | preset=${preview_preset} | global=${apply_global}"
    return 0
  fi
  if [[ -n "$new_preset" ]]; then
    [[ -f "${REPO_ROOT}/etc/presets/${new_preset}.toml" ]] || { echo "Preset yok: $new_preset" >&2; exit 1; }
    sed -i.bak "s/^active_preset = \"[^\"]*\"/active_preset = \"${new_preset}\"/" "${REPO_ROOT}/system.toml" && rm -f "${REPO_ROOT}/system.toml.bak"
  fi

  # skills-lock.json Guncellemesi (2-bosluk kanonik JSON)
  if has_real_python3; then
    "$PY_BIN" - "$REPO_ROOT" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
skills = {}
for d in sorted((root / "modules").iterdir()):
    if d.is_dir() and (d / "SKILL.md").exists():
        norm = (d / "SKILL.md").read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
        skills[f"linix-{d.name}"] = {
            "sha256": hashlib.sha256(norm.encode("utf-8")).hexdigest(),
            "path": f"modules/{d.name}/SKILL.md",
            "source": "builtin",
        }
txt = json.dumps({"schema_version": "3.1", "skill_count": len(skills), "skills": skills}, indent=2, ensure_ascii=False) + "\n"
p = root / "ext" / "skills-lock.json"
if not p.exists() or p.read_text(encoding="utf-8-sig").replace("\r\n", "\n") != txt:
    p.write_text(txt, encoding="utf-8", newline="\n")
PY
  fi

  local preset
  preset="$(active_preset)"
  mkdir -p "${REPO_ROOT}/var/generations"
  local max_n=0
  for d in "${REPO_ROOT}/var/generations"/gen-*; do
    [[ -d "$d" ]] || continue
    local n="${d##*gen-}"
    n=$((10#$n))
    (( n > max_n )) && max_n=$n
  done
  if [[ -f "${REPO_ROOT}/var/generations/current.json" ]]; then
    while IFS= read -r gn; do
      [[ -n "$gn" ]] || continue
      gn=$((10#$gn))
      (( gn > max_n )) && max_n=$gn
    done < <(grep -Eo 'gen-[0-9]+' "${REPO_ROOT}/var/generations/current.json" | sed 's/gen-//' || true)
  fi
  local gen_id
  gen_id="$(printf 'gen-%04d' $((max_n + 1)))"
  local gen_dir="${REPO_ROOT}/var/generations/${gen_id}"
  mkdir -p "${gen_dir}/harnesses/antigravity/plugin/agents" \
           "${gen_dir}/harnesses/antigravity/skills" \
           "${gen_dir}/harnesses/claude/agents" \
           "${gen_dir}/harnesses/claude/skills" \
           "${gen_dir}/harnesses/codex/skills" \
           "${gen_dir}/harnesses/opencode/agents" \
           "${gen_dir}/harnesses/gemini-cli" \
           "${gen_dir}/harnesses/cursor/rules" \
           "${gen_dir}/harnesses/windsurf" \
           "${gen_dir}/harnesses/cline/.clinerules" \
           "${gen_dir}/harnesses/roo-code/.roo/rules" \
           "${gen_dir}/harnesses/github-copilot/agents" \
           "${gen_dir}/harnesses/zed" \
           "${gen_dir}/harnesses/aider" \
           "${gen_dir}/harnesses/goose" \
           "${gen_dir}/harnesses/crush" \
           "${gen_dir}/harnesses/generic-markdown"
  if ! has_real_python3; then
    echo "HATA: Fail-closed — linixctl build/switch icin Python 3.8+ gerekli." >&2
    exit 1
  fi
  local def_effort="medium"
  local gen_id_ref="$gen_id"
  local mcp_py="$PY_BIN"
  "$PY_BIN" - "$REPO_ROOT" "$gen_dir" "$gen_id_ref" "$preset" "$mcp_py" "$mode" <<'PY'
import datetime, hashlib, importlib.util, json, os, pathlib, re, sys
sys.dont_write_bytecode = True
root, gen_dir, gen_id, preset, py_exe, mode = (
    pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3],
    sys.argv[4], sys.argv[5].replace("\\", "/"), sys.argv[6]
)
MARKER = "GENERATED by linix-computer (linixctl) - elle duzenlemeyin; kaynak dosyalari duzenleyip './linix switch' calistirin."
spec = importlib.util.spec_from_file_location("linix_mcp_b", str(root / "sbin" / "linix-mcp.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

sys_cfg = mod.read_linix_toml(root / "system.toml")
pre_cfg = mod.read_linix_toml(root / "etc" / "presets" / f"{preset}.toml")
mcp_cfg = mod.read_linix_toml(root / "ext" / "mcp" / "registry.toml")
models_cfg = mod.read_linix_toml(root / "etc" / "models" / "registry.toml")

# system.toml [modules] gecersiz kilmalari
use_pre = (sys_cfg.get("modules") or {}).get("use_preset_modules", True) is not False
mods = list((pre_cfg.get("modules") or {}).get("enabled") or []) if use_pre else []
for em in (sys_cfg.get("modules") or {}).get("extra_enabled") or []:
    if em and em not in mods: mods.append(em)
disabled_m = set((sys_cfg.get("modules") or {}).get("disabled") or [])
mods = [m for m in mods if m not in disabled_m]
enabled_mods = set(mods)

# 1. Tam SYSTEM_BUNDLE.md (generic-markdown icin)
k_files = list((sys_cfg.get("kernel") or {}).get("constitution_files") or [])
if not k_files:
    k_files = [p.relative_to(root).as_posix() for p in sorted((root / "kernel").glob("*.md"))]
full_parts = [f"<!-- {MARKER} -->", f"# Linix-Computer v3.1 — Tam Derlenmis Cekirdek Anayasasi (Nesil: {gen_id} | Profil: {preset})\n"]
for kf in k_files:
    kp = root / kf
    if kp.exists():
        full_parts.append(kp.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip())
        full_parts.append("\n---\n")

mod_lines, mod_short = [], []
for m in mods:
    mt = mod.read_linix_toml(root / "modules" / m / "module.toml")
    mcode = str((mt.get("module") or {}).get("code", m))
    mtier = str((mt.get("module") or {}).get("tier", "workhorse"))
    meff = str((models_cfg.get(f"tiers.{mtier}") or {}).get("default_effort") or "medium")
    msum = str((mt.get("module") or {}).get("summary", ""))
    mod_lines.append(f"- **`{m}`** (`{mcode}` · `{mtier}#{meff}`): {msum}")
    mod_short.append(f"- `{m}` ({mtier}#{meff})")
full_parts.append(f"## Aktif Yuklu Moduller ({len(mods)} Modul)")
full_parts.extend(mod_lines)
full_bundle = "\n".join(full_parts) + "\n"

# 2. Kompakt L0 Kuresel Anayasa (<= 8 KB; sifir kirpilma!)
repo_posix = root.as_posix()
l0_rules = "\n".join([
    f"<!-- {MARKER} -->",
    f"# Linix-Computer v3.1 — L0 Cekirdek Anayasasi (Nesil: {gen_id} | Profil: {preset} | {len(mods)} Modul)",
    f"> Tam yasa metinleri: `{repo_posix}/kernel/` | Modul becerileri: `linix-*` (L0 -> L1 Just-in-Time yukle).",
    "",
    "## 10 Degismez Cekirdek Yasasi",
    "- **Yasa 00 (Dil & Tek Dogruluk):** Aksi istenmedikce **Turkce** yanit ver. Tek kaynak (`system.toml`); `GENERATED` ciktilari elle duzenleme. Sistem icinde uretilen her bilgi `var/` ve `usr/share/` altinda kalir. YAGNI/Anti-Bloat: gereksiz soyutlama ve AI-slop yasak.",
    "- **Yasa 02 (Derin Anlama & Topaklama Yasagi — [P0]):** Cok maddeli, acik uclu veya sartli mesajlari cumle-cumle ayristir (`[ARASTIRMA]`, `[ISTISARE]`, `[SIMDI UYGULA]`, `[SARTLI/ILERI FAZ]`). Bagimsiz konulari birbirine karistirma; koda dokunmadan once kisa Playback + hizalanma yap. Konusulan kapsam disinda ozellik uydurma.",
    "- **Yasa 05 (FHS Tertibi & Sifir-Cop):** Koke ve proje koklerine sahipsiz dosya birakma (`linix check` Anti-Sprawl kapisi). Projeler `projects/<kategori>/<id>/`, gecici ajan dallari `var/worktrees/` altinda yasar.",
    "- **Yasa 10 (Guvenlik & Sifir-Sir):** API anahtari, token, parola ve ozel IP/Tailscale IP asla koda/Git'e yazilmaz. `.env` ve `.env.*` dosyalarini okuma veya yazdirma. Yuksek etkili islemler (`etc/gates.toml`) icin kullanici onayi al.",
    "- **Yasa 20 (Dogruluk & Radar):** Surum/API/benchmark uydurma; once `context7`/`fetch`/resmi dokuman dogrula. `usr/share/radar/2026-SOTA-MATRISI.md` icinde Hold olan araci secme. Sayisal hesabi betikle yap.",
    "- **Yasa 25 (5-Eksenli Derinlik & Zorunlu Gorsel Onay):** Dayaniklilik/kenar durumlari, guvenlik, performans butcesi, gorsel zanaat ve bagimsiz dogrulamayi varsayilan tamamla. UI/TUI/gorsel islerde once `linix-31-client-ui-craft` ve `linix-64-creative-visual-design` oku; koddan once kullaniciya etkilesimli gorsel onizleme sun; teslimden once gercek render/PNG uzerinden 10 maddeli Anti-AI-Slop denetimi yap.",
    "- **Yasa 30 (Kalite, TDD, Minimal Kod & [P0]):** Once sozlesme kilitle. Red->Green TDD uygula; test hilesi yasak. Ucler Kurali, sadece sinirda dogrulama, teslim oncesi Diff-Trim budama ve once acik kaynak (Build vs. Reuse) zorunlu. Yalnizca `dosya:satir` kanitli [P0] durdurur.",
    "- **Yasa 35 (Canli /proc Telemetri):** Tarih/saat/cihaz/RAM/disk bilgisini ezberden degil `linix telemetry` veya `var/run/telemetry.local.json` ciktisindan oku.",
    "- **Yasa 40 (4-Katmanli Bellek):** Durum: `var/state/WORLD_STATE.md` | Tercihler: `var/memory/preferences.md` | Dersler: `var/memory/lessons.md` (`linix learn`) | Deneyler: `var/memory/experiments.md`.",
    "- **Yasa 45 (Model, Efor, Kota & Swarm):** Goreve gore `linix_os` MCP (`linix_recommend_model`, `linix_quota_status`) ile 5 kademeli efor (`minimal|low|medium|high|xhigh`) sec. Kisisel sinir modelleri (`neon/carbon/helium/hydrogen`) otomasyonda kullanma. Paralel islerde dosya siniri veya `git worktree` izolasyonu zorunlu.",
    "",
    "## Zorunlu Arac/Beceri Tetikleyicileri",
    "- UI / Web / TUI / Tasarim -> `linix-31-client-ui-craft` + `linix-64-creative-visual-design`",
    "- Rust / Sistem / OS -> `linix-21-sys-platform-native` / `linix-20-os-kernel-baremetal`",
    "- Guvenlik / Denetim -> `linix-70-sec-verification-redblue`",
    "- Model / Kota / Proje Studyosu -> `linix_os` MCP (`linix_recommend_model`, `linix_quota_status`, `linix_project_studio`)",
    "- Derin Arastirma -> `linix-01-research-radar` + `context7` / `exa` / `arxiv`",
    "",
    f"## Etkin Yuklu Moduller ({len(mods)})",
] + mod_short) + "\n"

# Windsurf 6000 karakter sinirina uygun ekstra kompakt ozet
ws_compact = "\n".join([
    f"<!-- {MARKER} -->",
    f"# Linix-Computer v3.1 (Nesil: {gen_id} | {preset} | {len(mods)} Modul)",
    f"Tam kaynak: {repo_posix}/kernel/ | Beceriler: linix-*",
    "- Yasa 00: Turkce yanit ver. Tek kaynak system.toml. Anti-bloat, AI-slop yasak.",
    "- Yasa 02 [P0]: Cok maddeli mesajlari cumle-cumle ayristir; topaklama yapma; koda dokunmadan once kisa Playback + hizalanma yap.",
    "- Yasa 05: FHS tertibi; sahipsiz dosya birakma; projeler projects/<kat>/<id>/, dallar var/worktrees/ altinda.",
    "- Yasa 10: Sifir sir; .env* okuma/yazdirma; ozel IP yazma; gates.toml icin onay al.",
    "- Yasa 20: Surum/API uydurma; context7/fetch ile dogrula; Hold araclari secme.",
    "- Yasa 25: 5-eksenli derinlik; gorsel/UI islerinde CR-64 + SW-31 oku, koddan once onizleme sun, PNG render denetimi yap.",
    "- Yasa 30: Sozlesme kilitle, Red->Green TDD, test hilesi yasak, Ucler Kurali + Diff-Trim + Build-vs-Reuse, yalnizca kanitli [P0] durdurur.",
    "- Yasa 35: Canli saat/cihaz/RAM icin linix telemetry kullan.",
    "- Yasa 40: Hafiza dosyalari var/state/WORLD_STATE.md ve var/memory/ altinda.",
    "- Yasa 45: Model/efor/kota icin linix_os MCP kullan; neon/carbon/helium/hydrogen otomasyonda koru.",
    f"- Moduller ({len(mods)}): " + ", ".join(mods),
]) + "\n"

hdir = gen_dir / "harnesses"
for rel, txt in [
    ("antigravity/GEMINI.md", l0_rules),
    ("claude/CLAUDE.md", l0_rules),
    ("codex/AGENTS.md", l0_rules),
    ("opencode/AGENTS.md", l0_rules),
    ("gemini-cli/GEMINI.md", l0_rules),
    ("cursor/rules/linix-kernel.mdc", f"---\ndescription: Linix-Computer v3.1 Cekirdek Anayasasi\nalwaysApply: true\n---\n\n{l0_rules}"),
    ("windsurf/.windsurfrules", ws_compact),
    ("cline/.clinerules/00-linix-kernel.md", l0_rules),
    ("roo-code/.roo/rules/00-linix-kernel.md", l0_rules),
    ("github-copilot/copilot-instructions.md", l0_rules),
    ("zed/.rules", l0_rules),
    ("aider/CONVENTIONS.md", l0_rules),
    ("goose/.goosehints", l0_rules),
    ("crush/CRUSH.md", l0_rules),
    ("generic-markdown/SYSTEM_BUNDLE.md", full_bundle),
    ("generic-markdown/.cursorrules", l0_rules),
]:
    fp = hdir / rel
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(txt, encoding="utf-8", newline="\n")

# ChatGPT custom instructions (satir sinirinda bolme)
compact_lines = [ln for ln in re.sub(r"(?m)^#+\s*", "", l0_rules.replace("**", "").replace("`", "")).splitlines() if ln.strip() and not ln.startswith("<!--")]
b1, b2, l1, l2 = [], [], 0, 0
for cln in compact_lines:
    if l1 + len(cln) + 1 <= 1450:
        b1.append(cln); l1 += len(cln) + 1
    elif l2 + len(cln) + 1 <= 1450:
        b2.append(cln); l2 += len(cln) + 1
(hdir / "codex" / "chatgpt-custom-instructions-1.txt").write_text("\n".join(b1) + "\n", encoding="utf-8", newline="\n")
(hdir / "codex" / "chatgpt-custom-instructions-2.txt").write_text(("\n".join(b2) if b2 else f"Aktif profil: {preset}") + "\n", encoding="utf-8", newline="\n")

def_effort = str((models_cfg.get("active_selection") or {}).get("workhorse_effort") or "medium")
(hdir / "antigravity" / "plugin" / "plugin.json").write_text(json.dumps({
    "name": "linix-computer",
    "displayName": f"Linix-Computer Declarative OS ({gen_id})",
    "version": str((sys_cfg.get("system") or {}).get("version", "3.1.0")),
    "description": "Linix-Computer v3.1 FHS agac tertibi, 27 modul, canli MCP model-kota ve proje fabrikasi nesil paketi.",
    "author": "linix-computer",
}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
(hdir / "aider" / ".aider.conf.yml").write_text(f"# {MARKER}\nread:\n  - CONVENTIONS.md\nreasoning-effort: {def_effort}\nauto-commits: false\n", encoding="utf-8", newline="\n")

# 3. Hedefe Ozel MCP Semalari
ag_mcp, gcli_mcp, ws_mcp, cl_mcp, oc_mcp, zed_mcp = {}, {}, {}, {}, {}, {}
cx_lines = [f'model_reasoning_effort = "{def_effort}"', ""]
goose_lines = [f"# {MARKER}", "extensions:"]
active_mcp_names = []

for sec in sorted(mcp_cfg.keys()):
    if not sec.startswith("mcp."): continue
    name = sec.split(".", 1)[1]
    e = mcp_cfg[sec]
    scope = e.get("scope", "")
    inc = (scope == "core" and (sys_cfg.get("extensions") or {}).get("enable_core_mcp", True)) or (
        scope == "module" and (sys_cfg.get("extensions") or {}).get("enable_module_mcp", True)
        and bool(enabled_mods.intersection(e.get("activation_modules") or []))
    )
    if not inc: continue
    tr = e.get("transport", "")
    if tr == "http":
        url = e["url"]
        ag_mcp[name] = {"url": url}
        gcli_mcp[name] = {"httpUrl": url}
        ws_mcp[name] = {"serverUrl": url}
        cl_mcp[name] = {"type": "http", "url": url}
        oc_mcp[name] = {"type": "remote", "url": url, "enabled": True}
        zed_mcp[name] = {"url": url}
        cx_lines += [f"[mcp_servers.{name}]", f'url = "{url}"', ""]
        goose_lines += [f"  {name}:", f"    name: {name}", "    type: streamable_http", f'    uri: "{url}"', "    enabled: true"]
        active_mcp_names.append(name)
    else:
        if tr == "linix_local_python":
            cmd_s = py_exe
            args_a = [(root / e["script"]).as_posix()]
        elif tr == "stdio":
            cmd_s = e["command"]
            args_a = list(e.get("args") or [])
        elif tr == "stdio_env_optional" and e.get("required_env") and os.environ.get(e["required_env"]):
            cmd_s = e["command"]
            args_a = list(e.get("args") or [])
        else:
            continue
        ag_mcp[name] = {"command": cmd_s, "args": args_a}
        gcli_mcp[name] = {"command": cmd_s, "args": args_a}
        ws_mcp[name] = {"command": cmd_s, "args": args_a}
        cl_mcp[name] = {"type": "stdio", "command": cmd_s, "args": args_a}
        oc_mcp[name] = {"type": "local", "command": [cmd_s] + args_a, "enabled": True}
        zed_mcp[name] = {"command": {"path": cmd_s, "args": args_a}}
        q_args = ", ".join(json.dumps(a) for a in args_a)
        cx_lines += [f"[mcp_servers.{name}]", f"command = {json.dumps(cmd_s)}", f"args = [{q_args}]", ""]
        goose_lines += [f"  {name}:", f"    name: {name}", "    type: stdio", f"    cmd: {json.dumps(cmd_s)}", f"    args: [{q_args}]", "    enabled: true"]
        active_mcp_names.append(name)

std_txt = json.dumps({"mcpServers": ag_mcp}, indent=2) + "\n"
for rel in ("antigravity/plugin/mcp_config.json", "cursor/mcp.json", "cline/cline_mcp_settings.json", "roo-code/.roo/mcp.json"):
    (hdir / rel).write_text(std_txt, encoding="utf-8", newline="\n")
(hdir / "gemini-cli" / "settings.json").write_text(json.dumps({"mcpServers": gcli_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "windsurf" / "mcp_config.json").write_text(json.dumps({"mcpServers": ws_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "claude" / "mcpServers.json").write_text(json.dumps({"mcpServers": cl_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "github-copilot" / "vscode-mcp.json").write_text(json.dumps({"servers": cl_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "opencode" / "opencode.json").write_text(json.dumps({"$schema": "https://opencode.ai/config.json", "mcp": oc_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "crush" / ".crush.json").write_text(json.dumps({"$schema": "https://charm.land/crush.json", "mcp": cl_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "zed" / "zed-context-servers.json").write_text(json.dumps({"context_servers": zed_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")
(hdir / "goose" / "goose-mcp.yaml").write_text("\n".join(goose_lines) + "\n", encoding="utf-8", newline="\n")
(hdir / "codex" / "config.toml").write_text("\n".join(cx_lines) + "\n", encoding="utf-8", newline="\n")

# 4. 27 Modul Ajanlari ve Becerileri (Antigravity, Claude, Codex, OpenCode agents/, Copilot .agent.md, Roo .roomodes)
def parse_fm(raw_text):
    norm = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    if norm.startswith("---\n"):
        parts = norm.split("\n---\n", 1)
        if len(parts) == 2:
            meta = {}
            for fln in parts[0][4:].splitlines():
                fm_m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", fln)
                if fm_m:
                    k, v = fm_m.group(1), fm_m.group(2).strip()
                    if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
                        v = v[1:-1].replace('\\"', '"').replace('\\\\', '\\')
                    elif len(v) >= 2 and v[0] == "'" and v[-1] == "'":
                        v = v[1:-1]
                    meta[k] = v
            return meta, parts[1].lstrip("\n")
    return {}, norm

(hdir / "opencode" / "agents").mkdir(parents=True, exist_ok=True)
(hdir / "github-copilot" / "agents").mkdir(parents=True, exist_ok=True)
roo_modes = []

# 4a. Tum etkin modullerin becerileri (SKILL.md - Progressive Disclosure)
for m in mods:
    sk_raw = (root / "modules" / m / "SKILL.md").read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("../../usr/", f"{repo_posix}/usr/")
    for sk_root in ("antigravity/skills", "claude/skills", "codex/skills"):
        sd = hdir / sk_root / f"linix-{m}"
        sd.mkdir(parents=True, exist_ok=True)
        (sd / "SKILL.md").write_text(sk_raw, encoding="utf-8", newline="\n")

# 4b. 5 Keskin Cekirdek Alt-Ajan (etc/agents/*.md -> dusuk onyukleme tokeni + kor denetci)
core_agents_dir = root / "etc" / "agents"
for af in sorted(core_agents_dir.glob("*.md")) if core_agents_dir.exists() else []:
    ag_raw = af.read_text(encoding="utf-8-sig")
    fm_meta, body = parse_fm(ag_raw)
    aname = str(fm_meta.get("name") or f"linix-{af.stem}")
    desc = str(fm_meta.get("description", ""))
    desc_esc = desc.replace("\\", "\\\\").replace('"', '\\"')
    tier = str(fm_meta.get("tier") or "workhorse")
    t_sec = models_cfg.get(f"tiers.{tier}") or {}
    effort = str(fm_meta.get("effort") or t_sec.get("default_effort") or "medium")
    ro = str(fm_meta.get("read_only", "false")).lower() == "true"
    max_t = int(fm_meta.get("max_turns") or 25)
    claude_m = str(t_sec.get("claude_mapping") or "sonnet")
    oc_m = str(t_sec.get("opencode_mapping") or "")

    ag_tools = "[read_file, search_web]" if ro else "[read_file, edit_file, write_file, run_command, manage_task, search_web]"
    (hdir / "antigravity" / "plugin" / "agents" / f"{aname}.md").write_text(
        f'---\nname: {aname}\ndescription: "{desc_esc}"\nsubagent: true\nmainAgent: false\ntools: {ag_tools}\n---\n<!-- {MARKER} | tier={tier} | recommended_effort={effort} -->\n\n{body}',
        encoding="utf-8", newline="\n",
    )
    cl_extra = "tools: Read, Grep, Glob, WebSearch, WebFetch\ndisallowedTools: Write, Edit, Bash\n" if ro else ""
    (hdir / "claude" / "agents" / f"{aname}.md").write_text(
        f'---\nname: {aname}\ndescription: "{desc_esc}"\nmodel: {claude_m}\nmaxTurns: {max_t}\n{cl_extra}---\n<!-- {MARKER} | tier={tier} | recommended_effort={effort} -->\n\n{body}',
        encoding="utf-8", newline="\n",
    )
    oc_model_ln = f"model: {oc_m}\n" if oc_m else ""
    oc_perm = "permission:\n  edit: deny\n  bash: deny\n" if ro else ""
    (hdir / "opencode" / "agents" / f"{aname}.md").write_text(
        f'---\ndescription: "{desc_esc}"\nmode: subagent\n{oc_model_ln}{oc_perm}---\n<!-- {MARKER} | recommended_effort={effort} -->\n\n{body}',
        encoding="utf-8", newline="\n",
    )
    cop_tools = "tools: ['search', 'fetch']\n" if ro else ""
    (hdir / "github-copilot" / "agents" / f"{aname}.agent.md").write_text(
        f'---\ndescription: "{desc_esc}"\n{cop_tools}---\n<!-- {MARKER} | tier={tier} | effort={effort} -->\n\n{body}',
        encoding="utf-8", newline="\n",
    )
    roo_modes.append({
        "slug": aname,
        "name": f"Linix {af.stem.upper()} ({tier}#{effort})",
        "roleDefinition": desc,
        "groups": ["read", "browser", "mcp"] if ro else ["read", "edit", "command", "browser", "mcp"],
    })

(hdir / "roo-code" / ".roomodes").write_text(json.dumps({"customModes": roo_modes}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

# 5. system.lock.json & generation.json & current.json
files = {}
targets = [p for p in (root / "system.toml", root / "mise.toml", root / "linix", root / "linix.cmd") if p.exists()]
for sub in ("boot", "kernel", "etc", "ext", "harnesses", "modules", "pkg", "projects", "repos", "workflows", "sbin", "tests", ".github"):
    b = root / sub
    if b.exists():
        for f in sorted(b.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith((".local.toml", ".tmp", ".pyc")):
                targets.append(f)
for f in sorted(targets, key=lambda x: x.relative_to(root).as_posix()):
    rel = f.relative_to(root).as_posix()
    norm = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
    files[rel] = hashlib.sha256(norm.encode("utf-8")).hexdigest()
lock_txt = json.dumps({"schema_version":"3.1","system_name":"linix-computer","generation":gen_id,"active_preset":preset,"enabled_modules":mods,"files":files}, indent=2, ensure_ascii=False) + "\n"
(root / "system.lock.json").write_text(lock_txt, encoding="utf-8", newline="\n")
(gen_dir / "system.toml.snapshot").write_text((root / "system.toml").read_text(encoding="utf-8-sig"), encoding="utf-8", newline="\n")
(gen_dir / "system.lock.snapshot.json").write_text(lock_txt, encoding="utf-8", newline="\n")
import shutil as _sh, subprocess as _sp
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
_sha = _sp.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
(gen_dir / "generation.json").write_text(json.dumps({"generation_id":gen_id,"git_commit":_sha,"created_at":now,"preset":preset,"enabled_modules":mods,"active_mcp":active_mcp_names}, indent=2) + "\n", encoding="utf-8", newline="\n")
_all_gens = sorted([d for d in (root / "var" / "generations").glob("gen-*") if d.is_dir()])
for _old_g in _all_gens[:-10]:
    _sh.rmtree(_old_g, ignore_errors=True)
if mode == "switch":
    cp = root / "var" / "generations" / "current.json"
    prev, hist = "", []
    if cp.exists():
        old = json.loads(cp.read_text(encoding="utf-8-sig"))
        prev = old.get("current_generation", "")
        for h in old.get("history", []):
            if h and h not in hist:
                hist.append(h)
    if gen_id not in hist:
        hist.append(gen_id)
    cp.write_text(json.dumps({"current_generation":gen_id,"previous_generation":prev,"preset":preset,"module_count":len(mods),"enabled_modules":mods,"updated_at":now,"history":hist}, indent=2) + "\n", encoding="utf-8", newline="\n")
PY
  cmd_telemetry 1

  if [[ "$mode" == "switch" && "$apply_global" -eq 0 && -z "$home_override" && "${LINIX_TEST_LOCAL_ONLY:-0}" != "1" ]]; then
    if grep -Eq '^isolation_mode[[:space:]]*=[[:space:]]*"global"' "${REPO_ROOT}/system.toml" || [[ -f "${REPO_ROOT}/var/generations/active-links.local.json" ]]; then
      apply_global=1
    fi
  fi

  if [[ "$apply_global" -eq 1 ]]; then
    local eff_home="${home_override:-$HOME}"
    local is_sandbox=0
    [[ -n "$home_override" ]] && is_sandbox=1
    local bdir="${REPO_ROOT}/var/backups/$(date +%Y%m%d-%H%M%S)"
    mkdir -p "$bdir" "${eff_home}/.local/bin"

    local has_claude=0 has_codex=0 has_opencode=0 has_gemini=0 has_shared=0
    if [[ -d "${eff_home}/.claude" ]] || { [[ "$is_sandbox" -eq 0 ]] && command -v claude >/dev/null 2>&1; }; then has_claude=1; fi
    if [[ -d "${eff_home}/.codex" ]] || { [[ "$is_sandbox" -eq 0 ]] && command -v codex >/dev/null 2>&1; }; then has_codex=1; fi
    if [[ -d "${eff_home}/.config/opencode" ]] || { [[ "$is_sandbox" -eq 0 ]] && command -v opencode >/dev/null 2>&1; }; then has_opencode=1; fi
    if [[ -d "${eff_home}/.gemini" ]] || { [[ "$is_sandbox" -eq 0 ]] && { command -v agy >/dev/null 2>&1 || command -v gemini >/dev/null 2>&1; }; }; then has_gemini=1; fi
    if [[ "$has_claude" -eq 1 || "$has_codex" -eq 1 || "$has_opencode" -eq 1 || "$has_gemini" -eq 1 || -d "${eff_home}/.agents" ]]; then has_shared=1; fi

    if [[ -d "${eff_home}/.gemini/config/plugins/ai-config" ]]; then
      mv "${eff_home}/.gemini/config/plugins/ai-config" "${bdir}/retired-plugin-ai-config"
    fi

    if [[ "$has_claude" -eq 1 ]]; then
      mkdir -p "${eff_home}/.claude/agents" "${eff_home}/.claude/skills"
      [[ -f "${eff_home}/.claude/CLAUDE.md" ]] && cp -p "${eff_home}/.claude/CLAUDE.md" "${bdir}/CLAUDE.md.bak" || true
      rm -f "${eff_home}/.claude/agents"/linix-*.md
      rm -rf "${eff_home}/.claude/skills"/linix-*
      cp -f "${gen_dir}/harnesses/claude/CLAUDE.md" "${eff_home}/.claude/CLAUDE.md"
      cp -f "${gen_dir}/harnesses/claude/agents"/linix-*.md "${eff_home}/.claude/agents/"
      cp -R "${gen_dir}/harnesses/claude/skills"/linix-* "${eff_home}/.claude/skills/"
      if has_real_python3; then
        [[ -f "${eff_home}/.claude.json" ]] && cp -p "${eff_home}/.claude.json" "${bdir}/claude.json.bak" || true
        "$PY_BIN" - "${eff_home}/.claude.json" "${gen_dir}/harnesses/claude/mcpServers.json" <<'PY'
import json, pathlib, sys
dst, src_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
src = json.loads(src_p.read_text(encoding="utf-8-sig"))
cur = json.loads(dst.read_text(encoding="utf-8-sig")) if dst.exists() else {}
m = dict(cur.get("mcpServers") or {})
m.update(src.get("mcpServers") or {})
cur["mcpServers"] = m
dst.write_text(json.dumps(cur, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
PY
      fi
    fi

    if [[ "$has_codex" -eq 1 ]]; then
      mkdir -p "${eff_home}/.codex"
      [[ -f "${eff_home}/.codex/AGENTS.md" ]] && cp -p "${eff_home}/.codex/AGENTS.md" "${bdir}/codex-AGENTS.md.bak" || true
      [[ -f "${eff_home}/.codex/config.toml" ]] && cp -p "${eff_home}/.codex/config.toml" "${bdir}/codex-config.toml.bak" || true
      cp -f "${gen_dir}/harnesses/codex/AGENTS.md" "${eff_home}/.codex/AGENTS.md"
      if has_real_python3; then
        "$PY_BIN" - "${eff_home}/.codex/config.toml" "${gen_dir}/harnesses/codex/config.toml" <<'PY'
import pathlib, re, sys
dst, src = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
begin, end = "# >>> linix-computer managed mcp >>>", "# <<< linix-computer managed mcp <<<"
cur = dst.read_text(encoding="utf-8-sig") if dst.exists() else ""
cur = re.sub(r"(?s)\n?# >>> ai-config .*?# <<< ai-config <<<\n?", "\n", cur)
cur = re.sub(r"(?s)\n?" + re.escape(begin) + r".*?" + re.escape(end) + r"\n?", "\n", cur).strip()
raw_src = src.read_text(encoding="utf-8-sig")
root_eff, table_lines, in_tbl = "", [], False
for ln in raw_src.splitlines():
    if re.match(r"^\s*\[", ln): in_tbl = True
    if not in_tbl and re.match(r"^\s*model_reasoning_effort\s*=", ln):
        root_eff = ln.strip()
    elif in_tbl:
        table_lines.append(ln)
has_root_eff = False
for ln in cur.splitlines():
    if re.match(r"^\s*\[", ln): break
    if re.match(r"^\s*model_reasoning_effort\s*=", ln):
        has_root_eff = True; break
if root_eff and not has_root_eff:
    cur = f"{root_eff}\n{cur}" if cur else root_eff
block = f"{begin}\n" + "\n".join(table_lines).strip() + f"\n{end}"
dst.write_text((f"{cur}\n\n{block}\n" if cur else f"{block}\n"), encoding="utf-8", newline="\n")
PY
      fi
    fi

    if [[ "$has_opencode" -eq 1 ]]; then
      mkdir -p "${eff_home}/.config/opencode/agents"
      [[ -f "${eff_home}/.config/opencode/AGENTS.md" ]] && cp -p "${eff_home}/.config/opencode/AGENTS.md" "${bdir}/opencode-AGENTS.md.bak" || true
      rm -f "${eff_home}/.config/opencode/agent"/linix-*.md "${eff_home}/.config/opencode/agents"/linix-*.md
      cp -f "${gen_dir}/harnesses/opencode/AGENTS.md" "${eff_home}/.config/opencode/AGENTS.md"
      cp -f "${gen_dir}/harnesses/opencode/agents"/linix-*.md "${eff_home}/.config/opencode/agents/"
      if has_real_python3; then
        [[ -f "${eff_home}/.config/opencode/opencode.json" ]] && cp -p "${eff_home}/.config/opencode/opencode.json" "${bdir}/opencode.json.bak" || true
        "$PY_BIN" - "${eff_home}/.config/opencode/opencode.json" "${gen_dir}/harnesses/opencode/opencode.json" <<'PY'
import json, pathlib, sys
dst, src_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
src = json.loads(src_p.read_text(encoding="utf-8-sig"))
cur = json.loads(dst.read_text(encoding="utf-8-sig")) if dst.exists() else {"$schema": "https://opencode.ai/config.json"}
m = dict(cur.get("mcp") or {})
m.update(src.get("mcp") or {})
cur["mcp"] = m
dst.write_text(json.dumps(cur, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
PY
      fi
    fi

    if [[ "$has_gemini" -eq 1 ]]; then
      mkdir -p "${eff_home}/.gemini/config/plugins/linix-computer/agents"
      [[ -f "${eff_home}/.gemini/GEMINI.md" ]] && cp -p "${eff_home}/.gemini/GEMINI.md" "${bdir}/GEMINI.md.bak" || true
      rm -f "${eff_home}/.gemini/config/plugins/linix-computer/agents"/linix-*.md
      cp -f "${gen_dir}/harnesses/antigravity/GEMINI.md" "${eff_home}/.gemini/GEMINI.md"
      cp -f "${gen_dir}/harnesses/antigravity/plugin/plugin.json" "${eff_home}/.gemini/config/plugins/linix-computer/plugin.json"
      cp -f "${gen_dir}/harnesses/antigravity/plugin/mcp_config.json" "${eff_home}/.gemini/config/plugins/linix-computer/mcp_config.json"
      cp -f "${gen_dir}/harnesses/antigravity/plugin/agents"/linix-*.md "${eff_home}/.gemini/config/plugins/linix-computer/agents/"
      if has_real_python3; then
        "$PY_BIN" - "${eff_home}/.gemini/config/plugins" <<'PY'
import json, pathlib, sys
proot = pathlib.Path(sys.argv[1])
already = set()
for d in proot.iterdir():
    if d.is_dir() and d.name != "linix-computer":
        mf = d / "mcp_config.json"
        if mf.exists():
            try:
                already.update((json.loads(mf.read_text(encoding="utf-8-sig")).get("mcpServers") or {}).keys())
            except Exception:
                pass
target = proot / "linix-computer" / "mcp_config.json"
if target.exists():
    obj = json.loads(target.read_text(encoding="utf-8-sig"))
    filtered = {k: v for k, v in (obj.get("mcpServers") or {}).items() if k == "linix_os" or k not in already}
    target.write_text(json.dumps({"mcpServers": filtered}, indent=2) + "\n", encoding="utf-8", newline="\n")
PY
      fi
    fi

    if [[ "$has_shared" -eq 1 ]]; then
      mkdir -p "${eff_home}/.agents/skills"
      rm -rf "${eff_home}/.agents/skills"/linix-*
      cp -R "${gen_dir}/harnesses/antigravity/skills"/linix-* "${eff_home}/.agents/skills/"
    fi

    if [[ -d "${eff_home}/.cursor" ]]; then
      mkdir -p "${eff_home}/.cursor/rules"
      cp -f "${gen_dir}/harnesses/cursor/rules/linix-kernel.mdc" "${eff_home}/.cursor/rules/linix-kernel.mdc"
    fi
    if [[ -d "${eff_home}/.codeium/windsurf" ]]; then
      mkdir -p "${eff_home}/.codeium/windsurf/memories"
      cp -f "${gen_dir}/harnesses/windsurf/.windsurfrules" "${eff_home}/.codeium/windsurf/memories/global_rules.md"
    fi
    if [[ -d "${eff_home}/.config/goose" ]]; then
      cp -f "${gen_dir}/harnesses/goose/.goosehints" "${eff_home}/.config/goose/.goosehints"
    fi

    cat > "${eff_home}/.local/bin/linix" <<EOF
#!/usr/bin/env bash
exec bash "${REPO_ROOT}/sbin/linixctl.sh" "\$@"
EOF
    chmod +x "${eff_home}/.local/bin/linix"
    if [[ "$is_sandbox" -eq 0 ]] && has_real_python3; then
      "$PY_BIN" - "${REPO_ROOT}/var/generations/active-links.local.json" "$gen_id" "$eff_home" <<'PY'
import datetime, json, pathlib, sys
p, gen_id, h = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
p.write_text(json.dumps({"generation": gen_id, "home_root": h, "updated_at": now}, indent=2) + "\n", encoding="utf-8", newline="\n")
PY
    fi
    echo "Kuresel ajan hedefleri (Sifir-Cop HOME + 5 cekirdek ajan + 27 beceri + linix_os MCP) ${gen_id} nesline baglandi (${eff_home})."
  fi
  echo "Tamamlandi (${mode}): ${gen_id} (Profil: ${preset})"
}

cmd_radar_audit() {
  local strict_mode=0
  [[ "${1:-}" == "--strict" || "${1:-}" == "-Strict" ]] && strict_mode=1
  echo "=== LINIX-COMPUTER TEKNOLOJI RADARI, BAYATLAMA VE 27-MODUL KOR NOKTA DENETIMI (BASH) ==="
  local rroot="${REPO_ROOT}/usr/share/radar"
  [[ -f "${rroot}/index.toml" ]] || { echo "HATA: usr/share/radar/index.toml eksik!" >&2; exit 1; }
  local today total=0 fresh=0 stale=0 errs=0
  today="$(date +%Y-%m-%d)"
  for q in techniques platforms tools languages-and-frameworks; do
    [[ -d "${rroot}/${q}" ]] || { echo "HATA: usr/share/radar/${q} dizini eksik!" >&2; errs=$((errs+1)); continue; }
    for tf in "${rroot}/${q}"/*.toml; do
      [[ -f "$tf" ]] || continue
      total=$((total+1))
      for rk in id title quadrant ring verified_version spdx_license exit_cost review_due_date rationale; do
        grep -Eq "^${rk}[[:space:]]*=" "$tf" || { echo "HATA: ${q}/$(basename "$tf") icinde '${rk}' eksik" >&2; errs=$((errs+1)); }
      done
      local due
      due="$(awk -F'"' '/^review_due_date[[:space:]]*=/ {print $2; exit}' "$tf")"
      if [[ -n "$due" && "$due" < "$today" ]]; then
        stale=$((stale+1))
        echo "  [BAYAT] $(basename "$tf") (vade: ${due})"
      else
        fresh=$((fresh+1))
      fi
    done
  done
  local covered=0
  for code in 00 01 10 11 12 13 20 21 30 31 32 40 50 60 61 62 63 64 65 66 67 70 71 80 81 82 83; do
    if grep -Eq "\*\*${code}[[:space:]]*·" "${rroot}/2026-SOTA-MATRISI.md"; then
      covered=$((covered+1))
    else
      echo "HATA: 2026-SOTA-MATRISI.md icinde modul ${code} eksik!" >&2
      errs=$((errs+1))
    fi
  done
  echo "  Radar TOML Kayitlari : ${total} toplam (${fresh} taze | ${stale} bayat)"
  echo "  27-Modul Kor Nokta   : ${covered}/27 disiplin kapsaniyor"
  [[ "$errs" -eq 0 ]] || exit 1
  if [[ "$strict_mode" -eq 1 && "$stale" -gt 0 ]]; then
    echo "HATA (--strict): ${stale} bayat radar kaydi var." >&2
    exit 1
  fi
  echo "RADAR VE KOR NOKTA DENETIMI GECTI (BASH): 27/27 disiplin tam kapsamda."
}

cmd_migrate() {
  echo "=== LINIX-COMPUTER v3.1 SEMA MIGRASYON MOTORU (BASH) ==="
  rm -f "${REPO_ROOT}/etc/themes.toml" "${REPO_ROOT}/etc/models.toml" "${REPO_ROOT}/etc/accounts.toml" "${REPO_ROOT}/etc/swarm.toml"
  if has_real_python3; then
    "$PY_BIN" - "$REPO_ROOT" <<'PY'
import datetime, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
sp = root / "var" / "state" / "applied-migrations.json"
applied = []
if sp.exists():
    try:
        applied = list(json.loads(sp.read_text(encoding="utf-8-sig")).get("applied") or [])
    except Exception:
        pass
mdir = root / "sbin" / "migrations"
new_c = 0
if mdir.exists():
    for mf in sorted(mdir.glob("*.md")):
        if mf.stem not in applied:
            applied.append(mf.stem)
            new_c += 1
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
sp.parent.mkdir(parents=True, exist_ok=True)
sp.write_text(json.dumps({"schema_version": "3.1", "updated_at": now, "applied": applied}, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"Migrasyon durumu guncel: {len(applied)} toplam ({new_c} yeni)")
PY
  fi
}

cmd_dotfiles() {
  echo "=== LINIX-COMPUTER GELISTIRICI ORTAMI (DOTFILES) SALT-OKUNUR FARK PLANI (BASH) ==="
  awk -F'"' '
    { sub(/\r$/, "") }
    /^\[dotfiles\./ {
      if (id != "") printf "  [%-11s] -> sablon=%-40s | hedef=%s\n", id, tpl, tgt
      id = $0; sub(/^\[dotfiles\./, "", id); sub(/\]$/, "", id); tpl=""; tgt=""
    }
    /^template[[:space:]]*=/ { tpl = $2 }
    /^target_linux[[:space:]]*=/ { tgt = $2 }
    END { if (id != "") printf "  [%-11s] -> sablon=%-40s | hedef=%s\n", id, tpl, tgt }
  ' "${REPO_ROOT}/etc/dotfiles/manifest.toml"
}

cmd_upgrade() {
  local offline=0
  local force_global=0
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --offline|-Offline) offline=1 ;;
      --global|-Global) force_global=1 ;;
    esac
    shift || true
  done
  echo "=== LINIX-COMPUTER v3.1 OTONOM SISTEM GUNCELLEME MOTORU (BASH UPGRADE) ==="
  cmd_telemetry 1
  if [[ "$offline" -eq 0 ]] && command -v git >/dev/null 2>&1 && git -C "$REPO_ROOT" remote | grep -qx "origin"; then
    local dirty_non_gen
    dirty_non_gen="$(git -C "$REPO_ROOT" status --porcelain | grep -Ev '^[[:space:]]*[A-Z?]+[[:space:]]+(system\.lock\.json|var/generations/current\.json|var/state/applied-migrations\.json)$' || true)"
    if [[ -z "$dirty_non_gen" ]]; then
      git -C "$REPO_ROOT" checkout -- system.lock.json var/generations/current.json var/state/applied-migrations.json >/dev/null 2>&1 || true
      echo "[1/5] GitHub sistem yedeginden (origin/main) yeni evrimler cekiliyor..."
      git -C "$REPO_ROOT" pull --rebase origin main
    else
      echo "[1/5] Yerel bekleyen degisiklikler korunarak yerel kaynak uzerinden yukseltiliyor."
    fi
  else
    echo "[1/5] Cevrimdisi yukseltme modu: yerel kaynak kod kullaniliyor."
  fi
  echo "[2/5] Sema migrasyonlari kontrol ediliyor..."
  cmd_migrate
  echo "[3/5] Teknoloji radari bayatlama ve 27-modul kor nokta denetimi kosuluyor..."
  cmd_radar_audit
  local sw_args=()
  if [[ "$force_global" -eq 1 ]] || { [[ "${LINIX_TEST_LOCAL_ONLY:-0}" != "1" ]] && { grep -Eq '^isolation_mode[[:space:]]*=[[:space:]]*"global"' "${REPO_ROOT}/system.toml" || [[ -f "${REPO_ROOT}/var/generations/active-links.local.json" ]] || [[ -f "${HOME}/.local/bin/linix" ]]; }; }; then
    sw_args+=("--global")
  fi
  echo "[4/5] Yeni nesil derleniyor ve etkinlestiriliyor (${sw_args[*]:-self_contained})..."
  cmd_build_or_switch "switch" ${sw_args[@]+"${sw_args[@]}"}
  echo "[5/5] FHS Anti-Sprawl, skills-lock, SHA-256 kilit ve Gitleaks sir kapisi dogrulaniyor..."
  cmd_check
  echo "SISTEM YUKSELTME TAMAMLANDI (BASH)."
}

cmd_models() {
  local sub="${1:-list}"
  shift || true
  local mfile="${REPO_ROOT}/etc/models/registry.toml"
  local cache="${REPO_ROOT}/var/run/models-live.local.json"
  case "$sub" in
    sync)
      mkdir -p "${REPO_ROOT}/var/run"
      echo "Canli model katalogu ve benchmark kaynaklari cekiliyor..."
      if has_real_python3; then
        "$PY_BIN" - "$cache" <<'PY'
import datetime, json, pathlib, re, sys, urllib.request
def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "linix-computer/3.1"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.read().decode("utf-8")
    except Exception:
        return ""
raw_m = fetch("https://models.dev/api.json")
data = json.loads(raw_m) if raw_m else {}
provs = list(data.keys())
total = sum(len((data[p].get("models") or {})) for p in provs if isinstance(data.get(p), dict))
reasoning = sum(1 for p in provs if isinstance(data.get(p), dict) for _, mv in (data[p].get("models") or {}).items() if isinstance(mv, dict) and mv.get("reasoning"))
raw_s = fetch("https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json")
swe_n = len((json.loads(raw_s).get("leaderboards") or [])) if raw_s else 0
raw_a = fetch("https://raw.githubusercontent.com/Aider-AI/aider/main/aider/website/_data/polyglot_leaderboard.yml")
aider_n = len(re.findall(r"(?m)^\s*-\s*(?:model|dirname):", raw_a)) if raw_a else 0
snap = {"synced_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "provider_count": len(provs), "total_models": total, "reasoning_models": reasoning, "swebench_boards": swe_n, "aider_polyglot_rows": aider_n}
pathlib.Path(sys.argv[1]).write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"Canli model senkronu tamamlandi: {len(provs)} saglayici | {total} model | SWE-bench={swe_n} | Aider kayit={aider_n}")
PY
      fi
      ;;
    recommend)
      local task="${1:?Gorev aciklamasi gerekli}"
      local mod_id="${2:-}"
      local rec_mode="${3:-interactive}"
      if has_real_python3; then
        "$PY_BIN" - "${REPO_ROOT}/sbin/linix-mcp.py" "$task" "$mod_id" "$rec_mode" <<'PY'
import json, subprocess, sys
r = subprocess.run([sys.executable, sys.argv[1], "--cli", "linix_recommend_model", json.dumps({"task": sys.argv[2], "module_id": sys.argv[3], "mode": sys.argv[4]})], capture_output=True, text=True, check=True)
obj = json.loads(r.stdout)
print("=== LINIX v3.1 BENCHMARK + ALAN DESTEKLI MODEL VE EFOR ONERISI (BASH) ===")
print(f"  Gorev / Mod    : {obj['task']} [{obj['mode']}]")
print(f"  Onerilen Sinif : {obj['tier']} | Efor: {obj['effort']} -> {obj['recommended_model_with_effort']}")
print(f"  Gerekce        : {obj.get('rationale', '')}")
PY
      fi
      ;;
    set)
      local slot="${1:?Sinif gerekli (frontier|workhorse|fast|local_offline)}"
      local mval="${2:?Model gerekli}"
      local eval_eff="${3:-}"
      sed -i.bak "s|^${slot}_model = \"[^\"]*\"|${slot}_model = \"${mval}\"|" "$mfile" && rm -f "${mfile}.bak"
      if [[ -n "$eval_eff" ]]; then
        sed -i.bak "s|^${slot}_effort = \"[^\"]*\"|${slot}_effort = \"${eval_eff}\"|" "$mfile" && rm -f "${mfile}.bak"
      fi
      echo "Aktif model secimi guncellendi: ${slot} -> ${mval} ${eval_eff:+#$eval_eff}"
      ;;
    *)
      echo "=== LINIX-COMPUTER v3.1 CANLI MODEL VE 5-KADEMELI EFOR YONLENDIRICISI ==="
      awk -F'"' '
        /^frontier_model/  {fm=$2} /^frontier_effort/  {fe=$2}
        /^workhorse_model/ {wm=$2} /^workhorse_effort/ {we=$2}
        /^fast_model/      {sm=$2} /^fast_effort/      {se=$2}
        /^local_offline_model/ {lm=$2} /^local_offline_effort/ {le=$2}
        END {
          printf "  Frontier  (Mimari & Kanit)  : %s #%s\n", fm, fe
          printf "  Workhorse (Uretim & UI)     : %s #%s\n", wm, we
          printf "  Fast      (Izci & Tarama)   : %s #%s\n", sm, se
          printf "  Local GPU (Cevrimdisi/7x24) : %s #%s\n", lm, le
        }
      ' "$mfile"
      ;;
  esac
}

cmd_accounts() {
  echo "=== LINIX-COMPUTER SIFIR-SIR HESAP, CLI VE OTURUM KESFI (BASH) ==="
  for pair in "anthropic:claude:ANTHROPIC_API_KEY:.claude" "google:gemini:GEMINI_API_KEY:.gemini" "openai:codex:OPENAI_API_KEY:.codex" "opencode:opencode:OPENCODE_API_KEY:.local/share/opencode" "github:gh:GH_TOKEN:.config/gh" "ollama_local:ollama:OLLAMA_HOST:.ollama"; do
    IFS=':' read -r prov_id bin envk dirh <<< "$pair"
    local c="CLI=YOK" e="ENV=YOK" s="OTURUM=YOK" st="BAGLI DEGIL"
    command -v "$bin" >/dev/null 2>&1 && c="CLI=VAR"
    [[ -n "${!envk:-}" ]] && e="ENV=TANIMLI"
    [[ -d "${HOME}/${dirh}" ]] && s="OTURUM=VAR"
    [[ "$c" == "CLI=VAR" || "$e" == "ENV=TANIMLI" || "$s" == "OTURUM=VAR" ]] && st="HAZIR"
    printf '  [%-12s] %-12s | %s · %s · %s\n' "$prov_id" "$st" "$c" "$e" "$s"
  done
}

cmd_quota() {
  local sub="${1:-status}"
  shift || true
  if has_real_python3 && [[ "$sub" == "hit" || "$sub" == "reset" ]]; then
    "$PY_BIN" - "$REPO_ROOT" "$sub" "${1:-}" "${2:-60}" <<'PY'
import datetime, json, pathlib, sys
root, sub, prov, mins = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3].lower(), int(sys.argv[4] or 60)
qp = root / "var" / "run" / "quota.local.json"
qp.parent.mkdir(parents=True, exist_ok=True)
cd = json.loads(qp.read_text(encoding="utf-8-sig")).get("cooldowns", {}) if qp.exists() else {}
now = datetime.datetime.now(datetime.timezone.utc)
if sub == "hit" and prov:
    cd[prov] = (now + datetime.timedelta(minutes=mins)).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"Kota devre kesici aktif: '{prov}' {mins} dakika sogumaya alindi.")
elif sub == "reset":
    if not prov or prov == "all": cd = {}
    else: cd.pop(prov, None)
    print("Kota soguma sayaclari sifirlandi.")
qp.write_text(json.dumps({"updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "cooldowns": cd}, indent=2) + "\n", encoding="utf-8", newline="\n")
PY
  fi
  echo "=== LINIX-COMPUTER v3.1 GERCEK JSONL/SQLITE TOKEN MUHASEBESI VE KOTA SELALESI (BASH) ==="
  if has_real_python3; then
    "$PY_BIN" - "${REPO_ROOT}/sbin/linix-mcp.py" <<'PY'
import json, subprocess, sys
r = subprocess.run([sys.executable, sys.argv[1], "--cli", "linix_quota_status", "{}"], capture_output=True, text=True, check=True)
obj = json.loads(r.stdout)
for tid, u in (obj.get("usage") or {}).items():
    w5, w24 = u["window_5h"], u["window_24h"]
    print(f"  [{tid:<10}] 5s: in={w5['input_tokens']} out={w5['output_tokens']} token ({w5['turns']} tur) | 24s: in={w24['input_tokens']} out={w24['output_tokens']} ({w24['turns']} tur)")
print("  Korunan Kisisel Modeller  :", ", ".join(obj.get("protected_interactive_models") or []))
print("  Etkilesimli Kota Selalesi :", " -> ".join(obj.get("active_interactive_waterfall") or []))
print("  Otomasyon Kota Selalesi   :", " -> ".join(obj.get("active_automation_waterfall") or []))
PY
  else
    cmd_accounts
  fi
}

cmd_swarm() {
  local sub="${1:-status}"
  shift || true
  mkdir -p "${REPO_ROOT}/var/run/swarm"
  case "$sub" in
    topologies)
      echo "=== LINIX-COMPUTER v3.1 KARATAHTA + VAR/WORKTREES SWARM TOPOLOJILERI ==="
      grep -E '^\[topologies\.|^title[[:space:]]*=|^  "' "${REPO_ROOT}/etc/swarms/topologies.toml"
      ;;
    init)
      local topo="${1:?Topoloji gerekli}"
      local goal="${2:?Hedef gerekli}"
      local sid="swarm-$(date +%Y%m%d-%H%M%S)"
      local sdir="${REPO_ROOT}/var/run/swarm/${sid}"
      mkdir -p "$sdir"
      cat > "${sdir}/BOARD.md" <<EOF
# Swarm Karatahtası: ${sid}
- **Topoloji:** \`${topo}\`
- **Hedef:** ${goal}
- **Başlangıç:** $(date '+%Y-%m-%d %H:%M:%S')
EOF
      if has_real_python3; then
        "$PY_BIN" - "${sdir}/roster.json" "$sid" "$topo" "$goal" <<'PY'
import json, pathlib, sys
pathlib.Path(sys.argv[1]).write_text(
    json.dumps({"swarm_id": sys.argv[2], "topology": sys.argv[3], "goal": sys.argv[4], "state": "active"}, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8", newline="\n",
)
PY
      else
        cat > "${sdir}/roster.json" <<EOF
{"swarm_id":"${sid}","topology":"${topo}","goal":"$(printf '%s' "$goal" | sed 's/\\/\\\\/g; s/"/\\"/g')","state":"active"}
EOF
      fi
      echo "Swarm baslatildi: ${sid} (${sdir}/BOARD.md)"
      ;;
    post)
      local sid="${1:?swarm-id gerekli}"
      local role="${2:?rol gerekli}"
      local msg="${3:?mesaj gerekli}"
      [[ "$sid" =~ ^swarm-[A-Za-z0-9_-]{3,64}$ ]] || { echo "Gecersiz swarm_id (path traversal engellendi): ${sid}" >&2; exit 1; }
      local bp="${REPO_ROOT}/var/run/swarm/${sid}/BOARD.md"
      [[ -f "$bp" ]] || { echo "Swarm bulunamadi: ${sid}" >&2; exit 1; }
      printf -- '- `[%s] [%s]` %s\n' "$(date +%H:%M:%S)" "$role" "$msg" >> "$bp"
      echo "Karatahtaya islendi (${sid} / ${role})."
      ;;
    close)
      local sid="${1:?swarm-id gerekli}"
      [[ "$sid" =~ ^swarm-[A-Za-z0-9_-]{3,64}$ ]] || { echo "Gecersiz swarm_id (path traversal engellendi): ${sid}" >&2; exit 1; }
      local rp="${REPO_ROOT}/var/run/swarm/${sid}/roster.json"
      [[ -f "$rp" ]] || { echo "Swarm bulunamadi: ${sid}" >&2; exit 1; }
      sed -i.bak 's/"state":[[:space:]]*"active"/"state":"closed"/' "$rp" && rm -f "${rp}.bak"
      echo "Swarm kapatildi: ${sid}"
      ;;
    *)
      echo "=== AKTIF SWARM SURULERI ==="
      ls -1 "${REPO_ROOT}/var/run/swarm" 2>/dev/null || echo "  (aktif suru yok)"
      ;;
  esac
}

cmd_project() {
  local sub="${1:-list}"
  shift || true
  if [[ "$sub" == "capture" ]]; then
    cmd_capture
    return 0
  fi
  has_real_python3 || { echo "Python 3.8+ gerekli" >&2; exit 1; }
  "$PY_BIN" - "$REPO_ROOT" "$sub" "$@" <<'PY'
import datetime, fnmatch, hashlib, importlib.util, json, os, pathlib, re, shutil, sys
sys.dont_write_bytecode = True
root = pathlib.Path(sys.argv[1])
sub = sys.argv[2]
rest = sys.argv[3:]
MARKER = "GENERATED by linix-computer (linixctl) - elle duzenlemeyin; kaynak dosyalari duzenleyip './linix switch' calistirin."

spec = importlib.util.spec_from_file_location("linix_mcp", str(root / "sbin" / "linix-mcp.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def valid_owned_pattern(pat):
    raw = pat.replace("\\", "/").strip()
    if not raw or raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return False
    return ".." not in raw.split("/")

def glob_info(pat):
    n = pat.replace("\\", "/").strip().lower()
    while n.startswith("./"): n = n[2:]
    n = n.strip("/")
    if n in ("", "*", "**"): return n, "", True
    if n.endswith("/**"): return n, n[:-3].rstrip("/"), True
    for i, ch in enumerate(n):
        if ch in "*?[": return n, n[:i].rstrip("/"), True
    return n, n, False

def overlaps(g1, g2):
    n1, p1, w1 = glob_info(g1)
    n2, p2, w2 = glob_info(g2)
    if n1 == n2: return True
    if (w1 and p1 == "") or (w2 and p2 == ""): return True
    if w1 and (p2 == p1 or p2.startswith(p1 + "/")): return True
    if w2 and (p1 == p2 or p1.startswith(p2 + "/")): return True
    return fnmatch.fnmatch(n1, n2) or fnmatch.fnmatch(n2, n1)

def find_dossiers(flt=""):
    out = []
    proot = root / "projects"
    for cat in sorted(proot.iterdir()):
        if not cat.is_dir() or cat.name == "_blueprint": continue
        for pd in sorted(cat.iterdir()):
            if pd.is_dir() and (pd / "project.toml").exists():
                pc = mod.read_linix_toml(pd / "project.toml")
                pid = pc.get("project", {}).get("id", pd.name)
                if not flt or flt in (pid, pd.name):
                    out.append((cat.name, pid, pd, pc))
    return out

def audit_dir(dpath):
    errs = []
    pt, tt = dpath / "project.toml", dpath / "team.toml"
    if not pt.exists() or not tt.exists():
        return [f"Eksik project.toml veya team.toml: {dpath}"]
    pc, tc = mod.read_linix_toml(pt), mod.read_linix_toml(tt)
    pid = pc.get("project", {}).get("id", dpath.name)
    valid_mods = {d.name for d in (root / "modules").iterdir() if d.is_dir()}
    for m in pc.get("project", {}).get("modules") or []:
        if m not in valid_mods: errs.append(f"[{pid}] gecersiz modul: {m}")
    writers = []
    for sec, r in sorted(tc.items()):
        if not sec.startswith("roles."): continue
        rn = sec.split(".", 1)[1]
        if r.get("base_module") not in valid_mods:
            errs.append(f"[{pid}] roles.{rn} gecersiz base_module: {r.get('base_module')}")
        for g in r.get("owned_paths") or []:
            if not valid_owned_pattern(g):
                errs.append(f"[{pid}] roles.{rn} gecersiz/traversal owned_paths: {g}")
        if r.get("permission_mode", "workspace_only") != "read_only":
            for g in r.get("owned_paths") or []:
                writers.append((rn, g))
    for i in range(len(writers)):
        for j in range(i + 1, len(writers)):
            r1, g1 = writers[i]
            r2, g2 = writers[j]
            if r1 != r2 and overlaps(g1, g2):
                errs.append(f"[{pid}] Yazilabilir owned_paths cakismasi: {r1} ({g1}) <-> {r2} ({g2})")
    return errs

if sub == "list":
    print("=== LINIX-COMPUTER v3.1 KATEGORIK PROJE AGACI (/projects/) ===")
    for cat, pid, pd, pc in find_dossiers():
        p = pc.get("project", {})
        tc = mod.read_linix_toml(pd / "team.toml")
        rc = sum(1 for k in tc if k.startswith("roles."))
        print(f"  [{cat:<18}] {pid:<12} | preset={p.get('preset','growth'):<10} | {len(p.get('modules') or []):2d} modul · {rc:2d} ekip ajani | yol={p.get('live_rel_path','')}")
elif sub == "audit":
    override, flt, i = "", "", 0
    while i < len(rest):
        if rest[i] in ("-PathOverride", "--path-override") and i + 1 < len(rest):
            override = rest[i + 1]; i += 2
        else:
            flt = rest[i]; i += 1
    targets = [pathlib.Path(override)] if override else [pd for _, _, pd, _ in find_dossiers(flt)]
    if not targets and not override and not flt and (root / "projects" / "_blueprint" / "project.toml").exists():
        print("  [BILGI] Henuz kullanici projesi yok; _blueprint sablon sozlesmesi denetleniyor...")
        targets = [root / "projects" / "_blueprint"]
    if not targets:
        sys.stderr.write("Denetlenecek proje bulunamadi.\n"); sys.exit(1)
    bad = False
    for td in targets:
        es = audit_dir(td)
        if es:
            bad = True
            for e in es: print("  [HATA] ", e)
        else:
            print(f"  [GECTI] {td.name} ({td})")
    if bad: sys.exit(1)
elif sub == "init":
    if len(rest) < 2:
        sys.stderr.write("Kullanim: ./linix project init <kategori> <proje-id> [live-rel-path]\n"); sys.exit(1)
    cat, pid = rest[0].lower().strip(), rest[1].lower().strip()
    if not re.match(r"^[a-z0-9][a-z0-9_-]{1,48}$", cat) or not re.match(r"^[a-z0-9][a-z0-9_-]{1,48}$", pid):
        sys.stderr.write("Gecersiz kategori veya proje-id.\n"); sys.exit(1)
    rel_p = rest[2].replace("\\", "/").strip() if len(rest) >= 3 else f"../{pid}"
    dst = root / "projects" / cat / pid
    if (dst / "project.toml").exists():
        sys.stderr.write(f"Proje zaten mevcut: {dst}\n"); sys.exit(1)
    dst.mkdir(parents=True, exist_ok=True)
    bp = root / "projects" / "_blueprint"
    pt_txt = (bp / "project.toml").read_text(encoding="utf-8-sig")
    pt_txt = pt_txt.replace('id = "ornek-proje"', f'id = "{pid}"').replace('category = "systems"', f'category = "{cat}"').replace('live_rel_path = "../ornek-proje"', f'live_rel_path = "{rel_p}"').replace("wt/ornek-proje", f"wt/{pid}")
    (dst / "project.toml").write_text(pt_txt, encoding="utf-8", newline="\n")
    (dst / "team.toml").write_text((bp / "team.toml").read_text(encoding="utf-8-sig"), encoding="utf-8", newline="\n")
    for doc in ("01-VIZYON-VE-KAPSAM.md", "02-MIMARI-VE-SOZLESME.md", "03-TASARIM-SISTEMI.md", "04-DAG-GOREV-PLANI.toml"):
        if (bp / doc).exists():
            (dst / doc).write_text((bp / doc).read_text(encoding="utf-8-sig"), encoding="utf-8", newline="\n")
    (dst / "DURUM.md").write_text(f"# {pid} — Proje Durum Özeti\n\n- **Kategori:** {cat}\n- **Canlı Yol:** {rel_p}\n", encoding="utf-8", newline="\n")
    print(f"Yeni proje dosyasi olusturuldu: {dst}")
elif sub == "build":
    if not rest:
        sys.stderr.write("Kullanim: ./linix project build <proje-id> [--target-dir <klasor>] [--install-plugin]\n"); sys.exit(1)
    pid_arg = rest[0]
    target_override = ""
    install_plug = False
    i = 1
    while i < len(rest):
        if rest[i] in ("--target-dir", "-TargetDir") and i + 1 < len(rest):
            target_override = rest[i + 1]; i += 2
        elif rest[i] in ("--install-plugin", "-InstallPlugin"):
            install_plug = True; i += 1
        else:
            i += 1
    matches = find_dossiers(pid_arg)
    if not matches:
        sys.stderr.write(f"Proje bulunamadi: {pid_arg}\n"); sys.exit(1)
    cat, pid, pd, pc = matches[0]
    es = audit_dir(pd)
    if es:
        for e in es: sys.stderr.write("  - " + e + "\n")
        sys.exit(1)
    p = pc.get("project", {})
    au = pc.get("automations", {})
    tc = mod.read_linix_toml(pd / "team.toml")
    out_root = pathlib.Path(target_override).resolve() if target_override else (root / p.get("live_rel_path", f"../{pid}")).resolve()
    ai_dir = out_root / ".ai"
    (ai_dir / "agents").mkdir(parents=True, exist_ok=True)
    (ai_dir / "skills").mkdir(parents=True, exist_ok=True)

    (ai_dir / "plugin.json").write_text(json.dumps({
        "name": f"{pid}-studio", "displayName": f"{p.get('title', pid)} AI Studio",
        "version": "3.1.0", "project_id": pid, "category": cat,
        "description": "Linix-Computer v3.1 tarafindan derlenen moduler proje ekip ve otomasyon studyosu."
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    mcp_reg = mod.read_linix_toml(root / "ext" / "mcp" / "registry.toml")
    py_norm = sys.executable.replace("\\", "/")
    proj_mcp = {}
    for rm in p.get("required_mcp") or []:
        e = mcp_reg.get(f"mcp.{rm}")
        if not e: continue
        tr = e.get("transport", "")
        if tr == "http": proj_mcp[rm] = {"url": e["url"]}
        elif tr == "linix_local_python": proj_mcp[rm] = {"command": py_norm, "args": [(root / e["script"]).as_posix()]}
        elif tr == "stdio": proj_mcp[rm] = {"command": e["command"], "args": list(e.get("args") or [])}
    (ai_dir / "mcp.json").write_text(json.dumps({"mcpServers": proj_mcp}, indent=2) + "\n", encoding="utf-8", newline="\n")

    qpol = mod.read_linix_toml(root / "etc" / "accounts" / "quota-policy.toml")
    (ai_dir / "quota-policy.json").write_text(json.dumps({
        "project_id": pid,
        "protect_interactive_models": au.get("protect_interactive_models", True) is not False,
        "protected_interactive_models": qpol.get("protection", {}).get("protected_interactive_models", []),
        "hourly_automation_cap": qpol.get("protection", {}).get("hourly_automation_session_cap", 12),
        "circuit_breaker_patterns": qpol.get("protection", {}).get("circuit_breaker_patterns", []),
        "automation_waterfall": qpol.get("waterfalls", {}).get("automation_priority", []),
    }, indent=2) + "\n", encoding="utf-8", newline="\n")

    roles_map = {}
    preserve = p.get("preserve_custom_ai_files", True) is not False
    for sec, r in sorted(tc.items()):
        if not sec.startswith("roles."): continue
        rn = sec.split(".", 1)[1]
        bm = r.get("base_module", "21-sys-platform-native")
        tier = r.get("preferred_tier", "workhorse")
        eff = r.get("default_effort", "medium")
        perm = r.get("permission_mode", "workspace_only")
        owned = list(r.get("owned_paths") or [])
        roles_map[rn] = {"title": r.get("title", rn), "base_module": bm, "permission_mode": perm, "owned_paths": owned, "preferred_tier": tier, "default_effort": eff}
        ag_f = ai_dir / "agents" / f"{pid}-{rn}.md"
        if preserve and ag_f.exists() and "GENERATED by linix-computer" not in ag_f.read_text(encoding="utf-8-sig"):
            continue
        raw_base = (root / "modules" / bm / "AGENT.md").read_text(encoding="utf-8-sig")
        parts = raw_base.split("---", 2)
        body = parts[2].lstrip("\n") if len(parts) >= 3 else raw_base
        cl_m = "opus" if tier == "frontier" else ("haiku" if tier == "fast" else "sonnet")
        desc_r = f"{r.get('title', rn)} — {r.get('mission', '')}".replace("\\", "\\\\").replace('"', '\\"')
        hdr = f'---\nname: {pid}-{rn}\ndescription: "{desc_r}"\nmodel: {cl_m}\nsubagent: true\nmainAgent: false\n'
        if perm == "read_only":
            hdr += "tools: [read_file, search_web]\ndisallowedTools: Write, Edit, Bash\n"
        else:
            hdr += "tools: [read_file, edit_file, write_file, run_command, manage_task, search_web]\n"
        hdr += f"---\n<!-- {MARKER} | project={pid} | role={rn} -->\n\n"
        ag_f.write_text(hdr + body, encoding="utf-8", newline="\n")

    pmods = list(p.get("modules") or [])
    pskills = {}
    for m in pmods:
        sk_src = root / "modules" / m / "SKILL.md"
        sk_dst = ai_dir / "skills" / f"linix-{m}" / "SKILL.md"
        sk_dst.parent.mkdir(parents=True, exist_ok=True)
        norm = sk_src.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
        sk_dst.write_text(norm, encoding="utf-8", newline="\n")
        pskills[f"linix-{m}"] = {"sha256": hashlib.sha256(norm.encode("utf-8")).hexdigest(), "module": m}
    (ai_dir / "skills-lock.json").write_text(json.dumps({"schema_version": "3.1", "skills": pskills}, indent=2) + "\n", encoding="utf-8", newline="\n")

    lock_f = ai_dir / "project.lock.json"
    lock_f.write_text(json.dumps({
        "schema_version": "3.1", "project_id": pid, "category": cat,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "modules": pmods, "required_mcp": list(p.get("required_mcp") or []),
        "verification_gates": list(p.get("verification_gates") or []), "roles": roles_map,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    pre_g = (root / "ext" / "hooks" / "pre-tool-guard.py").as_posix()
    post_s = (root / "ext" / "hooks" / "post-tool-sensor.py").as_posix()
    lock_n = lock_f.as_posix()
    hooks_payload = {
        "PreToolUse": [{"matcher": "Write|Edit|MultiEdit|Bash|PowerShell|Grep|Glob|Read|mcp__.*", "hooks": [{"type": "command", "command": f'"{py_norm}" "{pre_g}" --lock "{lock_n}"', "onFailure": "block"}]}],
        "PostToolUse": [{"matcher": "Write|Edit|MultiEdit", "hooks": [{"type": "command", "command": f'"{py_norm}" "{post_s}" --lock "{lock_n}"'}]}],
    }
    (ai_dir / "hooks.json").write_text(json.dumps({"scope": "project_local_only", "hooks": hooks_payload}, indent=2) + "\n", encoding="utf-8", newline="\n")
    cl_set_dir = ai_dir.parent / ".claude"
    cl_set_dir.mkdir(parents=True, exist_ok=True)
    cl_set_p = cl_set_dir / "settings.json"
    cl_set = json.loads(cl_set_p.read_text(encoding="utf-8-sig")) if cl_set_p.exists() else {}
    cl_set["hooks"] = hooks_payload
    perms = cl_set.setdefault("permissions", {})
    deny = list(perms.get("deny") or [])
    for pat in ("Read(.env*)", "Edit(.env*)", "Read(**/*.pem)", "Read(**/*.key)", "Read(**/.ssh/id_*)", "Read(**/credentials.json)", "Read(**/.credentials.json)"):
        if pat not in deny: deny.append(pat)
    perms["deny"] = deny
    cl_set_p.write_text(json.dumps(cl_set, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    (ai_dir / "automations.toml").write_text(
        f'# {MARKER}\n[automation]\nproject_id = "{pid}"\nsupervised_fullstack_flow = true\nworktree_branch_prefix = "{au.get("worktree_branch_prefix", "wt/" + pid)}"\nprotect_interactive_models = true\n',
        encoding="utf-8", newline="\n"
    )
    if install_plug:
        pdst = pathlib.Path.home() / ".gemini" / "config" / "plugins" / f"{pid}-studio"
        pagents = pdst / "agents"
        if pagents.exists():
            shutil.rmtree(pagents)
        pagents.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ai_dir / "plugin.json", pdst / "plugin.json")
        shutil.copy2(ai_dir / "mcp.json", pdst / "mcp_config.json")
        for af in (ai_dir / "agents").glob("*.md"):
            shutil.copy2(af, pagents / af.name)
    print(f"Proje .ai/ Studyosu derlendi (BASH): {ai_dir}")
else:
    sys.stderr.write(f"Bilinmeyen project alt komutu: {sub}\n"); sys.exit(1)
PY
}

cmd_rollback() {
  has_real_python3 || { echo "Python 3.8+ gerekli" >&2; exit 1; }
  "$PY_BIN" - "$REPO_ROOT" <<'PY'
import datetime, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
cp = root / "var" / "generations" / "current.json"
curr = json.loads(cp.read_text(encoding="utf-8-sig"))
hist = []
for h in curr.get("history") or []:
    if h and h not in hist: hist.append(h)
if len(hist) >= 2:
    target, new_hist = hist[-2], hist[:-1]
elif curr.get("previous_generation"):
    target, new_hist = curr["previous_generation"], [curr["previous_generation"]]
else:
    sys.stderr.write("Geri donulecek onceki nesil yok.\n"); sys.exit(1)
tdir = root / "var" / "generations" / target
(root / "system.toml").write_text((tdir / "system.toml.snapshot").read_text(encoding="utf-8-sig"), encoding="utf-8", newline="\n")
(root / "system.lock.json").write_text((tdir / "system.lock.snapshot.json").read_text(encoding="utf-8-sig"), encoding="utf-8", newline="\n")
gm = json.loads((tdir / "generation.json").read_text(encoding="utf-8-sig"))
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
cp.write_text(json.dumps({
    "current_generation": target, "previous_generation": (new_hist[-2] if len(new_hist) >= 2 else ""),
    "preset": gm["preset"], "module_count": len(gm["enabled_modules"]),
    "enabled_modules": gm["enabled_modules"], "updated_at": now, "history": new_hist
}, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"Atomik geri alma tamamlandi -> {target}")
PY
  if [[ "${LINIX_TEST_LOCAL_ONLY:-0}" != "1" ]] && [[ -f "${REPO_ROOT}/var/generations/active-links.local.json" ]]; then
    local rb_gen
    rb_gen="$("$PY_BIN" -c 'import json, pathlib, sys; print(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig"))["current_generation"])' "${REPO_ROOT}/var/generations/current.json")"
    local gdir="${REPO_ROOT}/var/generations/${rb_gen}"
    if [[ -d "$gdir" ]]; then
      [[ -d "${HOME}/.claude" ]] && cp -f "${gdir}/harnesses/claude/CLAUDE.md" "${HOME}/.claude/CLAUDE.md" && rm -f "${HOME}/.claude/agents"/linix-*.md && cp -f "${gdir}/harnesses/claude/agents"/linix-*.md "${HOME}/.claude/agents/" || true
      [[ -d "${HOME}/.codex" ]] && cp -f "${gdir}/harnesses/codex/AGENTS.md" "${HOME}/.codex/AGENTS.md" || true
      [[ -d "${HOME}/.config/opencode" ]] && mkdir -p "${HOME}/.config/opencode/agents" && cp -f "${gdir}/harnesses/opencode/AGENTS.md" "${HOME}/.config/opencode/AGENTS.md" && rm -f "${HOME}/.config/opencode/agent"/linix-*.md "${HOME}/.config/opencode/agents"/linix-*.md && cp -f "${gdir}/harnesses/opencode/agents"/linix-*.md "${HOME}/.config/opencode/agents/" || true
      [[ -d "${HOME}/.gemini/config/plugins/linix-computer" ]] && cp -f "${gdir}/harnesses/antigravity/GEMINI.md" "${HOME}/.gemini/GEMINI.md" && rm -f "${HOME}/.gemini/config/plugins/linix-computer/agents"/linix-*.md && cp -f "${gdir}/harnesses/antigravity/plugin/agents"/linix-*.md "${HOME}/.gemini/config/plugins/linix-computer/agents/" || true
      echo "Kuresel ajan hedefleri geri alinan ${rb_gen} nesline yeniden baglandi."
    fi
  fi
}

cmd_automation() {
  local sub="${1:-list}"
  shift || true
  if [[ "$sub" == "list" ]]; then
    echo "=== LINIX-COMPUTER v3.1 HIBRIT DENETIMLI VE RUTIN OTOMASYONLAR (BASH) ==="
    grep -E '^\[automations\.|^description[[:space:]]*=' "${REPO_ROOT}/etc/automations/schedules.toml"
    cmd_project list
    return 0
  fi
  if [[ "$sub" == "run" ]]; then
    local pid="${1:?proje-id gerekli}"
    shift || true
    local routine="" task_id="" dry_run=0 target_dir=""
    while [[ $# -gt 0 ]]; do
      case "$1" in
        --routine|-Routine) shift; routine="${1:-}" ;;
        --task|-Task) shift; task_id="${1:-}" ;;
        --dry-run|-DryRun) dry_run=1 ;;
        --target-dir|-TargetDir) shift; target_dir="${1:-}" ;;
      esac
      shift || true
    done
    if [[ "$routine" == "check" ]]; then
      cmd_project audit "$pid"
      return 0
    elif [[ "$routine" == "radar" ]]; then
      cmd_radar_audit
      return 0
    elif [[ "$routine" == "models" ]]; then
      cmd_models list
      return 0
    elif [[ "$routine" == "cve" ]]; then
      cmd_project audit "$pid"
      if command -v gitleaks >/dev/null 2>&1; then
        gitleaks dir "${target_dir:-$REPO_ROOT}" --redact --no-banner --log-level error
        echo "  [GECTI] gitleaks sir taramasi temiz."
      else
        echo "  [BILGI] gitleaks kurulu degil."
      fi
      return 0
    elif [[ -n "$task_id" ]]; then
      [[ "$task_id" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{1,60}$ ]] || { echo "Gecersiz task_id (path traversal engellendi): ${task_id}" >&2; exit 1; }
      has_real_python3 || { echo "Python 3.8+ gerekli" >&2; exit 1; }
      "$PY_BIN" - "$REPO_ROOT" "$pid" "$task_id" "$dry_run" "$target_dir" <<'PY'
import datetime, importlib.util, json, pathlib, subprocess, sys
sys.dont_write_bytecode = True
root, pid, tid, dry, tdir = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
spec = importlib.util.spec_from_file_location("linix_mcp_a", str(root / "sbin" / "linix-mcp.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
ps = mod.tool_project_studio({"project_id": pid})
if not ps.get("found"): sys.stderr.write(f"Proje bulunamadi: {pid}\n"); sys.exit(1)
workers = []
for rn, r in sorted((ps.get("roles") or {}).items()):
    rec = mod.tool_recommend_model({"task": f"{pid}/{tid}: {r.get('mission','')}", "module_id": r.get("base_module",""), "mode": "automation"})
    workers.append({"role": rn, "assigned_model": rec["recommended_model"], "effort": rec["effort"], "permission_mode": r.get("permission_mode","workspace_only")})
wt_rel = f"var/worktrees/{pid}/{tid}"
wt_mat = False
if not dry:
    repo_p = pathlib.Path(tdir).resolve() if tdir else (root / ps["project"].get("live_rel_path", f"../{pid}")).resolve()
    wt_abs = root / wt_rel
    wt_abs.parent.mkdir(parents=True, exist_ok=True)
    wt_prefix = (ps.get("project") or {}).get("worktree_branch_prefix") or f"wt/{pid}"
    if not (wt_abs / ".git").exists():
        br_name = f"{wt_prefix}/{tid}"
        br_ex = subprocess.run(["git", "-C", str(repo_p), "show-ref", "--verify", "--quiet", f"refs/heads/{br_name}"])
        if br_ex.returncode == 0:
            subprocess.run(["git", "-C", str(repo_p), "worktree", "add", str(wt_abs), br_name], check=True)
        else:
            subprocess.run(["git", "-C", str(repo_p), "worktree", "add", "-b", br_name, str(wt_abs), "HEAD"], check=True)
    wt_mat = True
out = root / "var" / "run" / "automations" / f"{pid}-{tid}.local.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"project_id": pid, "task_id": tid, "worktree_materialized": wt_mat, "isolated_worktree": wt_rel, "workers": workers}, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"=== HIBRIT DENETIMLI GOREV DALGASI (BASH: {pid} :: {tid}) ===")
for w in workers:
    print(f"  - [{w['role']}] -> {w['assigned_model']}#{w['effort']}")
PY
      return 0
    fi
  fi
  echo "Kullanim: ./linix automation <list | run>" >&2
  exit 1
}

cmd_runtime() {
  local sub="$1"
  shift || true
  if ! has_real_python3; then
    echo "HATA: Fail-closed — linix ${sub} icin Python 3.10+ yorumlayicisi gerekli." >&2
    exit 1
  fi
  "$PY_BIN" -c "import sys; assert sys.version_info >= (3, 10)" >/dev/null 2>&1 || {
    echo "HATA: Fail-closed — linix ${sub} icin Python 3.10+ yorumlayicisi gerekli (bulunan: ${PY_BIN})." >&2
    exit 1
  }
  if [[ $# -gt 0 ]]; then
    exec "$PY_BIN" "${REPO_ROOT}/sbin/linix_runtime.py" "$sub" "$@"
  else
    exec "$PY_BIN" "${REPO_ROOT}/sbin/linix_runtime.py" "$sub"
  fi
}

case "$CMD" in
  boot)        cmd_runtime "boot" "$@" ;;
  map|help|h|\?|-h|--help) cmd_runtime "map" "$@" ;;
  status)      cmd_status ;;
  telemetry)   cmd_telemetry 0 ;;
  doctor)      cmd_doctor ;;
  plan)        cmd_plan ;;
  capture)     cmd_capture ;;
  check)       cmd_check ;;
  build)       cmd_build_or_switch "build" "$@" ;;
  switch)      cmd_build_or_switch "switch" "$@" ;;
  rollback)    cmd_rollback ;;
  models)      cmd_models "$@" ;;
  accounts)    cmd_accounts ;;
  login)       echo "Resmi oturum acma komutu icin: ./linix accounts" ;;
  quota)       cmd_quota "$@" ;;
  swarm)       cmd_swarm "$@" ;;
  project)     cmd_project "$@" ;;
  automation)  cmd_automation "$@" ;;
  dotfiles)    cmd_dotfiles "$@" ;;
  migrate)     cmd_migrate ;;
  run)         cmd_runtime "run" "$@" ;;
  ps)          cmd_runtime "ps" "$@" ;;
  logs)        cmd_runtime "logs" "$@" ;;
  review)      cmd_runtime "review" "$@" ;;
  learn)
    printf '\n## %s — %s\n- %s\n' "$(date +%Y-%m-%d)" "${1:?Baslik gerekli}" "${2:?Not gerekli}" >> "${REPO_ROOT}/var/memory/lessons.md"
    echo "Kalici hafizaya eklendi."
    ;;
  radar)
    stamp="$(date +%Y-%m-%d)"
    slug="$(printf '%s' "${1:?Teknoloji gerekli}" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-|-$//g')"
    ring="$(printf '%s' "${2:?Halka gerekli}" | tr '[:lower:]' '[:upper:]')"
    cat > "${REPO_ROOT}/usr/share/radar/kesifler/${stamp}-${slug}.md" <<EOF
# Teknoloji Radarı Keşfi: $1

- **Tarih:** \`${stamp}\`
- **Önerilen Halka:** \`${ring}\`

## Birincil Kaynak Özeti ve Mimari Etki
- ${3:?Ozet gerekli}
EOF
    echo "Teknoloji radarina kaydedildi [$ring]."
    ;;
  radar-audit)
    cmd_radar_audit "$@"
    ;;
  experiment)
    outcome="$(printf '%s' "${2:?GECTI veya RED gerekli}" | tr '[:lower:]' '[:upper:]')"
    printf '\n## %s — [%s] %s\n- **Sonuç ve Kanıt:** %s\n' "$(date +%Y-%m-%d)" "$outcome" "${1:?Hipotez gerekli}" "${3:?Kanit gerekli}" >> "${REPO_ROOT}/var/memory/experiments.md"
    echo "Ar-Ge deney hafizasina kaydedildi [${outcome}]."
    ;;
  upgrade)
    cmd_upgrade "$@"
    ;;
  sync)
    sync_msg=""
    sync_no_push=0
    while [[ $# -gt 0 ]]; do
      case "$1" in
        --no-push|-NoPush) sync_no_push=1 ;;
        --message|-Message) shift; sync_msg="${1:-}" ;;
        *) [[ -z "$sync_msg" ]] && sync_msg="$1" ;;
      esac
      shift || true
    done
    cmd_check
    git -C "$REPO_ROOT" add -A
    if [[ -n "$(git -C "$REPO_ROOT" status --porcelain)" ]]; then
      git -C "$REPO_ROOT" commit -m "${sync_msg:-evrim: linix-computer durum ve bilgi senkronizasyonu}"
    fi
    if [[ "$sync_no_push" -eq 0 ]] && git -C "$REPO_ROOT" remote | grep -qx "origin"; then
      git -C "$REPO_ROOT" push -u origin main
    fi
    ;;
  *)
    echo "Kullanim: ./linix <boot | map | h | help | ? | status | telemetry | doctor | check | build | switch | models | accounts | login | quota | project | automation | swarm | dotfiles | migrate | plan | capture | learn | radar | radar-audit | experiment | upgrade | sync | run | ps | logs | review>" >&2
    exit 1
    ;;
esac
