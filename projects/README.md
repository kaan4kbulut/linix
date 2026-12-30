# `/projects/` — Kategorik Proje Ağacı, Modüler Ekip Sözleşmeleri ve Proje Doğum DNA'sı

> **İlke ([`/kernel/05`](../kernel/05-dizin-tertibi-ve-agac-yasasi.md)):** Projeler düz bir yığın halinde tutulmaz; Linux çekirdeği alt sistemleri gibi alanlarına göre (`games-and-netcode/`, `systems/`, `apps-and-media/`, `hardware-and-iot/`, `research-labs/`) kategorik ağaçta `projects/<kategori>/<proje-id>/` altında yaşar (tam liste: [`INDEX.md`](./INDEX.md)).

## Standart Proje Dosya Seti ([`_blueprint/`](./_blueprint/))
1. [`project.toml`](./_blueprint/project.toml) — Projenin ölçek profili, aktif uzman modülleri, gerekli MCP/ikili araçları, doğrulama kapıları ve hibrit otomasyon ayarları.
2. [`team.toml`](./_blueprint/team.toml) — Proje-özel uzman ekip rolleri, yetki zarfları (`read_only` / `workspace_only`), ayrık `owned_paths` dosya sahipliği sınırları ve model/efor tercihleri (`./linix project audit` ile çakışmasızlığı doğrulanır).
3. [`01-VIZYON-VE-KAPSAM.md`](./_blueprint/01-VIZYON-VE-KAPSAM.md) — Ürün vizyonu, hedef kullanıcı, MVP sınırı ve açık `Kapsam Dışı` listesi.
4. [`02-MIMARI-VE-SOZLESME.md`](./_blueprint/02-MIMARI-VE-SOZLESME.md) — Kapasite/gecikme bütçesi, veri/API/ABI sözleşmeleri ve Ajan-Optimize ADR kararları.
5. [`03-TASARIM-SISTEMI.md`](./_blueprint/03-TASARIM-SISTEMI.md) — Seçilen estetik arketip, OKLCH renk/tipografi jetonları ve 5 zorunlu ekran durumu.
6. [`04-DAG-GOREV-PLANI.toml`](./_blueprint/04-DAG-GOREV-PLANI.toml) — Atomik (`<= 5 dosya`), bağımlılık sıralı ve otomatik doğrulama komutlu yürütme kuyruğu.

> **Derleme:** `./linix project build <proje-id>` komutu bu bildirimi dışarıdaki hedef projenin tek bir temiz `<proje>/.ai/` Stüdyo Çekirdeğine (`agents/`, `skills/`, `mcp.json`, `quota-policy.json`, `hooks.json`, `automations.toml`, `skills-lock.json`, `project.lock.json`) derler.
