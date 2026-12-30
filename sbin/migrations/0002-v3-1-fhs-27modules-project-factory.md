# Migration 0002 — Linix-Computer v3.1 FHS Ağaç Yasası, 27 Modül ve Proje Fabrikası

- **Migration ID:** `0002-v3-1-fhs-27modules-project-factory`
- **Hedef Sürüm:** `3.1.0`
- **Tarih:** `2026-12-30`
- **İlişkili Karar:** `var/memory/decisions/0002-v3-1-agac-ve-proje-fabrikasi.md`

## Yapısal Dönüşümler
1. **Çekirdek Yasası 05 (`kernel/05-dizin-tertibi-ve-agac-yasasi.md`):** Kök dizin FHS Anti-Sprawl kapısı ve Sıfır-Çöp `$HOME` (`-Global`) kuralı devreye alındı.
2. **Yüzeysel TUI & Tema Emekliliği:** `etc/themes.toml` ve `./linix tui` (`cockpit`/`menu`/`theme`) komutları kaldırıldı; yerine Omarchy-tarzı `etc/dotfiles/manifest.toml` şablonları eklendi.
3. **27-Modüllü AI Mühendisliği Bölünmesi (`60..67`):** `60-ai-ml-harness` modülü 4 çekirdek AI mühendisliği (`60..63`) ve 4 çok-modlu AI (`64..67`) modülüne ayrıldı.
4. **Yapılandırılmış `/etc/` Alt Ağacı:** Düz `etc/{models,accounts,swarm}.toml` dosyaları `etc/models/{registry,domain-routing}.toml`, `etc/accounts/{providers,quota-policy}.toml` ve `etc/swarms/{topologies.toml,worktreeinclude.template}` ağacına taşındı.
5. **Yerel İstihbarat MCP Sunucusu (`sbin/linix-mcp.py`):** Sıfır bağımlılıklı Python 3.8+ stdio MCP + CLI motoru ile SWE-bench/Aider destekli model-efor yönlendirme ve gerçek JSONL/SQLite token kota muhasebesi kuruldu.
6. **Kategorik `/projects/` Ağacı ve `.ai/` Proje Stüdyosu Fabrikası:** `./linix project` ve `./linix automation` komutlarıyla proje-özel ekip, `owned_paths` çakışma denetimi, çalışma zamanı kancaları (`ext/hooks/`) ve hibrit denetimli otomasyon devreye alındı.
