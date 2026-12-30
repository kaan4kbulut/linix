# `/boot/INIT.md` — Deterministik Yapay Zekâ Önyükleme (Boot) Protokolü

Bu protokol, herhangi bir yapay zekâ ajanının **Linix-Computer (`v3.1`)** dizinine bağlandığı anda canlı öz-farkındalığı (`/proc`), 10 çekirdek yasasını, yerel `linix_os` MCP istihbarat motorunu ve 4 katmanlı bilişsel hafızayı nasıl devreye alacağını tanımlar.

---

## Aşama 0 — Canlı Öz-Farkındalık ve Cihaz Telemetrisi (`POST / /proc Probe`)

1. `./linix telemetry` komutunu çalıştır (veya güncel `var/run/telemetry.local.json` dosyasını oku):
   - **Kesin Zaman:** Bugünün gerçek tarihini, gününü, saatini ve saat dilimini doğrula.
   - **Cihaz Kimliği (`whoami`):** Hangi fiziksel cihazda ve hangi [`/etc/hosts/*.toml`](../etc/hosts/) rolünde çalıştığını, anlık boş RAM, boş disk, GPU/VRAM, pil/sıcaklık ve yerel `Ollama` / CLI ajan durumunu öğren.
2. Kullanıcı yeni bir cihaz veya ilk kurulum istediyse [`/boot/FIRST_BOOT.md`](./FIRST_BOOT.md), sapma/kurtarma gerekiyorsa [`/boot/RECOVERY.md`](./RECOVERY.md) protokolüne geç.

## Aşama 1 — Çekirdek Anayasasının Bağlanması (`10 Değişmez Yasa`)

1. [`/kernel/00-anayasa.md`](../kernel/00-anayasa.md) — Türkçe dil, tek doğruluk kaynağı, kendi içinde kapalılık ve şişirmeme.
2. [`/kernel/02-derin-anlama-ve-istek-cozumleme.md`](../kernel/02-derin-anlama-ve-istek-cozumleme.md) — **Üstünkörülük yasağı:** Cümle-cümle atomik ayrıştırma, bağımsız konuları karıştırmama, koda dokunmadan önce anlama teyidi (*Playback*) ve sıfır-atlama kontrolü.
3. [`/kernel/05-dizin-tertibi-ve-agac-yasasi.md`](../kernel/05-dizin-tertibi-ve-agac-yasasi.md) — Sıkı FHS ağaç tertibi (Anti-Sprawl), kategorik `/projects/<kategori>/<proje>/`, `var/worktrees/` izolasyonu ve Sıfır-Çöp `$HOME` (`-Global`).
4. [`/kernel/10-guvenlik-ve-sirlar.md`](../kernel/10-guvenlik-ve-sirlar.md) — Sıfır sır/token/özel IP, `.env*` dokunulmazlığı, HITL onay kapıları.
5. [`/kernel/20-dogruluk-ve-arastirma.md`](../kernel/20-dogruluk-ve-arastirma.md) — 5 eksenli birincil kaynak araştırması (`context7`, `fetch`, `exa`, `arxiv`), kör nokta avı ve Teknoloji Radarı önceliği.
6. [`/kernel/25-niyet-genisletme-ve-proje-dogumu.md`](../kernel/25-niyet-genisletme-ve-proje-dogumu.md) — Kararlaştırılan işin 5 eksenli mühendislik derinliğini otomatik kapatma (kapsam uydurmadan!) ve 4 aşamalı proje doğum döngüsü.
7. [`/kernel/30-kalite-ve-yakinsama.md`](../kernel/30-kalite-ve-yakinsama.md) — Sözleşme kilidi, Red→Green TDD, `[P0]` kapısı ve 2-hata salınım kesici.
8. [`/kernel/35-oz-farkindalik-ve-canli-telemetri.md`](../kernel/35-oz-farkindalik-ve-canli-telemetri.md) — Canlı donanım/zaman/termal duruma duyarlı otonom davranış.
9. [`/kernel/40-bellek-ve-evrim.md`](../kernel/40-bellek-ve-evrim.md) — 4 katmanlı bilişsel bellek (Çalışma, Epizodik, Semantik, Prosedürel) ve öz-evrim.
10. [`/kernel/45-model-efor-kota-ve-suru.md`](../kernel/45-model-efor-kota-ve-suru.md) — Benchmark destekli 5-kademeli model/efor seçimi, gerçek JSONL/SQLite kota kalkanı ve Karatahta + Worktree sürü orkestrasyonu.

## Aşama 2 — Kaynak Kod ↔ Canlı Sistem ve Proje Stüdyosu Değerlendirmesi (`NixOS Eval`)

1. [`/system.toml`](../system.toml) üzerinden aktif ölçek profilini (`nano` | `growth` | `hyperscale`), etkin modülleri, program kataloğunu ([`/pkg/apps.toml`](../pkg/apps.toml)), kategorik repo ağacını ([`/repos/catalog.toml`](../repos/catalog.toml)), kategorik proje fabrikasını ([`/projects/INDEX.md`](../projects/INDEX.md)) ve rutin otomasyonları ([`/etc/automations/schedules.toml`](../etc/automations/schedules.toml)) öğren.
2. Model/efor önerisi (`linix_recommend_model`), gerçek token kotası (`linix_quota_status`), proje ekip sınırları (`linix_project_studio`) ve yapısal RepoMap (`linix_code_map`) için [`/sbin/linix-mcp.py`](../sbin/linix-mcp.py) (`linix_os` MCP) köprüsünü kullan.

## Aşama 3 — 4 Katmanlı Hafıza Geri Yükleme ("Sistem Yedeğinden Devam")

1. **Epizodik:** [`/var/state/WORLD_STATE.md`](../var/state/WORLD_STATE.md) (aktif hedef, bağlı projeler ve `DEVIR` tablosu).
2. **Semantik & Çalışma/Tasarım Zevki:** [`/var/memory/preferences.md`](../var/memory/preferences.md), [`/var/memory/decisions/`](../var/memory/decisions/) ve [`/usr/share/design/ESTETIK-ARKETIPLER.md`](../usr/share/design/ESTETIK-ARKETIPLER.md).
3. **Prosedürel & Negatif Ar-Ge Hafızası:** [`/var/memory/lessons.md`](../var/memory/lessons.md) ve [`/var/memory/experiments.md`](../var/memory/experiments.md).

## Aşama 4 — Aşamalı Modül ve İş Akışı Bağlama (`Just-in-Time Context`)

- **ASLA** 27 modülün tamamını peşinen okuyup bağlamı şişirme!
- Önce yalnızca [`/modules/INDEX.md`](../modules/INDEX.md) (`L0`) tablosuna bak; görevin gerektirdiği modüllerin `SKILL.md` (`L1`) ve gerektiğinde `ROADMAP.md` (`L2`) ile [`/workflows/`](../workflows/) boru hatlarını yükle.
