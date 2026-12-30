# PUB-82 Mühendislik Yol Haritası: İkinci Beyin, Profesyonel Dizgi, Yayıncılık ve Eğitim

Bu doküman; yerel-öncelikli kişisel ve kurumsal bilgi çizgeleri, kayıpsız belge dönüşüm boru hatları,
modern programlanabilir dizgi, canlı teknik dokümantasyon siteleri, kod tabanlı sunumlar ve
etkileşimli eğitim müfredatları inşa etmek için hazırlanan L2 mühendislik başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Çok Modlu Alım ve Kayıpsız AST Dönüşümü (`MarkItDown` & `Pandoc`)
Kurumsal hafıza çoğunlukla kapalı ofis dosyalarında (`DOCX`, `PPTX`, `XLSX`), `PDF` raporlarında,
toplantı ses kayıtlarında ve beyaz tahta çizimlerinde sıkışıp kalır. `PUB-82` alım katmanı:
- `MarkItDown` ve `Pandoc` AST motorlarıyla belgeleri biçimsel yapısını (başlık derinliği, birleşik
  tablolar, matematiksel ifadeler, dipnotlar, görseller) koruyarak temiz Markdown'a dönüştürür.
- Ses ve görsel girdileri zaman damgalı ve kaynak işaretli (*provenance-linked*) ham alım notlarına
  çevirerek halüsinasyonsuz bilgi çıkarımının temelini atar.

### Aşama 2: Yerel-Öncelikli İkinci Beyin ve Atomik Zettelkasten Çizgesi (`Obsidian`)
Bilgi, klasör hiyerarşilerinde çürüyen monolitik dosyalar yerine yaşayan bir kavram çizgesi olarak tutulur:
- **Düz-Metin Egemenliği**: Tüm kasa standart Markdown + YAML üstverisinden oluşur; `Obsidian` ile
  tam uyumludur ancak hiçbir kapalı veritabanına bağımlı değildir (`10+` yıl okunabilirlik garantisi).
- **Atomiklik ve Çift Yönlü Bağlama**: Her kalıcı not tek bir önermeyi kendi sözcükleriyle açıklar;
  `[[wikilink]]` bağlantıları ve Konu Haritaları (*Maps of Content / MOC*) üzerinden fikirler arası
  çapraz sentez ve geri-bağlantı (*backlink*) keşfi sağlanır.

### Aşama 3: Programlanabilir Dizgi ve Çok Kanallı Yayıncılık (`Typst` & `LaTeX`)
Tek doğruluk kaynağından sıfır elle kopyalama ile çoklu profesyonel çıktı üretilir:
- **`Typst` Birincil Motoru**: Modern fonksiyonel betik dili, milisaniyelik artımlı derleme hızı ve
  doğrudan `JSON`/`TOML`/`CSV` okuma yeteneğiyle teknik kitaplar, mühendislik şartnameleri, otomatik
  müşteri raporları ve akademik ön-baskılar `Typst` ile dizilir.
- **Akademik `LaTeX` Köprüsü**: Yalnızca yayınevinin resmi `.cls`/`.bst` paketi zorunlu kıldığında
  `latexmk` + `BibLaTeX`/`Biber` iş akışı devreye alınır; her iki kanal aynı `.bib` kaynakçasını paylaşır.

### Aşama 4: Teknik Dokümantasyon Siteleri ve Kod Tabanlı Sunumlar
- **Yaşayan Dokümantasyon (`Astro Starlight` / `MdBook`)**: Arama motoru, erişilebilirlik (`WCAG AA`),
  sürüm seçici ve otomatik çalıştırılan kod örnekleriyle (*doctest*) doküman-kod sapması sıfırlanır.
- **Kod Olarak Sunum (`Slidev` / `Reveal.js`)**: Slaytlar Markdown olarak yazılır, Git PR sürecinde
  satır satır incelenir, canlı kod/diyagram içerir ve tek komutla SPA veya PDF olarak dışa aktarılır.

