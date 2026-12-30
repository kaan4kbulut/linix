# ADR-0001: Derlenmiş Yazılım Yerine FHS + NixOS Tabanlı Deklaratif Bilgi İşletim Sistemi

- **Tarih:** 2026-12-30
- **Durum:** Kabul Edildi
- **Etkilenen Yollar:** `system.toml`, `boot/*`, `kernel/*`, `etc/*`, `modules/*`, `ext/*`, `harnesses/*`, `usr/share/*`, `sbin/*`, `var/*`

## Bağlam ve Problem
Farklı cihazlarda (Windows iş istasyonu, Linux sunucu, Android/Termux saha düğümü) ve farklı yapay zekâ araçlarında (Antigravity, Claude, Codex, OpenCode, Cursor ve gelecekteki modeller) hem insanın okuyup geliştirebileceği hem de bağlandığı anda işletim sistemi gibi boot edilip tüm mühendislik birikimini koruyacak uzun ömürlü bir ana sisteme ihtiyaç vardır.

## Karar
Sistemi kapalı kutu bir Python/Rust orkestrasyon programı olarak değil; **Linux FHS dizin hiyerarşisi** ve **NixOS bildirimsel yapılandırma + atomik nesil (`generations`)** felsefesiyle tamamen düz metin (`Markdown` + `TOML`) ve sıfır bağımlılıklı ince kabuk betikleri (`linixctl.ps1` / `linixctl.sh`) olarak inşa ettik. GitHub gizli deposu, sistemin evrensel durum ve hafıza yedeği (*continuity store*) olarak doğrudan mimariye dahil edildi.

## Elenen Seçenekler ve Nedenleri (Durumsuz Ajanlar Tekrar Önermesin)
1. **Tek Parça Python/Rust Ajan Orkestratörü (`engine.py` / ağır daemon):**
   - *Neden Elendi:* Masaüstü ve IDE ajanlarına doğrudan klasör olarak bağlanamaz, derleyici/çalışma zamanı bağımlılığı yaratır, bilgiyi kodun içine gömerek insan tarafından doğrudan okunup düzenlenmesini zorlaştırır.
2. **Düz Dotfiles Klasörü (Tek klasörde dağınık `.md` dosyaları ve kopyalayıcı betik):**
   - *Neden Elendi:* Ölçek profilleri (`nano`/`growth`/`hyperscale`), modül bağımlılıkları, SHA-256 sapma kontrolü (`system.lock.json`) ve hatalı güncellemede `< 1 sn` atomik `rollback` yeteneği yoktur; dış klasörlere kopya saçtığı için zamanla kaynak ile hedef birbirinden kopar.
3. **25+ GB Tekil "Mega-Konteyner" Araç İmajı:**
   - *Neden Elendi:* Windows, macOS ve mobil saha cihazlarında taşınabilir değildir; bunun yerine her modül kendi araç zincirini `ext/toolchains/registry.toml` içinde isteğe bağlı bildirir.

## Sonuçlar
- Herhangi bir yapay zekâ aracı klasöre bağlandığında `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` üzerinden `/boot/INIT.md` ile otomatik boot eder.
- Sistem içinde üretilen her bilgi ve durum `var/` ile `usr/share/` altında kalarak GitHub üzerinden yeni cihazlara kayıpsız taşınır.
