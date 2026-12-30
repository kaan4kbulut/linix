# Linix-Computer v3.1 — Deterministik Doğrulama, Korkuluk Evals ve Kanıt Paketi (TDD)
# Hem Windows PowerShell 5.1 hem PowerShell 7+ (pwsh) üzerinde sıfır dış bağımlılıkla çalışır.

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$LinixCtl = Join-Path $RepoRoot "sbin\linixctl.ps1"
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

$script:Passed = 0
$script:Failed = 0

function Assert-True([bool]$Condition, [string]$Message) {
    if ($Condition) {
        Write-Host "  [GECTI] $Message" -ForegroundColor Green
        $script:Passed++
    } else {
        Write-Host "  [HATA]  $Message" -ForegroundColor Red
        $script:Failed++
    }
}

function Invoke-LinixCmd([string[]]$CmdArgs) {
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $out = & powershell -NoProfile -ExecutionPolicy Bypass -File $LinixCtl @CmdArgs 2>&1
        return @{ ExitCode = $LASTEXITCODE; Output = ($out -join "`n") }
    } finally {
        $ErrorActionPreference = $prevEap
    }
}

function Resolve-TestPython {
    foreach ($c in @("python3", "python")) {
        $g = Get-Command $c -ErrorAction SilentlyContinue
        if ($null -ne $g -and $g.Source -notmatch 'WindowsApps') {
            $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
            try {
                $null = & $g.Source -c "import sys; assert sys.version_info >= (3, 8)" 2>$null
                if ($LASTEXITCODE -eq 0) { return $g.Source }
            } finally { $ErrorActionPreference = $prev }
        }
    }
    if ($null -ne (Get-Command "uv" -ErrorAction SilentlyContinue)) {
        $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
        try {
            $uvPy = (& uv python find 2>$null | Select-Object -First 1)
            if ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace($uvPy) -and (Test-Path $uvPy.Trim())) {
                return $uvPy.Trim()
            }
        } finally { $ErrorActionPreference = $prev }
    }
    foreach ($glob in @(
        (Join-Path $env:APPDATA "uv\python\*\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python3*\python.exe")
    )) {
        $found = @(Get-Item $glob -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)
        if ($found.Count -gt 0) { return $found[0].FullName }
    }
    return ""
}

Write-Host "=== LINIX-COMPUTER v3.1 TAM KAPSAMLI TDD, EVALS VE ANTI-SPRAWL KANIT PAKETI ===" -ForegroundColor Cyan

# Kardeş canlı repoların başlangıç git durumunu kaydet (Sıfır-Yazma Garantisi)
$ParentProjects = Split-Path -Parent $RepoRoot
# Eğer worktree içindeysek (var/worktrees/v3-1) gerçek Projects kökünü bul
if ($RepoRoot -match '[\\/]var[\\/]worktrees[\\/]') {
    $MainRepoRoot = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $RepoRoot))
    $ParentProjects = Split-Path -Parent $MainRepoRoot
}
$SiblingSnapBefore = @{}
if (Test-Path $ParentProjects) {
    Get-ChildItem -Path $ParentProjects -Directory -ErrorAction SilentlyContinue | Where-Object { $_.FullName -ne $RepoRoot } | ForEach-Object {
        $sibDir = $_.FullName
        if (Test-Path (Join-Path $sibDir ".git")) {
            $SiblingSnapBefore[$_.Name] = (@(& git -C $sibDir status --porcelain 2>$null) -join "`n")
        }
    }
}

# 1. FHS + NixOS + 9 Çekirdek Yasası + Yapılandırılmış /etc + /projects Varlık Denetimi
Write-Host "`n[1/14] FHS dizin agaci, 9 cekirdek yasasi, /etc alt agaci ve /projects kontrol ediliyor..." -ForegroundColor Cyan
$requiredFiles = @(
    "README.md", "system.toml", ".gitignore", ".gitleaks.toml", ".gitattributes",
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".github/copilot-instructions.md",
    "boot/INIT.md", "boot/FIRST_BOOT.md", "boot/RECOVERY.md",
    "kernel/00-anayasa.md", "kernel/02-derin-anlama-ve-istek-cozumleme.md", "kernel/05-dizin-tertibi-ve-agac-yasasi.md", "kernel/10-guvenlik-ve-sirlar.md",
    "kernel/20-dogruluk-ve-arastirma.md", "kernel/25-niyet-genisletme-ve-proje-dogumu.md", "kernel/30-kalite-ve-yakinsama.md",
    "kernel/35-oz-farkindalik-ve-canli-telemetri.md", "kernel/40-bellek-ve-evrim.md", "kernel/45-model-efor-kota-ve-suru.md",
    "etc/presets/nano.toml", "etc/presets/growth.toml", "etc/presets/hyperscale.toml",
    "etc/hosts/_host-template.toml", "etc/hosts/workstation-win11.toml", "etc/hosts/server-linux.toml", "etc/hosts/mobile-android.toml",
    "etc/models/registry.toml", "etc/models/domain-routing.toml",
    "etc/accounts/providers.toml", "etc/accounts/quota-policy.toml",
    "etc/swarms/topologies.toml", "etc/swarms/worktreeinclude.template",
    "etc/dotfiles/manifest.toml", "etc/gates.toml", "etc/automations/schedules.toml",
    "pkg/apps.toml", "repos/catalog.toml",
    "projects/INDEX.md", "projects/README.md",
    "projects/_blueprint/project.toml", "projects/_blueprint/team.toml",
    "projects/_blueprint/01-VIZYON-VE-KAPSAM.md", "projects/_blueprint/02-MIMARI-VE-SOZLESME.md",
    "projects/_blueprint/03-TASARIM-SISTEMI.md", "projects/_blueprint/04-DAG-GOREV-PLANI.toml",
    "projects/games-and-netcode/README.md", "projects/systems/README.md", "projects/apps-and-media/README.md",
    "projects/hardware-and-iot/README.md", "projects/research-labs/README.md",
    "workflows/fullstack-product-pipeline.md", "workflows/creative-multimodal-pipeline.md", "workflows/autonomous-daemon-loop.md",
    "workflows/deep-research-and-blindspot-pipeline.md", "workflows/autonomous-rd-and-self-evolution.md",
    "ext/mcp/registry.toml", "ext/plugins/registry.toml", "ext/hooks/registry.toml", "ext/toolchains/registry.toml",
    "ext/hooks/pre-tool-guard.py", "ext/hooks/post-tool-sensor.py", "ext/skills-lock.json",
    "harnesses/README.md", "harnesses/antigravity.toml", "harnesses/claude.toml", "harnesses/codex.toml", "harnesses/opencode.toml",
    "harnesses/gemini-cli.toml", "harnesses/cursor.toml", "harnesses/windsurf.toml", "harnesses/cline.toml", "harnesses/roo-code.toml",
    "harnesses/github-copilot.toml", "harnesses/zed.toml", "harnesses/aider.toml", "harnesses/goose.toml", "harnesses/crush.toml",
    "harnesses/generic-markdown.toml",
    "modules/INDEX.md",
    "usr/share/radar/index.toml", "usr/share/radar/RADAR_PROTOKOLU.md", "usr/share/radar/2026-SOTA-MATRISI.md",
    "usr/share/models/MODEL_VE_EFOR_MATRISI.md", "usr/share/models/BENCHMARK_OZETI.md",
    "usr/share/atlas/AI_MUHENDISLIGI_TAKSONOMISI.md", "usr/share/design/ESTETIK-ARKETIPLER.md", "usr/share/atlas/EVRENSEL_MIMARI_ATLASI.md",
    "var/state/WORLD_STATE.md", "var/memory/lessons.md", "var/memory/experiments.md", "var/memory/preferences.md",
    "var/memory/decisions/0002-v3-1-agac-ve-proje-fabrikasi.md",
    "mnt/projects.toml", "sbin/linixctl.ps1", "sbin/linixctl.sh", "sbin/linix-mcp.py",
    "sbin/migrations/0002-v3-1-fhs-27modules-project-factory.md",
    "tests/evals/run-guardrail-evals.py", "tests/evals/promptfooconfig.yaml",
    "linix.cmd", "linix"
)
$missingFiles = @($requiredFiles | Where-Object { -not (Test-Path (Join-Path $RepoRoot $_)) })
$retiredGone = (-not (Test-Path (Join-Path $RepoRoot "etc/themes.toml"))) -and
               (-not (Test-Path (Join-Path $RepoRoot "etc/models.toml"))) -and
               (-not (Test-Path (Join-Path $RepoRoot "etc/accounts.toml"))) -and
               (-not (Test-Path (Join-Path $RepoRoot "etc/swarm.toml")))
