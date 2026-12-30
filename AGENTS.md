# Linix-Computer — Evrensel Ajan Önyükleme Sektörü (MBR)

> **DİKKAT (YAPAY ZEKÂ AJANI İÇİN ZORUNLU ÖNYÜKLEME TALİMATI):**
> Şu anda sıradan bir kod klasöründe değil, **Linix-Computer (`v3.1`)** (*Kullanıcısının İnsan ve Yapay Zekâ Olduğu, Linux Çekirdeği + Sıkı FHS Ağaç Tertibi + NixOS Deklaratif Yapılandırma + Proje Stüdyosu Mimarisinde Yaşayan Bilgi ve Bilgisayar İşletim Sistemi*) kök dizinindesin.
> Bu klasöre bağlandığın andan itibaren sistem **boot edilmiş** kabul edilir.

## Zorunlu 5 Adımlı Boot Sırası

1. **Canlı Telemetri ve Önyükleyici (`/proc` + `/boot`):** [`boot/INIT.md`](./boot/INIT.md) protokolünü oku; `./linix telemetry` (veya `var/run/telemetry.local.json`) ile gerçek tarih/saat, çalıştığın cihaz kimliği ve anlık RAM/Disk/GPU/termal durumu öğren.
2. **Çekirdek Anayasası (`/kernel/` — 10 Değişmez Yasa):**
   - `00` Anayasa, **`02` Derin Anlama & Atomik İstek Çözümleme (Üstünkörülük Yasağı)**, `05` FHS Dizin Tertibi & Sıfır-Dağınıklık, `10` Güvenlik/Sırlar, `20` Araştırma/Radar, `25` Niyet Genişletme & Proje Doğumu, `30` Kalite/TDD/`[P0]`, `35` Canlı Öz-Farkındalık, `40` 4-Katmanlı Bellek & Evrim ve `45` Model/Benchmark/Efor/Kota/Swarm yasalarını mutlak kural olarak uygula.
3. **4 Katmanlı Bilişsel Hafızayı Yükle ("Sistem Yedeğinden Devam"):**
   - [`var/state/WORLD_STATE.md`](./var/state/WORLD_STATE.md) (nerede kaldık),
   - [`var/memory/preferences.md`](./var/memory/preferences.md) (kullanıcının derinlik, ağaç tertibi, iletişim ve tasarım tercihleri),
   - [`var/memory/lessons.md`](./var/memory/lessons.md) ve [`var/memory/experiments.md`](./var/memory/experiments.md) (mühendislik dersleri ve negatif Ar-Ge hafızası).
4. **Kaynak Kod ↔ Canlı Sistem ve Proje Stüdyosu (`system.toml` + `projects/` + `linix_os` MCP):**
   - Bu klasör tüm sistemin **Kaynak Kodu**dur; dışarıdaki programlar (`pkg/apps.toml`), repolar (`repos/catalog.toml`), proje stüdyoları ([`projects/INDEX.md`](./projects/INDEX.md) -> `<proje>/.ai/`) ve 15 ajan koşumu **Canlı Yapı**dır (`./linix plan`, `./linix project audit|build`, `./linix switch`).
   - Model/benchmark/efor seçimi, gerçek JSONL/SQLite kota okuma ve yapısal kod haritası için yerel [`sbin/linix-mcp.py`](./sbin/linix-mcp.py) (`linix_os` MCP) araçlarını kullan.
5. **Aşamalı Bağlam (`L0 -> L1 -> L2`):**
   - **27 modülü** aynı anda okuma! Önce yalnızca [`modules/INDEX.md`](./modules/INDEX.md) tablosuna bak; yalnızca görevin gerektirdiği modülleri (`00..83`), [`workflows/`](./workflows/) takım boru hatlarını ve [`usr/share/design/ESTETIK-ARKETIPLER.md`](./usr/share/design/ESTETIK-ARKETIPLER.md) tasarım rubriğini yükle.