### Aşama 5: Pedagojik Mühendislik ve Etkileşimli Görsel Yürüyüşler
Eğitim tasarımı rastgele konu listesi değil; ön-koşul kavram DAG'ı, Bilişsel Yük Kuramı, etkileşimli
adım adım görsel yürüyüşler (*walkthroughs*), uygulamalı laboratuvarlar ve aralıklı tekrar (*spaced
repetition*) kartlarıyla yapılandırılmış deterministik bir öğrenme boru hattıdır.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart LR
    A["Ham Girdiler (PDF, DOCX, PPTX, Ses, Beyaz Tahta)"] --> B["Kayıpsız Alım Katmanı (MarkItDown + Pandoc AST)"]
    B --> C["Obsidian Bilgi Kasası (YAML Üstveri + Atomik Zettelkasten + MOC)"]
    C --> D["Tek Doğruluk Kaynağı (Markdown + BibTeX / Veri Dosyaları)"]
    D --> E["Typst Birincil Dizgi / Akademik LaTeX (Kitap ve Makale PDF)"]
    D --> F["Astro Starlight ve MdBook (Doctest Doğrulamalı Doküman Portalı)"]
    D --> G["Slidev ve Reveal.js (Kod Tabanlı Etkileşimli Sunum Destesi)"]
    D --> H["Kavram Ön-Koşul DAG Müfredatı ve Görsel Yürüyüş Laboratuvarı"]
    E --> I["Yayın Kalite Kapısı (Sıfır Kırık Bağlantı, Sıfır Tanımsız Atıf)"]
    F --> I
    G --> I
    H --> I
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Bilgi ve Yayın Katmanı | Açık Kaynak / Yerel Şampiyon | Ticari / Bulut Endüstri Standardı | Mühendislik Tercih Gerekçesi |
| :--- | :--- | :--- | :--- |
| İkinci Beyin ve Bilgi Çizgesi | Düz-Metin Markdown + `Obsidian` / `Foam` / `Logseq` | Notion, Confluence, Roam Research | Çevrimdışı hız, tam Git sürümlemesi, sıfır satıcı kilidi ve ajanlar için doğrudan dosya erişimi. |
| Belge Okuma ve Dönüşüm | `MarkItDown`, `Pandoc` (+ Lua AST Filtreleri) | Adobe Acrobat Pro Export, Ticari OCR/Belge SaaS | Yerel, betiklenebilir, gizliliği koruyan ve AST düzeyinde kayıpsız toplu belge dönüşümü. |
| Profesyonel Dizgi ve PDF | `Typst` (Birincil), `TeX Live` / `latexmk` | Adobe InDesign, Overleaf Enterprise, MS Word | Milisaniye derleme, veri güdümlü programlanabilir şablonlar ve deterministik CI PDF üretimi. |
| Dokümantasyon ve Sunum | `Astro Starlight`, `MdBook`, `Slidev`, `Reveal.js` | GitBook SaaS, ReadMe, PowerPoint, Keynote | Kodla aynı depoda PR incelemesi, `doctest` garantisi ve canlı `Shiki`/`Mermaid` entegrasyonu. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Bilgi Çizgesi Sağlığı Bütçesi**:
  - Kasadaki kırık `[[wikilink]]` veya kırık yerel medya bağlantısı sayısı `0`.
  - Zorunlu YAML frontmatter alanları eksik olan kalıcı not sayısı `0`.
  - Hiçbir MOC veya kavram düğümüne bağlı olmayan yetim (*orphan*) kalıcı not oranı `%0`.
- **Dizgi ve Yayın Kalite Bütçesi**:
  - `Typst` artımlı sayfa yeniden derleme hedef süresi `< 200 ms`.
  - PDF çıktısında tanımsız atıf/referans (`[?]`, `??`) sayısı `0` ve taşan metin/tablo kutusu `0`.
- **Dokümantasyon ve Eğitim Bütçesi**:
  - Dokümantasyon içerisindeki çalıştırılabilir kod örneklerinin (`doctest`) başarı oranı `%100`.
  - Müfredat ön-koşul grafiğinde döngüsel bağımlılık (*prerequisite cycle*) sayısı `0`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-PUB82-01` | Bilgi Çizgesi ve Üstveri Kapısı | YAML şema doğrulayıcısı, kırık bağlantı ve yetim not taramasının `0` hata ile geçmesi. |
| `G-PUB82-02` | Kayıpsız Dönüşüm ve Atıf Kapısı | `MarkItDown`/`Pandoc` çıktısında tablo-formül korunumu ve `.bib` anahtarlarının `%100` çözümlenmesi. |
| `G-PUB82-03` | Dizgi ve Görsel Yerleşim Kapısı | `typst compile` (veya `latexmk`) sıfır hata/taşma ve üretilen PDF sayfalarının görsel kontrolü. |
| `G-PUB82-04` | Canlı Doküman ve Müfredat Kapısı | `mdbook test` / `Astro` / `Slidev` derlemesinin ve kavram DAG çevrimsizlik testinin geçmesi. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Bilgiyi Yalnızca `.docx` veya `.pdf` Olarak Saklayıp Kaynak Metni Silmek**:
   Git fark takibini ve çok kanallı otomasyonu imkânsız kılar; ikili formatları yalnızca son çıktı tutun.
2. **Binlerce Satırlık Her Şeyi İçeren Monolitik Not Dosyaları Tutmak**:
   Kavramlar arası yeniden birleştirmeyi ve ajan bağlam verimliliğini öldürür; atomik Zettelkasten
   notları ve üst MOC indeksleri kullanın.
3. **Standart Raporlar İçin Sıfırdan Karmaşık `LaTeX` Makro Yığını Kurmak**:
   Dakikalar süren derleme ve şifreli paket çakışmaları üretir; yayınevi zorunluluğu yoksa `Typst` seçin.
4. **Rapor Tablolarındaki Sayıları Hesaplama Betiğinden Elle Kopyalayıp Yapıştırmak**:
   Veri güncellendiğinde metin ile tablolar arasında sessiz tutarsızlık yaratır; `Typst` içinde
   doğrudan üretilmiş `JSON`/`CSV` veri artefaktlarını okuyun.
5. **Ön-Koşul Sırası Olmayan Düz Konu Listesini Müfredat Diye Sunmak**:
   Öğrencide bilişsel aşırı yük yaratır; önce kavram DAG'ını kurup etkileşimli yürüyüşlerle ilerleyin.

## 6. Modüller Arası Sözleşme ve Entegrasyon Matrisi

1. **`00-core-orchestrator` Entegrasyonu**: Mimari kararlar (ADR), proje el kitapları ve sistem
   dokümantasyonu `PUB-82` şablonlarıyla tek doğruluk kaynağından derlenir.
2. **`01-research-radar` Entegrasyonu**: Teknoloji radarı keşifleri ve doğrulanmış birincil kaynaklar
   standart `.bib` künyesi ve atomik Zettelkasten bağlantılarıyla bilgi kasasına işlenir.
