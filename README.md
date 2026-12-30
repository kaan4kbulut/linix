# Linix (`v3.1` — Sıfırdan Başlangıç Şablonu)

> **Kullanıcısının İnsan ve Yapay Zekâ Olduğu, Linux Çekirdeği + Sıkı FHS Dizin Tertibi + NixOS Deklaratif Yapılandırma + Proje-Özel Modüler AI Stüdyosu Mimarisinde Yaşayan Bilgi ve Bilgisayar İşletim Sistemi**

`Linix` kapalı kutu bir ikili yazılım değildir. Tüm bilgisayar ve yapay zekâ mühendisliği evrenini (**10 değişmez çekirdek yasası** + **27 modüler disiplin** + **15 ajan sürücüsü** + **sıfır bağımlılıklı yerel `linix_os` MCP sunucusu**) tek bir bildirimsel kaynak ağaçta toplayan **Üst-Kaynak Kod (DNA)** sistemidir. Bu klasörü herhangi bir yapay zekâ ajanına bağladığında veya bilgisayarında etkinleştirdiğinde, ajanın bir işletim sistemi boot etmiş gibi canlı cihaz/tarih bilinciyle, derin mühendislik standartlarıyla ve kendini geliştiren kalıcı hafızayla çalışmaya başlar.

---

## 0. Sıfırdan Kurulum ve Hayata Geçirme (1 Dakika)

### Adım 1 — Kendi Sistem Kopyanı Al
- **Önerilen Yöntem (Kendi Özel Bulut Yedeğinle Başla):**
  Bu sayfanın sağ üstündeki yeşil **`Use this template` → `Create a new repository`** düğmesine tıkla, kendi GitHub hesabında **`Private` (Özel)** bir depo olarak oluştur ve bilgisayarına klonla (`git clone`).
  *(Avantajı: Sistemin kullandıkça öğrendiği dersleri, projelerini ve durumunu `./linix sync` ile kendi özel GitHub depona yedekler; ikinci bir bilgisayar veya ev sunucusu kurduğunda `./linix upgrade` ile kaldığın yerden devam edersin.)*
- **Hızlı Yerel Deneme Yöntemi:**
  Doğrudan `git clone https://github.com/kaan4kbulut/linix.git` ile indir (tüm özellikler çevrimdışı/yerel çalışır; istediğin zaman `gh repo create linix-computer --private --source=. --remote=origin --push` ile kendi özel yedeğine bağlayabilirsin).

### Adım 2 — Sistemi Boot Et (İki Yoldan Biri)

#### Yol A — Hiç Terminal Komutu Yazmadan, Doğrudan Yapay Zekâ Ajanıyla Boot
Klasörü kullandığın yapay zekâ aracında (**Antigravity, Claude Code, Cursor, Codex, OpenCode, Windsurf, Cline, VS Code Copilot** vb.) aç ve sohbete yalnızca şunu yaz:
> *"Sistemi başlat ve ilk kurulumu yap."*