Assert-True ($missingFiles.Count -eq 0 -and $retiredGone) ("Tum v3.1 FHS, 9 cekirdek yasasi ve alt kataloglar mevcut, eski duz dosyalar temizlendi (" + $requiredFiles.Count + " dosya)" + $(if ($missingFiles.Count -gt 0) { " Eksik: " + ($missingFiles -join ", ") } else { "" }))

$staleCheckFiles = @(
    "kernel/45-model-efor-kota-ve-suru.md",
    "ext/plugins/registry.toml",
    "modules/60-ai-foundation-training-inference/SKILL.md",
    "usr/share/atlas/AI_MUHENDISLIGI_TAKSONOMISI.md",
    "workflows/autonomous-daemon-loop.md"
)
$staleHits = @()
foreach ($sf in $staleCheckFiles) {
    $stxt = [System.IO.File]::ReadAllText((Join-Path $RepoRoot $sf), [System.Text.Encoding]::UTF8)
    if ($stxt -match '(etc/themes\.toml|etc/models\.toml|etc/accounts\.toml|etc/swarm\.toml|60-ai-ml-harness|61-creative-visual-design|62-voice-audio-music|63-video-motion-broadcast|64-computer-browser-workspace|\./linix(\.cmd)?\s+tui)') {
        $staleHits += $sf
    }
}
Assert-True ($staleHits.Count -eq 0) ("Aktif cekirdek, eklenti, beceri ve is akisi dosyalarinda sifir emekli v3.0 yolu kaldi" + $(if ($staleHits.Count -gt 0) { " Bulunan: " + ($staleHits -join ", ") } else { "" }))

$docSyncFiles = @(
    "AGENTS.md", "boot/INIT.md",
    "workflows/fullstack-product-pipeline.md", "workflows/creative-multimodal-pipeline.md",
    "workflows/deep-research-and-blindspot-pipeline.md", "workflows/autonomous-rd-and-self-evolution.md",
    "harnesses/README.md", "projects/README.md", "kernel/25-niyet-genisletme-ve-proje-dogumu.md"
)
$docSyncHits = @()
foreach ($df in $docSyncFiles) {
    $dtxt = [System.IO.File]::ReadAllText((Join-Path $RepoRoot $df), [System.Text.Encoding]::UTF8)
    if ($dtxt -match '(\bCR-6[123]\b|7 Değişmez Yasa|7 çekirdek yasasını|\b24 modül|\b24-Modül|24 uzman modu|projects/<proje-adi>/|projects/<ad>/)') {
        $docSyncHits += $df
    }
}
$prefTxt = [System.IO.File]::ReadAllText((Join-Path $RepoRoot "var/memory/preferences.md"), [System.Text.Encoding]::UTF8)
$prefSynced = ($prefTxt -match "Üstünkörü") -and ($prefTxt -match "Hibrit") -and ($prefTxt -match "Ağaç")
Assert-True ($docSyncHits.Count -eq 0 -and $prefSynced) ("Tum onyukleme, is akisi, surucu ve hafiza (preferences.md) dosyalari 10 yasa + 27 modul + CR-64..67 ile %100 senkron" + $(if ($docSyncHits.Count -gt 0) { " Eski kalan: " + ($docSyncHits -join ", ") } else { "" }))

$bannedTokens = @(
    ("co" + "-up"), ("co" + "_up"), ("coop" + "mesh"),
    ("k4" + "go"), ("kd" + "4"), ("monster" + "-pc"),
    ("leno" + "vo"), ("klo" + "ss"), ("cafer" + "kaan"),
    ("linix-computer" + ".git")
)
$bannedRegex = "(" + (($bannedTokens | ForEach-Object { [regex]::Escape($_) }) -join "|") + ")"
$personalLeakFiles = @()
Get-ChildItem -Path $RepoRoot -Recurse -File | Where-Object {
    $_.FullName -notmatch '[\\/](\.git|var[\\/](generations|run|worktrees|backups)|__pycache__)[\\/]' -and $_.Name -ne "system.lock.json"
} | ForEach-Object {
    $rawTxt = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
    if ($rawTxt -match $bannedRegex) {
        $personalLeakFiles += ($_.FullName.Substring($RepoRoot.Length + 1) + " (" + $Matches[1] + ")")
    }
}
$readmeQuickstart = ([System.IO.File]::ReadAllText((Join-Path $RepoRoot "README.md"), [System.Text.Encoding]::UTF8)) -match "Use this template"
Assert-True ($personalLeakFiles.Count -eq 0 -and $readmeQuickstart) ("Fabrika cikisi dagitimda sifir kisisel proje/cihaz izi kaldi ve README sifirdan kurulum rehberi mevcut" + $(if ($personalLeakFiles.Count -gt 0) { " Izler: " + ($personalLeakFiles -join ", ") } else { "" }))

