---
name: linix-61-ai-context-rag-memory
description: "Önek önbelleği, otomatik bağlam sıkıştırma, sqlite-vec+FTS5 hibrit RAG, AST CodeGraph/RepoMap ve 4 katmanlı bilişsel bellek uygulama kılavuzu."
---

# Operasyonel Beceri: Bağlam Mühendisliği, Hibrit RAG, CodeGraph ve Bellek (AI-61)

## Adım 1: Önek Önbelleği ve Bağlam Sıkıştırma (Compaction) Tasarımı

1. İstem yapısını **Statik Önek** (anayasa + sabit araç şemaları) ve **Dinamik Kuyruk** (canlı telemetri + görev geçmişi) olarak ikiye ayır; statik önek içine zaman damgası sokarak önbelleği bozma.
2. Etkin bağlam kullanımını izle; pencerenin `%75` eşiğinde tamamlanmış alt adımların ham araç çıktılarını (`stdout`, uzun dosya okumaları) yapılandırılmış durum özetine sıkıştır.
3. İstem iyileştirmelerini el yordamıyla değil, etiketli örnekler üzerinden `DSPy` veya altın değerlendirme setiyle optimize et.

## Adım 2: AST Kod Bilgi Çizgesi (RepoMap / CodeGraph)

1. Yeni bir kod tabanını incelerken önce `linix_code_map` MCP aracını veya `ast-grep` sembol taramasını çalıştırarak modül, `struct`/`class`, `trait`/`interface` ve dışa açık fonksiyon imzalarını çıkar.
2. Çağrı çizgesinde merkeziyeti yüksek (çok tüketilen sözleşme tipleri) tanımları önce oku; yalnızca düzenlenecek hedef fonksiyon aralığını tam metin olarak yükle.

## Adım 3: Yerel-Öncelikli Hibrit RAG Boru Hattı

1. **Yapısal Parçalama:** Kaynak kodu AST düğümlerinden, teknik belgeleri Markdown başlık hiyerarşisinden üst-başlık yolu (`breadcrumb`) korunarak böl.
2. **Çift Kanallı İndeks:**
   - Gömülü tek dosyada SQLite `WAL` modunda `FTS5` (BM25 kelime/sembol eşleşmesi) + `sqlite-vec` (yoğun vektör gömmesi) kur.
   - Yüksek hacimli çok düğümlü sistemde `LanceDB` veya `Qdrant` kullan.
3. **Birleştirme ve Yeniden Sıralama:** İki kanaldan gelen ilk 30 adayı `RRF_score = sum(1 / (60 + rank_i))` ile kaynaştır ve Cross-Encoder Reranker ile en alakalı `5` parçaya indir.

## Adım 4: 4 Katmanlı ve Zamansal Bellek Yönetimi

1. **Epizodik (`WORLD_STATE.md`):** Görev durumunu ve yarım kalan devir adımlarını güncelle.
2. **Semantik (`decisions/` & `radar/`):** Eskiyen mimari kararları silme; `Durum: Yürürlükten Kalktı` ve `Yerine Geçen: ADR-XXXX` zamansal bağlantısıyla işaretle.
3. **Prosedürel & Negatif (`lessons.md` & `experiments.md`):** Çözülen kök nedenleri kurala, başarısız Ar-Ge denemelerini negatif hafızaya kaydet.

## Doğrulama Komutları

```bash
pytest -q
ruff check .
```