Kök dizindeki önyükleme dosyaları (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`) otomatik devreye girer; ajan [`boot/FIRST_BOOT.md`](./boot/FIRST_BOOT.md) protokolünü okuyarak bilgisayarının donanımını ve kurulu araçlarını tarar (`doctor`), onayını alarak sistemi hazırlar.

#### Yol B — Terminalden 2 Komutla Tüm Bilgisayara Bağla
- **Windows (PowerShell):**
  ```powershell
  .\linix.cmd doctor          # Cihazı, donanımı ve kurulu AI araçlarını tarar
  .\linix.cmd switch -Global  # Kurulu AI ajanlarına 10 yasa, 27 modül ve MCP bağlar
  ```
- **Linux / Sunucu / macOS / WSL2 / Termux:**
  ```bash
  chmod +x linix sbin/linixctl.sh
  ./linix doctor
  ./linix switch --global
  ```
  *(Not: Yalnızca bu klasör içinde izole denemek istersen `-Global` / `--global` olmadan `./linix switch` çalıştırman yeterlidir. Küresel mod Sıfır-Çöp Kuralı uygular: yalnızca bilgisayarında gerçekten kurulu olan yapay zekâ araçlarına bağlanır.)*

### Adım 3 — Günlük Hayatta Nasıl Kullanılır?
1. **Her Sohbette Donanımlı Ajan:** Küresel bağlama sonrası bilgisayarın neresinde çalışırsan çalış, ajanın canlı saat/tarih/donanım telemetrisiyle (`kernel/35`), üstünkörü okuma ve erken kodlama yasağıyla (`kernel/02`), 5 eksenli otomatik eksik kapatmayla (`kernel/25`) ve görev zorluğuna göre model/efor/kota seçimiyle (`linix_os` MCP) çalışır.
2. **Yeni Proje Fabrikası (`<proje>/.ai/`):**
   ```powershell
   .\linix.cmd project init apps-and-media yeni-projem ../yeni-projem
   .\linix.cmd project build yeni-projem
   ```
   Hedef projene özel uzman ajan ekibi, dosya sahipliği sınırları (`owned_paths`), MCP bağlantıları ve güvenlik kancaları tek bir temiz `<proje>/.ai/` klasörüne derlenir.
3. **Öz-Gelişim ve Cihazlar Arası Senkronizasyon:** Öğrenilen her kalıcı ders (`./linix learn`), teknoloji keşfi (`./linix radar`) ve sistem durumu (`var/state/WORLD_STATE.md`) `./linix sync` ile kendi özel GitHub depona mühürlenir.

---

## 1. Temel Mimari İlkeler (`v3.1`)

1. **Sıfır Dağınıklık ve Linux Çekirdeği FHS Tertibi (`kernel/05`):**
   - Kök dizinde veya rastgele klasörlerde sahipsiz dosya barınamaz (`./linix check` Anti-Sprawl kapısı izinsiz her dosyayı reddeder).
   - Projeler kategorik ağaçta (`/projects/<kategori>/<proje>/`), açık kaynak referanslar `../oss/<kategori>/<repo>` hiyerarşisinde, geçici ajan çalışma kopyaları ise `.gitignore` korumalı `var/worktrees/<proje-veya-suru>/<rol>/` altında yaşar.
   - `./linix switch -Global` **Sıfır-Çöp `$HOME` Yasası** uygular: yalnızca bilgisayarda ikilisi veya ayar kökü bulunan araçlara yazar, kurulu olmayan IDE klasörlerini oluşturmaz.
2. **Canlı Model + Gerçek Benchmark + Otomatik Efor Yönlendirme (`sbin/linix-mcp.py`):**
   - `models.dev` + açık kaynak **SWE-bench** + **Aider Polyglot** kıyaslamaları ve 27 modül alan karnesi (`etc/models/domain-routing.toml`), sıfır bağımlılıklı yerel MCP sunucusu (`[mcp.linix_os]`) ile tüm 15 ajan sürücüsüne canlı sunulur.
3. **Gerçek Yerel JSONL/SQLite Kota Muhasebesi ve Kişisel Model Kalkanı:**
   - Claude Code JSONL (`message.usage`), Codex SQLite (`state_*.sqlite`) ve OpenCode (`opencode.db` salt-okunur `?mode=ro`) kayıtlarından gerçek `5s / 24s / 7g` token tüketimi okunur; hiçbir mesaj metni veya sır okunmaz.
   - Kullanıcının etkileşimli sınır modelleri (`neon`, `carbon`, `helium`, `hydrogen`) arka plan otomasyonlarına karşı kesin olarak korunur.
4. **Modüler Proje Stüdyosu ve Hibrit Denetimli Otomasyon (`./linix project` & `./linix automation`):**
   - `/projects/<kategori>/<proje-id>/` altındaki `project.toml` ve `team.toml` sözleşmeleri, `./linix project audit` ile yazılabilir `owned_paths` çakışmalarına karşı denetlenir ve `./linix project build` ile hedef projenin tek bir temiz `<proje>/.ai/` Stüdyo Çekirdeğine (`agents/`, `skills/`, `mcp.json`, `quota-policy.json`, `hooks.json`, `automations.toml`, `skills-lock.json`, `project.lock.json`) derlenir.

---

## 2. FHS + NixOS Dizin Ağacı

```text
linix/
├── system.toml                 # NixOS configuration.nix karşılığı ana kaynak bildirimi (v3.1.0)
├── system.lock.json            # Tüm bildirimsel dosyaların LF-normalize SHA-256 içerik kilidi
├── linix / linix.cmd           # Çapraz platform yönetim komutu (-> sbin/linixctl.*)
├── AGENTS.md | CLAUDE.md | GEMINI.md | .cursorrules   # Evrensel ajan MBR önyükleme kancaları
│
├── boot/                       # AI BIOS & Önyükleyici (INIT, FIRST_BOOT, RECOVERY)
├── kernel/                     # 10 Değişmez Çekirdek Yasası (00 Anayasa, 02 Derin Anlama, 05 FHS Tertibi, 10 Güvenlik, 20 Radar, 25 Niyet, 30 Kalite, 35 Telemetri, 40 Bellek, 45 Model-Efor-Kota-Swarm)
├── etc/                        # Yapılandırılmış Sistem Politikaları (presets/, hosts/, models/, accounts/, swarms/, dotfiles/, automations/, gates.toml)
├── pkg/                        # Bildirimsel bilgisayar programları kataloğu (apps.toml)
├── repos/                      # Kişisel projeler ve kategorik açık kaynak (../oss/<kategori>/<repo>) kataloğu
├── projects/                   # Kategorik Proje Ağacı (INDEX.md, _blueprint/, games-and-netcode/, systems/, apps-and-media/, hardware-and-iot/, research-labs/)
├── modules/                    # 27 Yüklenebilir Uzman Modül (108 sözleşme dosyası; 60..67 AI Mühendisliği & Çok-Modlu AI ayrımı)
├── workflows/                  # Çok-ajanlı takım, 5-Eksenli Derin Araştırma/Kör Nokta, Ar-Ge ve Denetimli Otomasyon boru hatları
├── ext/                        # MCP sunucuları (linix_os, context7, fetch, exa, arxiv...), korkuluk kancaları (pre-tool-guard.py), skills-lock.json ve araç zincirleri
├── harnesses/                  # 15 hedef ajan/IDE sürücü şeması
├── usr/share/                  # Yaşayan Külliyat: radar/, models/ (Matris & Benchmark Özeti), atlas/, design/, templates/
├── sbin/                       # Derleyici/uzlaştırıcı (linixctl.ps1, linixctl.sh), yerel MCP sunucusu (linix-mcp.py) ve şema geçişleri (migrations/)
├── var/                        # Canlı Telemetri (run/), Durum (state/), Hafıza (memory/), Nesiller (generations/) ve İzole Worktree Havuzu (worktrees/)
├── mnt/                        # Çalışma alanı bağlama tablosu (projects.toml)
└── tests/                      # Deterministik TDD paketi (verify-linixos.ps1) ve Korkuluk/MCP Evals (tests/evals/)
```

---

## 3. Yönetim, Proje Stüdyosu ve Doğrulama Komutları (`./linix`)

```powershell
.\linix.cmd status              # Aktif nesil, ölçek profili, 27 modül ve bilişsel hafıza özeti
.\linix.cmd telemetry           # Canlı saat/tarih, cihaz kimliği, RAM/Disk/GPU/termal öz-farkındalık (/proc)
.\linix.cmd check               # FHS Anti-Sprawl, 10 yasa, 27 modül, skills-lock.json, SHA-256 kilit ve gitleaks kapısı
.\linix.cmd switch              # Yeni atomik nesil (gen-NNNN) derle ve etkinleştir (-Preset nano|growth|hyperscale [-Global])
.\linix.cmd rollback            # < 1 saniyede önceki sağlam nesle atomik geri dön
.\linix.cmd models              # Aktif 5-kademeli model+efor yönlendiricisini göster ('models sync' ile models.dev + SWE-bench + Aider çek)
.\linix.cmd models recommend "görev" # Göreve ve modüle en uygun (Model Sınıfı + Benchmark + Efor) öner
.\linix.cmd accounts            # Sıfır-sır AI CLI, ortam anahtarı (Var/Yok) ve yerel oturum keşfi ('login <ad>' ile giriş)
.\linix.cmd quota               # Gerçek JSONL/SQLite 5s/24s/7g token tüketimi, 429 soğuma sayacı ve aktif şelale
.\linix.cmd project list        # Kategorik /projects/ ağacındaki tüm projeleri ve ekip durumunu listele
.\linix.cmd project init <kat> <id> # _blueprint şablonundan kategorik ağaçta yeni proje sözleşmesi başlat
.\linix.cmd project audit       # Proje modüllerini ve yazılabilir owned_paths dosya sahipliği ayrıklığını denetle
.\linix.cmd project build <id>  # Proje için izole <proje>/.ai/ Stüdyo Çekirdeğini (ekip ajanları, MCP, kancalar, kota) derle
.\linix.cmd automation list     # Rutin bakım takvimini ve proje-özel hibrit denetimli otomasyon kapılarını listele
.\linix.cmd automation run <id> -Task <gorev> -DryRun # Kişisel modelleri koruyarak izole worktree görev dalgası planla
.\linix.cmd swarm topologies    # Karatahta (BOARD.md) + var/worktrees/ çok-ajanlı sürü topolojileri
.\linix.cmd dotfiles plan       # Omarchy-tarzı geliştirici şablonları (etc/dotfiles/) ile canlı ayarların salt-okunur farkı
.\linix.cmd migrate             # Sürüm şeması geçişlerini (sbin/migrations/) idempotent uygula
.\linix.cmd radar-audit -Strict # Radar TOML şemasını, 180 günlük bayatlama vadelerini ve 27/27 modül kapsamını denetle
.\linix.cmd upgrade             # GitHub evrimlerini çek, migrate + radar-audit koş ve yeni nesli derle
.\linix.cmd sync                # Doğrulama kapılarını geçirip GitHub sistem yedeğine senkronize et
```
