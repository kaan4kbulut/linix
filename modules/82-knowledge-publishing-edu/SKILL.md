---
name: linix-82-knowledge-publishing-edu
description: "Obsidian Zettelkasten bilgi çizgesi, MarkItDown/Pandoc kayıpsız dönüşüm, Typst/LaTeX dizgi, Astro Starlight/MdBook, Slidev ve müfredat tasarımı uygulama kılavuzu."
---

# Operasyonel Beceri: İkinci Beyin, Profesyonel Dizgi, Yayıncılık ve Eğitim (PUB-82)

## Deterministik Uygulama Adımları

### Adım 1: Çok Modlu Alım ve Kayıpsız Belge Dönüşümü (`MarkItDown` & `Pandoc`)
1. `DOCX`, `XLSX`, `PPTX` ve metin katmanlı `PDF` dosyalarını `markitdown` ile yapılandırılmış
   Markdown'a çevir; gömülü görselleri `assets/` dizinine deterministik adlarla çıkar (`pandoc --extract-media=assets`).
2. Çapraz format dönüşümlerinde (`Markdown <-> LaTeX / EPUB / DOCX`) düzenli ifade (*regex*) ile
   metin yamamak yerine `Pandoc` Lua filtrelerini (`--lua-filter`) kullanarak AST düğümlerini dönüştür.
3. Ses transkriptleri ve beyaz tahta görsellerinden çıkarılan her notun YAML başlığına birincil
   kaynak yolunu ve zaman damgasını (`sources:`) kaydet.

### Adım 2: Obsidian Kişisel Bilgi Çizgesi ve Atomik Zettelkasten Mimarisi
1. Her kalıcı notun başına zorunlu YAML şemasını uygula: `id`, `title`, `tags`, `aliases`,
   `status` (`seed` | `evergreen`), `created`, `updated` ve `sources`.
2. Her notta yalnızca **tek bir atomik kavram veya karar** işle; notu en az bir üst Konu Haritasına
   (*MOC*) ve ilişkili komşu kavramlara bağlamlı `[[not-kimligi|Açıklayıcı Metin]]` ile bağla.
3. Kasa bütünlük betiğiyle kırık bağlantıları, yinelenen `id` değerlerini ve yetim notları tara.

### Adım 3: Programlanabilir Dizgi (`Typst` Birincil, Akademik `LaTeX` Uyumluluk)
1. Kurumsal rapor, kitap ve teknik şartnamelerde stil ile içeriği ayır: sayfa geometrisi, tipografi,
   üst/alt bilgi ve numaralandırmayı `template.typ` içinde tanımla; tablo verilerini `json()` / `csv()`
   ile doğrudan kaynaktan oku, elle tablo hücresi kopyalama.
2. Kaynakçayı tek bir `references.bib` veya Hayagriva `references.yml` dosyasında tut; `typst compile`
   sırasında tanımsız etiket ve taşma uyarılarını sıfırla.
3. Akademik yayınevi `.cls` zorunluluğu varsa `latexmk -pdf -interaction=nonstopmode -halt-on-error`
   ve `biber` zincirini koştur; günlükte `Undefined references` ve `Overfull \hbox` kontrolü yap.

### Adım 4: Teknik Dokümantasyon (`Astro Starlight` / `MdBook`) ve Kod Tabanlı Sunum (`Slidev`)
1. Mühendislik kılavuzlarını ve API referanslarını `Astro Starlight` veya `MdBook` yapısında kur;
   doküman içindeki kod bloklarını `mdbook test` veya CI derleme testiyle çalıştırarak çürümeyi önle.
2. Sunumları PowerPoint ikili dosyası yerine `Slidev` (`slides.md`) veya `Reveal.js` ile üret;
   `Shiki` satır vurgulaması, `Mermaid` mimari diyagramları ve KaTeX formüllerini sürümlü tut,
   dağıtım için statik SPA ve `slidev export` PDF çıktısı al.

### Adım 5: Etkileşimli Görsel Yürüyüşler ve Kişiselleştirilmiş Müfredat Tasarımı
1. Konunun kavramlarını yönlü çevrimsiz ön-koşul çizgesi (*Prerequisite DAG*) olarak modelle;
   öğrencinin mevcut seviyesine göre atlanabilir ve zorunlu düğümleri belirle.
2. Her öğrenme birimini `(Sezgisel Görsel Yürüyüş -> Biçimsel Tanım -> Çalışan Laboratuvar ->
   Tanılayıcı Öz-Değerlendirme Rubriği)` dörtlüsüyle yapılandır.

## Yayıncılık ve Bilgi Çizgesi Hata Triyajı Tablosu

| Arıza Belirtisi | Tipik Kök Neden | Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| PDF çıktısında `[?]` veya boş kaynakça | Eksik `.bib` anahtarı veya tek geçişli derleme | `Typst` / `biber` anahtar eşleşmesini doğrula; çift geçişli `latexmk` çalıştır. |
| Dönüşüm sonrası bozuk tablo / formül | Ham metin kazıma veya eksik `Pandoc` uzantısı | `pandoc --from=docx+tex_math_dollars` ve AST Lua filtresiyle yeniden işle. |
| Bilgi kasasında büyüyen bilgi çöplüğü | Çok konulu uzun notlar ve MOC bağlantısızlığı | Uzun notu atomik Zettelkasten birimlerine böl ve ilgili MOC indeksine bağla. |
| Dokümantasyondaki kod örneği çalışmıyor | Kod tabanı evrilirken dokümanın sabit kalması | Kod bloklarını `mdbook test` veya gerçek test dosyasından satır dahil etme ile bağla. |

## Uygulama Kontrol Listesi

- [ ] Tüm birincil içerikler düz-metin (`.md`, `.typ`, `.tex`, `.bib`) olarak Git altında sürümleniyor.
- [ ] Obsidian Zettelkasten kasasında kırık `[[wikilink]]` `0`, şemasız YAML `0` ve yetim not `0`.
- [ ] `MarkItDown` / `Pandoc` dönüşümünde tablo, formül ve medya varlıkları kayıpsız doğrulandı.
- [ ] `Typst` (veya zorunluysa `LaTeX`) PDF çıktısı sıfır hata ve sıfır tanımsız atıfla derlendi.
- [ ] `Astro Starlight` / `MdBook` derlemesi, `Slidev` dışa aktarımı ve müfredat kavram DAG'ı temiz geçti.

## Deterministik Doğrulama Komutları

```powershell
# 1. Typst programlanabilir dizgi ve kaynakça derleme kapısı
typst compile main.typ build/output.pdf

# 2. MdBook dokümantasyon derlemesi ve gömülü kod örneği (doctest) doğrulaması
mdbook build
mdbook test

# 3. Astro Starlight veya Slidev statik yayın ve kırık bağlantı denetimi
npm run build
```
