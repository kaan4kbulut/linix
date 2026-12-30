# Çok-Ajanlı İş Akışı 1 — Uçtan Uca Fullstack Ürün Boru Hattı

Bu boru hattı; kullanıcının tek cümlelik bir ürün fikrinden başlayarak veritabanı, backend, görsel/ses varlıkları, yüksek zanaatlı arayüz ve güvenli dağıtıma kadar tüm modüllerin **hangi sırayla ve hangi kalite kapılarıyla** paslaşacağını tanımlar.

```mermaid
flowchart LR
    P0["Dalga 0: Niyet Genişletme & Sözleşme\n(CORE-00 + CORE-01 + GOV-80)"]
    P1A["Dalga 1A: Görsel, İkon & Ses Varlıkları\n(CR-64 + CR-65 + DESIGN.md)"]
    P1B["Dalga 1B: Veri Katmanı & Backend API\n(SW-30 / SYS-21)"]
    P2["Dalga 2: İstemci UI/UX & Mobil/Masaüstü\n(SW-31 + SW-32)"]
    P3["Dalga 3: Bağımsız Denetim, Evals & Görsel Eleştiri\n(SEC-70 + AI-63 + CDP/Playwright 10/10 Rubrik)"]
    P4["Dalga 4: Paketleme, Gözlemlenebilirlik & Yayın\n(INF-50 + 3-2-1 Yedek)"]

    P0 --> P1A & P1B
    P1A & P1B --> P2
    P2 --> P3
    P3 -->|"P0 Yoksa Onay"| P4
```

## Adım Adım Takım Orkestrasyonu

1. **Dalga 0 — Derin Anlama, Niyet Genişletme ve Sözleşme Kilidi (`CORE-00`, `CORE-01`):**
   - [`kernel/02-derin-anlama-ve-istek-cozumleme.md`](../kernel/02-derin-anlama-ve-istek-cozumleme.md) ile kullanıcının isteğindeki bağımsız maddeler ayrıştırılır ve [`kernel/25-niyet-genisletme-ve-proje-dogumu.md`](../kernel/25-niyet-genisletme-ve-proje-dogumu.md) ile teknik kenar durumları tamamlanır.
   - `projects/<kategori>/<proje-id>/` altında `project.toml`, `team.toml` ve 4-dosyalı DNA oluşturulur; `./linix project audit` ile `owned_paths` ayrıklığı doğrulanır.
2. **Dalga 1 — Paralel Arka Uç ve Yaratıcı Varlık Üretimi (`var/worktrees/` İzolasyonlu):**
   - **`SW-30` / `SYS-21`:** Veritabanı (`SQLite WAL` veya `PostgreSQL`), geri alınabilir migrasyon, idempotent uç noktalar ve özellik-tabanlı testleri (*Property-Based Tests*) yazar.
   - **`CR-64` / `CR-65`:** Özel SVG ikonları, boş/kapak görsellerini ve gerekiyorsa ince arayüz mikro-seslerini / sesli ajan bağlantısını üretip optimize eder.
3. **Dalga 2 — Yüksek Zanaatlı İstemci İnşası (`SW-31` / `SW-32`):**
   - Paylaşılan şemadan otomatik tip üretir; 5 zorunlu ekran durumunu (`yükleniyor`, `boş`, `normal`, `çevrimdışı`, `hata`) ve klavye-öncelikli navigasyonu kodlar.
4. **Dalga 3 — Üretici / Denetçi Ayrımı (*Generator vs. Evaluator Gate*):**
   - Arayüz canlı çalıştırılır; ekran görüntüsü ve erişilebilirlik ağacı [`ESTETIK-ARKETIPLER.md`](../usr/share/design/ESTETIK-ARKETIPLER.md) içindeki 10 maddeli Anti-AI-Slop rubriğinden geçirilir.
   - `SEC-70` bağımsız olarak yetki, enjeksiyon, yarış durumu ve `gitleaks` taraması yapar; yalnızca `[P0] = 0` olduğunda birleştirilir.
5. **Dalga 4 — Gözlemlenebilirlik ve Canlı Dağıtım (`INF-50`):**
   - `OpenTelemetry` sağlık uçları, konteyner/paket derlemesi ve `restic` yedek kancası doğrulanır; öğrenilen dersler `var/memory/lessons.md` içine kaydedilir.
