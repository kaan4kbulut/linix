# CR-64: Görsel Tasarım, Marka, Vektör ve Üretken Görsel Stüdyosu — Mühendislik Yol Haritası

Bu belge; marka kimliği ve `DESIGN.md` estetik arketiplerinden `Figma`/`Penpot`/`Canva` prototipleme akışına, `Inkscape` ve `SVGO` tabanlı hassas vektör mühendisliğinden yerel `ComfyUI`/`Flux` üretken görsel ve PBR doku boru hatlarına, toplu varlık sıkıştırmadan **10 Maddeli Anti-AI-Slop Görsel Eleştiri Kapısı**na uzanan `L2` yol haritasıdır.

---

## 1. Uçtan Uca Görsel Tasarım ve Varlık Üretim Yaşam Döngüsü Aşamaları

1. **Faz 1 — Marka Stratejisi, Sanat Yönetimi ve `DESIGN.md` Arketip Kilidi:**
   - Ürünün kullanım bağlamına göre görsel arketip (`ARCH-COCKPIT`, `ARCH-FLUENT`, `ARCH-EDITORIAL`, `ARCH-HUD`), `OKLCH` algısal eş-parlaklık renk jetonları, en fazla 2 yazı tipi ailesi ve `4/8px` uzamsal ızgara `DESIGN.md` içinde dondurulur.
2. **Faz 2 — Etkileşimli UI/UX Prototipleme (`Penpot` / `Figma` / `Canva`):**
   - Bilgi mimarisi ve bileşen varyantları `Penpot` (açık kaynak yerel SVG/CSS Grid) veya `Figma` MCP köprüsü üzerinde tasarım jetonlarıyla bağlanır; pazarlama ve sunum şablonları aynı jetonlarla hizalanır.
3. **Faz 3 — Matematiksel Vektör ve İkonografi İnşası (`Inkscape` & `SVGO`):**
   - Logo, sembol, teknik illüstrasyon ve UI ikon setleri piksel ızgarasına oturan temiz Bezier eğrileriyle üretilir; metin-kontur dönüşümü ve `SVGO` düğüm sadeleştirmesi otomatikleştirilir.
4. **Faz 4 — Deterministik Üretken Görsel ve PBR Doku Sentezi (`ComfyUI` / `Flux`):**
   - Sabit `seed`, `ControlNet` (derinlik, normal, kenar çizgisi) ve `Inpainting` düğümlerinden oluşan JSON iş akışlarıyla konsept sahneler, ürün mockup'ları, 2B sprite sayfaları ve dikişsiz PBR oyun dokuları üretilir.
5. **Faz 5 — Renk Yönetimi ve Çoklu Format Sıkıştırma (`ImageMagick`, `oxipng`, `cwebp`, `avifenc`):**
   - Çıktılar `sRGB` / `Display P3` renk uzayına normalize edilir, DPI/boyut matrisleri kesilir ve web, masaüstü veya oyun motoru hedef bütçesine göre kayıpsız/algısal kayıplı paketlenir.
6. **Faz 6 — Canlı Render Alma ve 10 Maddeli Anti-AI-Slop Görsel Eleştiri Kapısı:**
   - Tüm varlıklar hedef arka plan ve gerçek tipografiyle birleştirilmiş nihai piksel görüntüsü olarak incelenir; 10 maddelik görsel eleştiri rubriğinden tam puan almayan varlık yayın dalına alınmaz.

---

## 2. Görsel Tasarım, Vektör ve Üretken Boru Hattı Mimari Diyagramı

```mermaid
flowchart LR
    DESIGN["DESIGN.md Sözleşmesi (Arketip + OKLCH + Tipografik Skala)"] --> PROTO["UI/UX Prototipleme (Penpot / Figma MCP / Canva MCP)"]
    DESIGN --> VEC["Vektör Mühendisliği (Inkscape CLI + SVGO + Piksel Izgarası)"]
    DESIGN --> GEN["Deterministik ComfyUI / Flux (ControlNet + Sabit Seed + PBR)"]
    PROTO --> COMP["Katmanlı Kompozisyon (Üretken Raster + Vektör Tipografi/Logo)"]
    VEC --> COMP
    GEN --> COMP
    COMP --> OPT["Toplu Optimizasyon (ImageMagick + oxipng + cwebp + avifenc)"]
    OPT --> CRIT["Canlı Render ve 10 Maddeli Anti-AI-Slop Eleştiri Kapısı"]
```