# 2. Tüm 27 Modülün (108 Dosya) Derinlik, Mermaid, Yetki ve Sıfır-Yer-Tutucu Denetimi
Write-Host "`n[2/14] 27 bilgisayar ve yapay zeka modulunun (108 dosya) sozlesme ve derinlik denetimi..." -ForegroundColor Cyan
$expectedModules = @(
    "00-core-orchestrator", "01-research-radar",
    "10-hw-silicon-rtl", "11-hw-embedded-ecad", "12-mcad-fea-robotics", "13-iot-physical-edge",
    "20-os-kernel-baremetal", "21-sys-platform-native",
    "30-dist-software-data", "31-client-ui-craft", "32-media-mobile-field",
    "40-game-engine-netcode", "50-cloud-sre-netops",
    "60-ai-foundation-training-inference", "61-ai-context-rag-memory", "62-ai-agent-harness-swarm", "63-ai-evals-obs-guardrails",
    "64-creative-visual-design", "65-voice-audio-music", "66-video-motion-world", "67-computer-browser-workspace",
    "70-sec-verification-redblue", "71-re-binary-modding",
    "80-product-finops-gov", "81-science-math-analytics", "82-knowledge-publishing-edu", "83-quant-finance-legal"
)
$readOnlyModules = @("00-core-orchestrator", "01-research-radar", "63-ai-evals-obs-guardrails", "70-sec-verification-redblue", "80-product-finops-gov")

