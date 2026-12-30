# AI-61 Mühendislik Yol Haritası: Bağlam Mühendisliği, Hibrit RAG, AST CodeGraph ve Bilişsel Bellek

Bu belge, ajanların ve yapay zekâ uygulamalarının bilgi getirme, kod tabanı anlama ve uzun vadeli bilişsel bellek mimarisini düzenleyen `L2` referans yol haritasıdır.

---

## 1. Mimari Bilgi Akışı ve Bellek Katmanları

```mermaid
flowchart LR
    REPO["Kaynak Kod & Belgeler"] --> AST["AST / Başlık Parçalayıcı (ast-grep / tree-sitter)"]
    AST --> FTS["SQLite FTS5 (BM25 Sembol & Kelime)"]
    AST --> VEC["sqlite-vec / LanceDB (Yoğun Vektör)"]
    FTS & VEC --> RRF["Reciprocal Rank Fusion (k=60)"]
    RRF --> RERANK["Cross-Encoder Reranker (İlk 5 Parça)"]
    RERANK --> CTX["Önek-Önbellekli Çalışma Belleği (L0 -> L1 -> L2)"]
    CTX -->|"Doluluk >= %75"| COMP["Otomatik Bağlam Sıkıştırma (Compaction)"]
    COMP --> MEM["4 Katmanlı Kalıcı Bellek (Epizodik + Zamansal Semantik + Prosedürel/Negatif)"]
```

---

## 2. Açık Kaynak Şampiyonları ve Sayısal Kalite Kapıları

| Alt Sistem | Açık Kaynak Şampiyonu | Sayısal Bütçe / Hedef | Kırmızı Çizgi |
| :--- | :--- | :--- | :--- |
| **Kod Bilgi Çizgesi** | `ast-grep`, `tree-sitter`, `CodeGraph` | Dosya keşif token tasarrufu `>= %60` | Büyük depoda tüm dosyaları baştan sona okumak |
| **Gömülü Hibrit RAG** | `SQLite (WAL + FTS5)` + `sqlite-vec` | `NDCG@10 >= 0.82`, sorgu gecikmesi `<= 45 ms` | BM25 katmanı olmayan saf vektör araması |
| **Ölçekli Vektör Motoru** | `LanceDB`, `Qdrant` | Enjekte edilen parça sayısı `<= 6` | Sıralanmamış `20+` parçayı bağlama yığmak |
| **Önek Önbelleği & Sıkıştırma** | Statik Önek + Kayıpsız Durum Özeti | `L0 <= 4.000 token`, sıkıştırma eşiği `%75` | Statik sistem istemine her tur değişen saat yazmak |
| **Bilişsel Bellek** | MemFS Düz-Metin + Zamansal ADR/Deney | Sıfır sır/PII sızıntısı, tam Git izlenebilirliği | Çürütülmüş kararları geçmişten iz bırakmadan silmek |

---

## 3. Kaçınılması Gereken Anti-Desenler

1. **Sabit Karakter Sayılı Kod Bölme:** Fonksiyon gövdesini ortadan ikiye bölen `500` karakterlik kör dilimleme; her zaman AST veya başlık sınırını kullan.
2. **Önbellek Kırıcı Dinamik Önek:** Değişken tarih/oturum kimliğini sistem isteminin en üstüne koyup her turda `100K` tokenlık önek önbelleğini sıfırlamak.
3. **Süresiz Büyüyen Ham Sohbet Geçmişi:** Eski hata çıktılarını ve bin satırlık komut günlüklerini sıkıştırmadan taşıyıp dikkat dağılmasına (*lost-in-the-middle*) yol açmak.