### Hedef Varlık Sınıfı ve Teknik Teslim Standartları Matrisi

| Varlık Sınıfı | Birincil Üretim Aracı | Teslim Formatı ve Renk Uzayı | Piksel / Geometri Standardı | Maksimum Boyut Bütçesi |
| :--- | :--- | :--- | :--- | :--- |
| **Arayüz İkon Seti** | `Inkscape` / `Penpot` + `SVGO` | `.svg` (`currentColor`, satır içi uyumlu) | `24x24` `viewBox`, `1.5px` sabit kontur, `<= 12` yol düğümü | `<= 1.5 KB` / ikon |
| **Kurumsal Logo ve Diyagram** | `Inkscape` CLI | `.svg` (ana) + `.png` (`2x`/`4x` yedek) | Metinler kontura çevrilmiş (`text-to-path`), tam oran kilidi | `<= 15 KB` (`.svg`) |
| **Web / Uygulama Hero & Mockup** | `ComfyUI` (`Flux`) + Vektör Katman | `.avif` + `.webp` (`sRGB`) | `1920x1080` veya `2400x1350`, güvenli metin alanı boş | `<= 180 KB` (`.avif`) |
| **2B Oyun Sprite / Atlas** | `ComfyUI` + `ImageMagick` + `oxipng` | `.png` (temiz düz alfa kanalı, `RGBA8`) | Sabit kare ızgarası (`64x64` / `128x128`), hale (*halo*) yok | `<= 2 MB` / atlas |
| **3B PBR Doku Paketi** | `ComfyUI` Seamless PBR İş Akışı | `.png` / `.ktx2` (`Albedo` `sRGB`; diğerleri `Linear`) | `1024x1024` veya `2048x2048` (`2^n`), `%100` dikişsiz | `<= 4 MB` / materyal seti |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **UI/UX ve Tasarım Sistemi** | `Penpot` (açık SVG/CSS Grid yerel) | Figma (`Figma` MCP), Sketch | Açık standart ve kendi sunucunda barındırma için `Penpot`; mevcut müşteri tasarım dosyası okumada `Figma` MCP kullanılır. |
| **Vektör İllüstrasyon ve İkon** | `Inkscape` (CLI + SVG yerel), `SVGO` | Adobe Illustrator, Affinity Designer | CI boru hattında komut satırından deterministik SVG dönüşümü ve temizliği için `Inkscape` + `SVGO` birincildir. |
| **Üretken Görsel ve Doku** | `ComfyUI` (REST/WS API) + `Flux` / `ControlNet` | Midjourney, Adobe Firefly, Substance 3D Sampler | Düğüm grafiği JSON sürümlendirmesi, yerel GPU gizliliği, `ControlNet` ve dikişsiz PBR kontrolüyle `ComfyUI` standarttır. |
| **Raster İşleme ve Sıkıştırma** | `ImageMagick`, `oxipng`, `libwebp` (`cwebp`), `libavif` (`avifenc`), `Krita` | Adobe Photoshop, TinyPNG SaaS | Toplu betiklenebilir renk dönüşümü ve sıfır dış veri sızıntılı sıkıştırmada açık CLI zinciri zorunludur. |
| **Hızlı Yayın ve Sunum Şablonu** | Kodlanmış HTML/SVG -> PNG/PDF Şablonları | `Canva` (`Canva` MCP), Adobe Express | Tekrarlayan veri odaklı kartlarda kodlanmış SVG/HTML şablonu; ortak pazarlama akışında `Canva` MCP kullanılır. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Görsel Kalite, Kontrast ve Boyut Kısıtları
- **Algısal Kontrast ve Renk Disiplini:** Metin-zemin kontrastı `WCAG 2.2 AA` (`>= 4.5:1` normal metin, `>= 3.0:1` büyük başlık ve aktif UI ikonu) altına düşemez; birincil vurgu rengi ekran yüzeyinin `%10`'unu aşamaz.
- **Vektör ve Raster Ağırlık Tavanı:** `SVGO` sonrası ikon başına boyut `<= 1.5 KB`; tam genişlikli hero görseli AVIF/WebP formatında `<= 180 KB` (`LCP <= 2.5 sn` bütçesiyle uyumlu) olmalıdır.
- **PBR Fiziksel Doğruluk:** `Albedo` haritasında gömülü gölge veya parlama (*baked highlight/shadow*) bulunmamalı; parlaklık değerleri fiziksel PBR aralığında (`30–240 sRGB`) kalmalı ve `Normal`/`Roughness` haritaları `Linear` renk uzayında dışa aktarılmalıdır.
- **Üretken Tekrarlanabilirlik:** Üretimde kullanılan her AI görselinin tam `ComfyUI` iş akışı JSON'u, model özeti, `seed` numarası ve son işlem komutu depoda kayıtlı olmalıdır.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **VIS-G0** | `DESIGN.md` ve Arketip Kapısı | Marka özeti ve hedef ürün sınıfı | Arketip seçilmiş, `OKLCH` jetonları, yazı tipi lisansları ve `4/8px` ızgara kilitlenmiş. |
| **VIS-G1** | Vektör Hijyeni (`SVGO`) Kapısı | Ham `.svg` ikon ve logo dosyaları | `svgo` sıfır hata, sabit `viewBox`, editör metadatası silinmiş ve piksel hizası tam. |
| **VIS-G2** | Üretken Tutarlılık ve PBR Kapısı | `ComfyUI` / bulut ham çıktıları | Sıfır anatomi/yazı artefaktı, `2x2` döşeme testinde PBR dikiş izi `0`, `seed` kayıtlı. |
| **VIS-G3** | 10/10 Anti-AI-Slop Render Kapısı | Optimize edilmiş nihai görsel/ekran | Canlı render gözle incelendi, 10 maddelik rubrik `10/10 GECTI`, bayt bütçesi aşılmadı. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Üretken Modelin İçine Metin ve Logo Çizdirmek:**
  - *Görsel Etki:* Difüzyon modellerinin ürettiği mikro-harf kaymaları, eğri kerning ve bozuk marka sembolleri anında ucuz "AI slop" hissi yaratır.
  - *Önlem:* Üretken modeli yalnızca temiz arka plan, ışık, malzeme veya illüstrasyon katmanı için kullan; tüm tipografi, UI çerçevesi ve logoyu `Inkscape`/SVG/CSS katmanında keskin vektör olarak bindir.