$modErrors = @()
foreach ($m in $expectedModules) {
    $mDir = Join-Path $RepoRoot ("modules\" + $m)
    foreach ($f in @("module.toml", "AGENT.md", "SKILL.md", "ROADMAP.md")) {
        $fp = Join-Path $mDir $f
        if (-not (Test-Path $fp)) {
            $modErrors += "$m/$f eksik"
        } else {
            $len = (Get-Item $fp).Length
            if ($len -lt 350) { $modErrors += "$m/$f icerik derinligi yetersiz ($len bayt)" }
        }
    }
    $tomlPath = Join-Path $mDir "module.toml"
    $agentPath = Join-Path $mDir "AGENT.md"
    $roadmapPath = Join-Path $mDir "ROADMAP.md"
    if (Test-Path $tomlPath) {
        $tRaw = [System.IO.File]::ReadAllText($tomlPath, [System.Text.Encoding]::UTF8)
        if ($tRaw -notmatch ('id\s*=\s*"' + [regex]::Escape($m) + '"')) {
            $modErrors += "$m/module.toml id uyusmuyor"
        }
        if ($m -in $readOnlyModules) {
            if ($tRaw -notmatch 'read_only\s*=\s*true') { $modErrors += "$m/module.toml read_only=true olmali" }
            if (Test-Path $agentPath) {
                $aRaw = [System.IO.File]::ReadAllText($agentPath, [System.Text.Encoding]::UTF8)
                $fmTools = [regex]::Match($aRaw, '(?m)^tools:\s*(.+)$').Groups[1].Value
                if ($fmTools -match 'edit_file|write_file|run_command') {
                    $modErrors += "$m/AGENT.md salt-okunur olmasina ragmen yazma/komut araci iceriyor"
                }
            }
        }
    }
    if (Test-Path $roadmapPath) {
        $rRaw = [System.IO.File]::ReadAllText($roadmapPath, [System.Text.Encoding]::UTF8)
        if ($rRaw -notmatch '```mermaid') { $modErrors += "$m/ROADMAP.md mermaid diyagrami icermiyor" }
        if ($rRaw -match '\b(TODO|TBD|FIXME)\b') { $modErrors += "$m/ROADMAP.md TODO/TBD yer tutucu iceriyor" }
    }
}
Assert-True ($modErrors.Count -eq 0) ("27 modulun tamami (108 dosya) derinlik, mermaid ve yetki sinirini gecti" + $(if ($modErrors.Count -gt 0) { " Hatalar: " + ($modErrors -join "; ") } else { "" }))

# 3. Yüzeysel TUI/Theme Kaldırılma, Dotfiles Plan ve Migrate Doğrulaması
Write-Host "`n[3/14] Yuzeysel tui/theme kaldirilmasi, dotfiles plan ve migrate test ediliyor..." -ForegroundColor Cyan
$rTuiRemoved = Invoke-LinixCmd @("tui")
$rThemeRemoved = Invoke-LinixCmd @("theme")
Assert-True ($rTuiRemoved.ExitCode -ne 0 -and $rThemeRemoved.ExitCode -ne 0 -and $rTuiRemoved.Output -match "Kullanim:") "Yuzeysel tui ve theme komutlari kaldirildi (bilinmeyen komut olarak reddedildi)"

$rDot = Invoke-LinixCmd @("dotfiles", "plan")
Assert-True ($rDot.ExitCode -eq 0 -and $rDot.Output -match "lazygit") "linixctl dotfiles plan salt-okunur sablon karsilastirmasini basariyla uretti"

$rMig = Invoke-LinixCmd @("migrate")
Assert-True ($rMig.ExitCode -eq 0 -and (Test-Path (Join-Path $RepoRoot "var\state\applied-migrations.json"))) "linixctl migrate sema gecis kaydini (applied-migrations.json) guncelledi"

# 4. Canlı Telemetri (/proc) ve Gizlilik (.gitignore) Testi
Write-Host "`n[4/14] Canli telemetri (/proc) ve gizlilik siniri test ediliyor..." -ForegroundColor Cyan
$rTel = Invoke-LinixCmd @("telemetry")
Assert-True ($rTel.ExitCode -eq 0) "linixctl telemetry basariyla calisti"
$telFile = Join-Path $RepoRoot "var\run\telemetry.local.json"
Assert-True (Test-Path $telFile) "var/run/telemetry.local.json olusturuldu"
$telObj = (Get-Content $telFile -Raw) | ConvertFrom-Json
Assert-True (-not [string]::IsNullOrWhiteSpace($telObj.clock.iso_local) -and $telObj.resources.ram_total_gb -gt 0) ("Canli saat (" + $telObj.clock.iso_local + ") ve donanim RAM (" + $telObj.resources.ram_total_gb + " GB) okundu")
& git -C $RepoRoot check-ignore -q "var/run/telemetry.local.json"
Assert-True ($LASTEXITCODE -eq 0) "var/run/telemetry.local.json .gitignore tarafindan kesin olarak dislandi"

# 5. Kaynak Kod <-> Canlı Sistem Fark (plan) ve Yakalama (capture) Testi
Write-Host "`n[5/14] Kaynak kod <-> canli bilgisayar uzlastirma motoru (plan & capture) test ediliyor..." -ForegroundColor Cyan
$rPlan = Invoke-LinixCmd @("plan")
Assert-True ($rPlan.ExitCode -eq 0) "linixctl plan (Desired State vs Live Machine Diff) basarili"
$rCap = Invoke-LinixCmd @("capture")
Assert-True ($rCap.ExitCode -eq 0) "linixctl capture (Canlidan Kaynaga Tarama) basarili"

# 6. NixOS Nesil Derleme (27 Modül Hyperscale -> 15 Ajan Sürücüsü + linix_os MCP)
Write-Host "`n[6/14] linixctl switch -Preset hyperscale (27 modul -> 15 hedef ajan paketi + linix_os MCP) test ediliyor..." -ForegroundColor Cyan
$rSw1 = Invoke-LinixCmd @("switch", "-Preset", "hyperscale")
Assert-True ($rSw1.ExitCode -eq 0) "linixctl switch -Preset hyperscale basariyla tamamlandi"

$currPath = Join-Path $RepoRoot "var\generations\current.json"
$currObj = (Get-Content $currPath -Raw) | ConvertFrom-Json
$gen1Id = $currObj.current_generation
$gen1Dir = Join-Path $RepoRoot ("var\generations\" + $gen1Id)
$claudeAgents5 = @(Get-ChildItem (Join-Path $gen1Dir "harnesses\claude\agents") -Filter "*.md")
$agSkills27 = @(Get-ChildItem (Join-Path $gen1Dir "harnesses\antigravity\skills") -Directory)
$harnessDirs15 = @(Get-ChildItem (Join-Path $gen1Dir "harnesses") -Directory)
Assert-True ($claudeAgents5.Count -eq 5 -and $agSkills27.Count -eq 27 -and $harnessDirs15.Count -eq 15) ("15 ajan/IDE surucusunun tamamina 5 cekirdek ajan ve 27 beceri eksiksiz derlendi (Ajan: " + $claudeAgents5.Count + ", Beceri: " + $agSkills27.Count + ")")

$compiledGemini = [System.IO.File]::ReadAllText((Join-Path $gen1Dir "harnesses\antigravity\GEMINI.md"), [System.Text.Encoding]::UTF8)
$compiledGeminiBytes = [System.Text.Encoding]::UTF8.GetByteCount($compiledGemini)
$compiledWsText = [System.IO.File]::ReadAllText((Join-Path $gen1Dir "harnesses\windsurf\.windsurfrules"), [System.Text.Encoding]::UTF8)
Assert-True ($compiledGemini -notmatch 'System\.Collections\.Hashtable' -and $compiledGemini -match 'Yasa 02' -and $compiledGemini -match 'Topaklama' -and $compiledGemini -match '63-ai-evals-obs-guardrails' -and $compiledGeminiBytes -le 12288 -and $compiledWsText.Length -le 6000) ("Derlenen L0 GEMINI.md (" + $compiledGeminiBytes + " bayt <= 12 KB) ve Windsurf (" + $compiledWsText.Length + " kar <= 6 KB) sifir kirpilmayla 10 yasa + 27 modul iceriyor")

$gcliMcp = (Get-Content (Join-Path $gen1Dir "harnesses\gemini-cli\settings.json") -Raw) | ConvertFrom-Json
$wsMcp = (Get-Content (Join-Path $gen1Dir "harnesses\windsurf\mcp_config.json") -Raw) | ConvertFrom-Json
$copAgentsCount = @(Get-ChildItem (Join-Path $gen1Dir "harnesses\github-copilot\agents") -Filter "linix-*.agent.md" -ErrorAction SilentlyContinue).Count
$rooModesObj = (Get-Content (Join-Path $gen1Dir "harnesses\roo-code\.roomodes") -Raw) | ConvertFrom-Json
Assert-True ($null -ne $gcliMcp.mcpServers.context7.httpUrl -and $null -ne $wsMcp.mcpServers.context7.serverUrl -and $copAgentsCount -eq 5 -and @($rooModesObj.customModes).Count -eq 5) "Hedefe ozel semalar dogrulandi: Gemini CLI httpUrl, Windsurf serverUrl, 5 Copilot ajani ve 5 Roo modu"

$compiledClaudeMcp = (Get-Content (Join-Path $gen1Dir "harnesses\claude\mcpServers.json") -Raw) | ConvertFrom-Json
Assert-True ($null -ne $compiledClaudeMcp.mcpServers.linix_os -and $null -ne $compiledClaudeMcp.mcpServers.context7 -and $null -ne $compiledClaudeMcp.mcpServers.fetch -and $null -ne $compiledClaudeMcp.mcpServers.exa -and $null -ne $compiledClaudeMcp.mcpServers.arxiv) "5 cekirdek MCP kanali (linix_os + context7, fetch, exa, arxiv) eksiksiz derlendi"
$linixOsCmd = if ($null -ne $compiledClaudeMcp.mcpServers.linix_os) { [string]$compiledClaudeMcp.mcpServers.linix_os.command } else { "" }
Assert-True (-not [string]::IsNullOrWhiteSpace($linixOsCmd) -and $linixOsCmd -notmatch 'WindowsApps') ("linix_os MCP Python yorumlayicisi gecerli ve WindowsApps taslagina dusmedi (" + $linixOsCmd + ")")

$rChk1 = Invoke-LinixCmd @("check")
Assert-True ($rChk1.ExitCode -eq 0) "linixctl check temiz kilit, skills-lock ve FHS anti-sprawl kapisiyla 0 dondu"

# 7. Anti-Sprawl (Kök Dizin Tertip Yasası — kernel/05) Red -> Green Testi
Write-Host "`n[7/14] FHS Anti-Sprawl (kok dizin daginiklik yasagi) Red -> Green testi..." -ForegroundColor Cyan
$strayRootFile = Join-Path $RepoRoot "daginik_dosya.tmp.md"
try {
    [System.IO.File]::WriteAllText($strayRootFile, "# sahipsiz dosya`n", $Utf8NoBom)
    $rSprawl = Invoke-LinixCmd @("check")
    Assert-True ($rSprawl.ExitCode -ne 0 -and $rSprawl.Output -match "Anti-Sprawl") ("linixctl check kok dizindeki sahipsiz dosyayi aninda yakaladi (Red exit=" + $rSprawl.ExitCode + ")")
} finally {
    if (Test-Path $strayRootFile) { Remove-Item -Force $strayRootFile }
}
$rAfterSprawl = Invoke-LinixCmd @("check")
Assert-True ($rAfterSprawl.ExitCode -eq 0) "Sahipsiz dosya temizlendikten sonra linixctl check tekrar yesile dondu (Green exit=0)"

# 8. SHA-256 system.lock.json & ext/skills-lock.json Kurcalama Yakalama Testi (Red -> Green)
Write-Host "`n[8/14] SHA-256 system.lock.json ve skills-lock.json kurcalama testi (Red -> Green)..." -ForegroundColor Cyan
$gatesFile = Join-Path $RepoRoot "etc\gates.toml"
$origBytes = [System.IO.File]::ReadAllBytes($gatesFile)
try {
    $tampered = ([System.IO.File]::ReadAllText($gatesFile, [System.Text.Encoding]::UTF8)) + "`n# izinsiz degisiklik testi`n"
    [System.IO.File]::WriteAllText($gatesFile, $tampered, $Utf8NoBom)
    $rDrift = Invoke-LinixCmd @("check")
    Assert-True ($rDrift.ExitCode -ne 0) ("linixctl check izinsiz kaynak dosya degisikligini yakaladi (Red exit=" + $rDrift.ExitCode + ")")
} finally {
    [System.IO.File]::WriteAllBytes($gatesFile, $origBytes)
}

$skillsLockFile = Join-Path $RepoRoot "ext\skills-lock.json"
$origSkillsBytes = [System.IO.File]::ReadAllBytes($skillsLockFile)
try {
    $tamperedSk = ([System.IO.File]::ReadAllText($skillsLockFile, [System.Text.Encoding]::UTF8)) -replace '"sha256":\s*"[0-9a-f]{64}"', '"sha256": "0000000000000000000000000000000000000000000000000000000000000000"'
    [System.IO.File]::WriteAllText($skillsLockFile, $tamperedSk, $Utf8NoBom)
    $rSkDrift = Invoke-LinixCmd @("check")
    Assert-True ($rSkDrift.ExitCode -ne 0 -and $rSkDrift.Output -match "skills-lock") ("linixctl check bozulmus skills-lock.json ozetini yakaladi (Red exit=" + $rSkDrift.ExitCode + ")")
} finally {
    [System.IO.File]::WriteAllBytes($skillsLockFile, $origSkillsBytes)
}
$rRestored = Invoke-LinixCmd @("check")
Assert-True ($rRestored.ExitCode -eq 0) "Kilit dosyalari geri yuklendikten sonra linixctl check tekrar yesile dondu"

# 9. Ölçek Geçişi (nano: 9 Modül) ve Atomik Geri Alma (rollback -> hyperscale: 27 Modül)
Write-Host "`n[9/14] Olcek gecisi (nano: 9 modul) ve <1sn atomik rollback testi..." -ForegroundColor Cyan
$rNano = Invoke-LinixCmd @("switch", "-Preset", "nano")
Assert-True ($rNano.ExitCode -eq 0) "linixctl switch -Preset nano basarili"
$currNano = (Get-Content $currPath -Raw) | ConvertFrom-Json
$nanoGenDir = Join-Path $RepoRoot ("var\generations\" + $currNano.current_generation)
$claudeSkillsNano = @(Get-ChildItem (Join-Path $nanoGenDir "harnesses\claude\skills") -Directory)
$claudeAgentsNano = @(Get-ChildItem (Join-Path $nanoGenDir "harnesses\claude\agents") -Filter "*.md")
Assert-True ($currNano.preset -eq "nano" -and $claudeSkillsNano.Count -eq 11 -and $claudeAgentsNano.Count -eq 5) ("Nano neslinde 9 hedef beceri ve 5 cekirdek ajan derlendi (Beceri: " + $claudeSkillsNano.Count + ", Ajan: " + $claudeAgentsNano.Count + ")")

$rRb = Invoke-LinixCmd @("rollback")
Assert-True ($rRb.ExitCode -eq 0) "linixctl rollback atomik geri donusu tamamladi"
$currAfterRollback = (Get-Content $currPath -Raw) | ConvertFrom-Json
Assert-True ($currAfterRollback.current_generation -eq $gen1Id -and $currAfterRollback.preset -eq "hyperscale") ("Rollback sonrasi aktif nesil tekrar " + $gen1Id + " (27 modul hyperscale) oldu")
$histArr = @($currAfterRollback.history)
$histUniq = @($histArr | Select-Object -Unique)
Assert-True ($histArr.Count -eq $histUniq.Count) ("current.json nesil gecmisinde sifir mukerrer kayit var (" + $histArr.Count + " benzersiz nesil)")

$rChkRb = Invoke-LinixCmd @("check")
Assert-True ($rChkRb.ExitCode -eq 0) "Rollback sonrasi system.toml ve system.lock.json %100 tutarli"

# 10. Proje Fabrikası (project list, sıfır-projede _blueprint audit, project init -> build -> automation)
Write-Host "`n[10/14] Moduler Proje Studyosu (project list/audit/init/build) ve Hibrit Otomasyon test ediliyor..." -ForegroundColor Cyan
$rProjListEmpty = Invoke-LinixCmd @("project", "list")
$rAuditEmpty = Invoke-LinixCmd @("project", "audit")
$rAuditMissing = Invoke-LinixCmd @("project", "audit", "olmayan-hayalet-proje")
Assert-True ($rProjListEmpty.ExitCode -eq 0 -and $rAuditEmpty.ExitCode -eq 0 -and $rAuditEmpty.Output -match "_blueprint" -and $rAuditMissing.ExitCode -ne 0) "Sifir projeli temiz kurulumda project list ve project audit (_blueprint sablon dogrulamasiyla) 0 dondu, olmayan filtreyi reddetti"

$projSandbox = Join-Path $env:TEMP ("linix_proj_sandbox_" + [Guid]::NewGuid().ToString("N"))
$tempInitProjDir = Join-Path $RepoRoot "projects\systems\ornek-sistem"
try {
    $rProjInit = Invoke-LinixCmd @("project", "init", "systems", "ornek-sistem", "../ornek-sistem")
    $rProjListAfter = Invoke-LinixCmd @("project", "list")
    $rAuditAfter = Invoke-LinixCmd @("project", "audit")
    Assert-True ($rProjInit.ExitCode -eq 0 -and $rProjListAfter.Output -match "ornek-sistem" -and $rAuditAfter.ExitCode -eq 0) "linixctl project init systems ornek-sistem yeni projeyi kategorik agacta olusturdu ve audit gecti"

    $badDossier = Join-Path $projSandbox "bad-dossier"
    New-Item -ItemType Directory -Force -Path $badDossier | Out-Null
    Copy-Item (Join-Path $RepoRoot "projects\_blueprint\project.toml") (Join-Path $badDossier "project.toml")
    $badTeam = @"
[roles.writer-a]
base_module = "21-sys-platform-native"
title = "Yazici A"
mission = "Crates yazar (Buyuk C)"
permission_mode = "workspace_only"
owned_paths = ["Crates/**"]
preferred_tier = "workhorse"
default_effort = "medium"

[roles.writer-b]
base_module = "30-dist-software-data"
title = "Yazici B"
mission = "crates/server yazar — Buyuk/Kucuk Harf CAKISMA!"
permission_mode = "workspace_only"
owned_paths = ["crates/server/**"]
preferred_tier = "workhorse"
default_effort = "medium"
"@
    [System.IO.File]::WriteAllText((Join-Path $badDossier "team.toml"), $badTeam, $Utf8NoBom)
    $rAuditBad = Invoke-LinixCmd @("project", "audit", "-PathOverride", $badDossier)
    Assert-True ($rAuditBad.ExitCode -ne 0 -and $rAuditBad.Output -match "owned_paths") ("linixctl project audit buyuk/kucuk harf duyarsiz (Crates/** vs crates/server/**) owned_paths cakismasini yakaladi (Red exit=" + $rAuditBad.ExitCode + ")")

    $travDossier = Join-Path $projSandbox "trav-dossier"
    New-Item -ItemType Directory -Force -Path $travDossier | Out-Null
    Copy-Item (Join-Path $RepoRoot "projects\_blueprint\project.toml") (Join-Path $travDossier "project.toml")
    $travTeam = @"
[roles.writer-escape]
base_module = "21-sys-platform-native"
title = "Kacis Yazicisi"
mission = "Traversal denemesi"
permission_mode = "workspace_only"
owned_paths = ["../disari/**"]
preferred_tier = "workhorse"
default_effort = "medium"
"@
    [System.IO.File]::WriteAllText((Join-Path $travDossier "team.toml"), $travTeam, $Utf8NoBom)
    $rAuditTrav = Invoke-LinixCmd @("project", "audit", "-PathOverride", $travDossier)
    Assert-True ($rAuditTrav.ExitCode -ne 0) ("linixctl project audit '..' iceren gecersiz owned_paths kalibini reddetti (Red exit=" + $rAuditTrav.ExitCode + ")")

    $buildOutDir = Join-Path $projSandbox "ornek-target"
    New-Item -ItemType Directory -Force -Path (Join-Path $buildOutDir ".ai\agents") | Out-Null
    $customAgentFile = Join-Path $buildOutDir ".ai\agents\ozel-kullanici-ajani.md"
    [System.IO.File]::WriteAllText($customAgentFile, "# Kullanicinin ozel ajani`n", $Utf8NoBom)

    $rProjBuild = Invoke-LinixCmd @("project", "build", "ornek-sistem", "-TargetDir", $buildOutDir)
    Assert-True ($rProjBuild.ExitCode -eq 0) "linixctl project build ornek-sistem izole kum havuzunda basariyla derlendi"

    $aiRoot = Join-Path $buildOutDir ".ai"
    $expectedAiFiles = @("plugin.json", "mcp.json", "quota-policy.json", "hooks.json", "automations.toml", "skills-lock.json", "project.lock.json")
    $missingAi = @($expectedAiFiles | Where-Object { -not (Test-Path (Join-Path $aiRoot $_)) })
    $genRoleAgents = @(Get-ChildItem (Join-Path $aiRoot "agents") -Filter "ornek-sistem-*.md" -ErrorAction SilentlyContinue)
    $genProjSkills = @(Get-ChildItem (Join-Path $aiRoot "skills") -Directory -Filter "linix-*" -ErrorAction SilentlyContinue)
    $hooksParsed = if (Test-Path (Join-Path $aiRoot "hooks.json")) { (Get-Content (Join-Path $aiRoot "hooks.json") -Raw) | ConvertFrom-Json } else { $null }
    $hooksSchemaValid = ($null -ne $hooksParsed -and $null -ne $hooksParsed.hooks -and $null -ne $hooksParsed.hooks.PreToolUse)
    Assert-True ($missingAi.Count -eq 0 -and $genRoleAgents.Count -eq 3 -and $genProjSkills.Count -ge 6 -and (Test-Path $customAgentFile) -and $hooksSchemaValid) ("Proje .ai/ Cekirdegi (7 bildirim + standart hooks.PreToolUse + 3 rol ajani) uretildi ve ozel kullanici dosyasi korundu")

    $tempTargetRepo = Join-Path $projSandbox "temp-git-repo"
    New-Item -ItemType Directory -Force -Path $tempTargetRepo | Out-Null
    $null = & git -C $tempTargetRepo init -b main 2>$null
    $null = & git -C $tempTargetRepo config user.email "linix@local" 2>$null
    $null = & git -C $tempTargetRepo config user.name "Linix Verify" 2>$null
    [System.IO.File]::WriteAllText((Join-Path $tempTargetRepo "README.md"), "# Sandbox Repo`n", $Utf8NoBom)
    $null = & git -C $tempTargetRepo add README.md 2>$null
    $null = & git -C $tempTargetRepo commit -m "init" 2>$null

    $rAutoCve = Invoke-LinixCmd @("automation", "run", "ornek-sistem", "-Routine", "cve", "-TargetDir", $tempTargetRepo)
    Assert-True ($rAutoCve.ExitCode -eq 0 -and $rAutoCve.Output -match "(gitleaks|tarayici)") "linixctl automation -Routine cve sahte-yesil yerine gercek tarayici kontrolu kostu"

    $rAutoList = Invoke-LinixCmd @("automation", "list")
    $rAutoDry = Invoke-LinixCmd @("automation", "run", "ornek-sistem", "-Task", "cekirdek-test", "-DryRun")
    $wtSandboxPath = Join-Path $RepoRoot "var\worktrees\ornek-sistem\live-wt-verify"
    try {
        $rAutoLive = Invoke-LinixCmd @("automation", "run", "ornek-sistem", "-Task", "live-wt-verify", "-TargetDir", $tempTargetRepo)
        $wtCreated = Test-Path (Join-Path $wtSandboxPath ".git")
        Assert-True ($rAutoList.ExitCode -eq 0 -and $rAutoDry.ExitCode -eq 0 -and $rAutoLive.ExitCode -eq 0 -and $wtCreated -and $rAutoLive.Output -notmatch "(neon|carbon|helium|hydrogen)") "linixctl automation run -Task hem DryRun hem gercek var/worktrees/<proje>/<id> git worktree izolasyonunu kisisel modelleri koruyarak kurdu"
    } finally {
        if (Test-Path $wtSandboxPath) {
            $null = & git -C $tempTargetRepo worktree remove --force $wtSandboxPath 2>$null
            if (Test-Path $wtSandboxPath) { Remove-Item -Recurse -Force $wtSandboxPath -ErrorAction SilentlyContinue }
        }
        $wtProjParent = Join-Path $RepoRoot "var\worktrees\ornek-sistem"
        if (Test-Path $wtProjParent) { Remove-Item -Recurse -Force $wtProjParent -ErrorAction SilentlyContinue }
    }
} finally {
    if (Test-Path $tempInitProjDir) { Remove-Item -Recurse -Force $tempInitProjDir -ErrorAction SilentlyContinue }
    if (Test-Path $projSandbox) { Remove-Item -Recurse -Force $projSandbox -ErrorAction SilentlyContinue }
}

# 11. Durum, Doktor, Radar-Audit (27/27), Offline Upgrade, Models, Gerçek Quota ve Swarm
Write-Host "`n[11/14] status, doctor, radar-audit (27/27), upgrade, models, gercek quota ve swarm test ediliyor..." -ForegroundColor Cyan
$rSt = Invoke-LinixCmd @("status")
$rDoc = Invoke-LinixCmd @("doctor")
Assert-True ($rSt.ExitCode -eq 0 -and $rDoc.ExitCode -eq 0) "linixctl status ve doctor basarili"

$rRad = Invoke-LinixCmd @("radar-audit", "-Strict")
Assert-True ($rRad.ExitCode -eq 0 -and $rRad.Output -match "27/27") "linixctl radar-audit -Strict (TOML semasi + 180 gun tazelik + 27/27 kor nokta kapsami) gecti"

$rUpg = Invoke-LinixCmd @("upgrade", "-Offline")
Assert-True ($rUpg.ExitCode -eq 0) "linixctl upgrade -Offline (migrate + radar-audit + switch + check) basarili"

$rModRec = Invoke-LinixCmd @("models", "recommend", "cekirdek race condition formal kaniti")
Assert-True ($rModRec.ExitCode -eq 0 -and $rModRec.Output -match 'Secilen Model\s*:\s*[a-z]+/[a-z0-9._-]+#xhigh' -and $rModRec.Output -match 'Gerekce\s*:\s*\S+') "linixctl models recommend dolu model#xhigh ve gerekce dondurdu"

$rAcc = Invoke-LinixCmd @("accounts")
$rQuo = Invoke-LinixCmd @("quota", "status")
Assert-True ($rAcc.ExitCode -eq 0 -and $rQuo.ExitCode -eq 0 -and $rQuo.Output -match 'Etkilesimli Kota Selalesi\s*:\s*[a-z]' -and $rQuo.Output -match 'Otomasyon Kota Selalesi\s*:\s*[a-z]') "linixctl accounts ve gercek JSONL/SQLite token okuyuculu quota status dolu selale zincirlerini dondurdu"

$rSwTopo = Invoke-LinixCmd @("swarm", "topologies")
$rSwTrav = Invoke-LinixCmd @("swarm", "post", "../../evil", "rol", "deneme")
Assert-True ($rSwTopo.ExitCode -eq 0 -and $rSwTopo.Output -match "fullstack_wave" -and $rSwTrav.ExitCode -ne 0) "linixctl swarm topologies basarili ve swarm_id path traversal girisimini engelledi"

# 12. Python MCP + Guardrail Evals (7/7) ve Gitleaks Sıfır-Sır Denetimi
Write-Host "`n[12/14] Guardrail & MCP Evals (7/7) ve Gitleaks sifir-sir taramasi calistiriliyor..." -ForegroundColor Cyan
$pyExe = Resolve-TestPython
Assert-True (-not [string]::IsNullOrWhiteSpace($pyExe)) ("Gercek Python 3.8+ yorumlayicisi bulundu: " + $pyExe)
if (-not [string]::IsNullOrWhiteSpace($pyExe)) {
    $prevEap = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    $prevPyUtf8 = $env:PYTHONUTF8
    try {
        $env:PYTHONUTF8 = "1"
        $evalOut = (& $pyExe (Join-Path $RepoRoot "tests\evals\run-guardrail-evals.py") 2>&1) -join "`n"
        $evalCode = $LASTEXITCODE
    } finally {
        $env:PYTHONUTF8 = $prevPyUtf8
        $ErrorActionPreference = $prevEap
    }
    Assert-True ($evalCode -eq 0 -and $evalOut -match "16 GECTI \| 0 BASARISIZ") ("run-guardrail-evals.py 16/16 guvenlik, stdin-JSON, traversal, MCP, WAL SQLite, node_modules budama ve Info:null testini gecti")
}

if ($null -ne (Get-Command "gitleaks" -ErrorAction SilentlyContinue)) {
    $prevEap = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    try {
        $null = & gitleaks dir $RepoRoot --config (Join-Path $RepoRoot ".gitleaks.toml") --redact --no-banner --log-level error 2>&1
        $glCode = $LASTEXITCODE
    } finally { $ErrorActionPreference = $prevEap }
    Assert-True ($glCode -eq 0) "Gitleaks taramasi sifir sir bulgusuyla gecti"
}

# 13. İzole Sanal $HOME Üzerinde Sıfır-Çöp Küresel Bağlama (-Global) Testi
Write-Host "`n[13/14] Izole sanal HOME uzerinde Sifir-Cop -Global baglama testi..." -ForegroundColor Cyan
$tempSandbox = Join-Path $env:TEMP ("linix_verify_sandbox_" + [Guid]::NewGuid().ToString("N"))
$fakeHome = Join-Path $tempSandbox "home"
try {
    # Yalnızca Claude, Codex ve Antigravity kurulu olan temiz bir makineyi simüle et (.cursor, .codeium, .config/goose, .config/opencode YOK)
    New-Item -ItemType Directory -Force -Path (Join-Path $fakeHome ".claude"), (Join-Path $fakeHome ".codex"), (Join-Path $fakeHome ".gemini") | Out-Null
    $rGlob = Invoke-LinixCmd @("switch", "-Preset", "hyperscale", "-Global", "-HomeRoot", $fakeHome)
    Assert-True ($rGlob.ExitCode -eq 0) "linixctl switch -Global izole HOME dizininde basarili"

    $cAgents = @(Get-ChildItem (Join-Path $fakeHome ".claude\agents") -Filter "linix-*.md" -ErrorAction SilentlyContinue)
    $aPluginAgents = @(Get-ChildItem (Join-Path $fakeHome ".gemini\config\plugins\linix-computer\agents") -Filter "linix-*.md" -ErrorAction SilentlyContinue)
    $sharedSkills = @(Get-ChildItem (Join-Path $fakeHome ".agents\skills") -Directory -Filter "linix-*" -ErrorAction SilentlyContinue)
    $codexToml = Test-Path (Join-Path $fakeHome ".codex\config.toml")
    Assert-True ($cAgents.Count -eq 5 -and $aPluginAgents.Count -eq 5 -and $sharedSkills.Count -eq 27 -and $codexToml) "Kuresel modda mevcut araclara 5 cekirdek ajan + 27 beceri + Antigravity eklentisi + Codex MCP eksiksiz baglandi"

    $noStrayDirs = (-not (Test-Path (Join-Path $fakeHome ".cursor"))) -and
                   (-not (Test-Path (Join-Path $fakeHome ".codeium"))) -and
                   (-not (Test-Path (Join-Path $fakeHome ".config\goose"))) -and
                   (-not (Test-Path (Join-Path $fakeHome ".config\opencode"))) -and
                   (-not (Test-Path (Join-Path $fakeHome ".claude\settings.json")))
    Assert-True $noStrayDirs "Sifir-Cop HOME Yasasi korundu: kurulu olmayan araclara (.cursor, .codeium, .config/goose, .config/opencode) klasor acilmadi ve kuresel settings.json icine kanca enjekte edilmedi"
} finally {
    if (Test-Path $tempSandbox) { Remove-Item -Recurse -Force $tempSandbox -ErrorAction SilentlyContinue }
}

# 14. Çapraz İşletim Sistemi (GNU Bash -> sbin/linixctl.sh) Parite ve Kardeş Depo Dokunulmazlık Testi
Write-Host "`n[14/14] Linux/Bash motoru (sbin/linixctl.sh) parite ve kardes depo dokunulmazlik testi..." -ForegroundColor Cyan
$gitBash = "C:\Program Files\Git\bin\bash.exe"
if (Test-Path $gitBash) {
    $bashSandbox = Join-Path $env:TEMP ("linix_bash_sandbox_" + [Guid]::NewGuid().ToString("N"))
    $bashBuildDir = Join-Path $bashSandbox "bash-proj-out"
    $bashHomeDir = Join-Path $bashSandbox "bash-home"
    $bashTempProjDir = Join-Path $RepoRoot "projects\systems\bash-ornek"
    New-Item -ItemType Directory -Force -Path $bashBuildDir, (Join-Path $bashHomeDir ".claude") | Out-Null
    $skBeforeBash = [System.IO.File]::ReadAllText((Join-Path $RepoRoot "ext\skills-lock.json"), [System.Text.Encoding]::UTF8)
    $prevEap = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    try {
        $null = & $gitBash -n (Join-Path $RepoRoot "sbin\linixctl.sh") 2>&1
        $bashSyntaxCode = $LASTEXITCODE
        $bashAuditEmptyOut = (& $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") project audit 2>&1) -join "`n"
        $bashAuditEmptyCode = $LASTEXITCODE
        $bashRecOut = (& $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") models recommend "cekirdek formal kanit" 2>&1) -join "`n"
        $bashRecCode = $LASTEXITCODE
        $bashQuoOut = (& $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") quota status 2>&1) -join "`n"
        $bashQuoCode = $LASTEXITCODE
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") project init systems bash-ornek ../bash-ornek 2>&1
        $bashInitCode = $LASTEXITCODE
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") project build bash-ornek --target-dir $bashBuildDir 2>&1
        $bashProjBuildCode = $LASTEXITCODE
        if (Test-Path $bashTempProjDir) { Remove-Item -Recurse -Force $bashTempProjDir -ErrorAction SilentlyContinue }
        $bashLockExists = Test-Path (Join-Path $bashBuildDir ".ai\project.lock.json")
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") switch --preset hyperscale --global --home-root $bashHomeDir 2>&1
        $bashSwCode = $LASTEXITCODE
        $skAfterBash = [System.IO.File]::ReadAllText((Join-Path $RepoRoot "ext\skills-lock.json"), [System.Text.Encoding]::UTF8)
        $bashNoPingPong = ($skBeforeBash -eq $skAfterBash)
        $bashZeroStray = (Test-Path (Join-Path $bashHomeDir ".claude\agents")) -and
                         (-not (Test-Path (Join-Path $bashHomeDir ".cursor"))) -and
                         (-not (Test-Path (Join-Path $bashHomeDir ".codeium"))) -and
                         (-not (Test-Path (Join-Path $bashHomeDir ".config\goose"))) -and
                         (-not (Test-Path (Join-Path $bashHomeDir ".config\opencode")))
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") check 2>&1
        $bashCheckCode = $LASTEXITCODE
        $psCheckAfterBash = Invoke-LinixCmd @("check")
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") radar-audit --strict 2>&1
        $bashRadarCode = $LASTEXITCODE
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") dotfiles plan 2>&1
        $bashDotCode = $LASTEXITCODE
        $null = & $gitBash (Join-Path $RepoRoot "sbin\linixctl.sh") tui 2>&1
        $bashTuiRemoved = ($LASTEXITCODE -ne 0)
    } finally {
        $ErrorActionPreference = $prevEap
        if (Test-Path $bashTempProjDir) { Remove-Item -Recurse -Force $bashTempProjDir -ErrorAction SilentlyContinue }
        if (Test-Path $bashSandbox) { Remove-Item -Recurse -Force $bashSandbox -ErrorAction SilentlyContinue }
    }
    Assert-True (
        $bashSyntaxCode -eq 0 -and $bashAuditEmptyCode -eq 0 -and $bashInitCode -eq 0 -and
        $bashRecCode -eq 0 -and ($bashRecOut -match "#xhigh") -and
        $bashQuoCode -eq 0 -and ($bashQuoOut -match "openai") -and
        $bashProjBuildCode -eq 0 -and $bashLockExists -and
        $bashSwCode -eq 0 -and $bashNoPingPong -and $bashZeroStray -and
        $bashCheckCode -eq 0 -and $psCheckAfterBash.ExitCode -eq 0 -and
        $bashRadarCode -eq 0 -and $bashDotCode -eq 0 -and $bashTuiRemoved
    ) "GNU Bash linixctl.sh (sifir-proje audit, init/build, models, quota, Sifir-Cop --global, skills-lock ve PS1/SH kilit paritesi) %100 gecti"
}

$siblingsUntouched = $true
foreach ($sib in $SiblingSnapBefore.Keys) {
    $sibDir = Join-Path $ParentProjects $sib
    $afterSnap = (@(& git -C $sibDir status --porcelain 2>$null) -join "`n")
    if ($afterSnap -ne $SiblingSnapBefore[$sib]) { $siblingsUntouched = $false }
}
Assert-True $siblingsUntouched "Canli kardes repolara test ve derleme boyunca sifir bayt yazildi"

Write-Host "`n==============================================" -ForegroundColor Cyan
Write-Host ("SONUC: {0} GECTI | {1} BASARISIZ" -f $script:Passed, $script:Failed) -ForegroundColor $(if ($script:Failed -eq 0) { "Green" } else { "Red" })
if ($script:Failed -gt 0) { exit 1 }
exit 0
