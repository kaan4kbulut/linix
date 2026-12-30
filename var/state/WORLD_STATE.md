# `WORLD_STATE.md` — Canlı Sistem Durumu ve Devir (`DEVIR`) Kaydı

> **Amaç:** Bu dosya `Linix-Computer` işletim sisteminin yaşayan çalışma belleğidir. Yeni bir cihaza klonlandığında veya yeni bir yapay zekâ ajanına bağlandığında ajan önce bu dosyayı okur ve **sistem yedeğinden geri yüklenmiş gibi** kesintisiz devam eder.

---

## 1. Sistem Özeti
- **Sistem Adı:** `linix-computer` (`v3.1.0` — Fabrika Çıkışı Sıfır Başlangıç Dağıtımı)
- **Aktif Ölçek Profili:** `hyperscale` (Tüm 27 modül + 15 ajan sürücüsü + `linix_os` yerel MCP etkin)
- **Başlangıç Nesli:** `gen-0001` (`FIRST_BOOT` hazır)
- **Dağıtım Modu:** Kendi İçinde Kapalı (`self_contained`) veya Cihaz Geneli Küresel (`./linix switch -Global` / `--global`)

## 2. Aktif Hedef ve Mevcut Durum
- **Durum:** `FABRİKA ÇIKIŞI HAZIR (v3.1 — Sıkı FHS Anti-Sprawl Ağacı, 10 Çekirdek Yasası, 27 Modül, Canlı MCP Model/Benchmark/Kota Motoru ve Modüler Proje Stüdyosu Fabrikası Etkin)`
- **Hazır Gelen Çekirdek Altyapı:**
  - [x] Linux FHS + NixOS bildirimsel dizin hiyerarşisi ve **10 çekirdek anayasa yasası** (`00`, `02` Derin Anlama & Üstünkörülük Yasağı, `05`, `10`, `20`, `25`, `30`, `35`, `40`, `45`) yürürlükte.
  - [x] **27-Modüllü Mühendislik ve Çok-Modlu AI Ağacı:** Donanım/Silikon'dan Çekirdek, Dağıtık Sistemler, UI/UX, Oyun Motoru, 8-Modüllü Yapay Zekâ Mühendisliği (`60..67`), Güvenlik ve Bilimsel Hesaplamaya kadar 108 sözleşme dosyası ve `ext/skills-lock.json` bütünlük kilidi hazır.
  - [x] **Sıfır-Bağımlılıklı `sbin/linix-mcp.py`:** `models.dev` + **SWE-bench** + **Aider Polyglot** destekli model/efor yönlendirme, gerçek yerel JSONL/SQLite (`?mode=ro`) `5s/24s/7g` token kota muhasebesi, kişisel sınır model kalkanı ve yapısal RepoMap kod haritası 15 sürücüye hazır.
  - [x] **Modüler Proje Stüdyosu & Hibrit Otomasyon:** Kategorik `/projects/` ağacı (`_blueprint/` proje doğum DNA'sı), `owned_paths` çakışma yakalayıcılı `./linix project audit`, `<proje>/.ai/` Stüdyo derleyicisi (`./linix project build`) ve çalışma zamanı korkulukları (`pre-tool-guard.py`, `post-tool-sensor.py`) hazır.

## 3. Şu An Yarım Olan İş (Devir Tablosu)
- Yarım kalan görev yok. Sistem sıfırdan ilk kullanıcı kurulumu (`boot/FIRST_BOOT.md`) için temiz durumda bekliyor.

## 4. İlk Kurulum İçin Önerilen 3 Adım
1. Cihaz donanımını ve kurulu yapay zekâ araçlarını taramak için `./linix doctor` (Windows'ta `.\linix.cmd doctor`) çalıştır.
2. Kurulu yapay zekâ araçlarına tüm sistemi bağlamak için `./linix switch --global` (Windows'ta `.\linix.cmd switch -Global`) veya yalnızca bu klasörde çalıştırmak için `./linix switch` çalıştır.
3. İlk projeni başlatmak için `./linix project init <kategori> <proje-id>` ve `<proje>/.ai/` ajan ekibini derlemek için `./linix project build <proje-id>` kullan.