- **Kör Teslim (Render Almadan SVG veya CSS Yazmak):**
  - *Görsel Etki:* Kodda doğru görünen SVG yollarının üst üste binmesi, kırpılan Türkçe karakterler veya okunaksız düşük kontrastlı metinler kullanıcıya bozuk ulaşır.
  - *Önlem:* Her SVG ve kompozisyonu PNG'ye veya canlı tarayıcı görünümüne render edip `read_file` / `chrome_devtools` ile bizzat gözle denetle.
- **Işığı Üzerine Fırınlanmış (*Baked Lighting*) Sahte PBR Dokusu:**
  - *Sistem Etkisi:* Sert yönlü gölge içeren bir fotoğrafı doğrudan `Albedo` kanalı olarak oyun motoruna veya Blender sahnesine vermek, dinamik ışık döndüğünde fiziksel olarak imkansız çift gölgeler üretir.
  - *Önlem:* `Albedo` kanalını yönlü gölgeden arındır (*delighting*) ve yüzey rölyefini yalnızca `Normal` + `Roughness` + `AO` kanallarında taşı.
- **Kontrolsüz İkon ve Renk Enflasyonu:**
  - *Görsel Etki:* Farklı köşe yuvarlaklığına ve çizgi kalınlığına sahip 3 ayrı ikon paketini ve rastgele hex kodlarını karıştırmak görsel güvenilirliği yıkar.
  - *Önlem:* Tek ikon ailesi (`1.5px` kontur) ve yalnızca `DESIGN.md` `OKLCH` semantik jetonlarını zorunlu tut.

---

## 6. Görsel Stüdyo ve Marka Teslim (Sign-Off) Dizin Yapısı

```text
release/visual-kit-v1/
├── DESIGN.md                         # Kilitli estetik arketip, OKLCH jetonlari ve tipografi sozlesmesi
├── vectors/                          # SVGO temizlikli ikon seti, kontur logolar ve kaynak .svg dosyalari
├── workflows/                        # Tekrarlanabilir ComfyUI JSON dugum grafikleri ve seed kayitlari
├── web_dist/                         # sRGB normalize edilmis .avif, .webp ve oxipng .png paketleri
├── pbr_materials/                    # 2^n dikissiz Albedo, Normal, Roughness ve AO doku haritalari
└── critique/visual_audit_report.md   # Canli render kanitli 10/10 Anti-AI-Slop denetim raporu
```
