---
name: linix-64-creative-visual-design
description: "DESIGN.md estetik arketip seçimi, Inkscape/SVGO vektör üretimi, ComfyUI/Flux görsel-PBR doku boru hattı, toplu optimizasyon ve 10 Maddeli Anti-AI-Slop denetim kılavuzu."
---

# Operasyonel Beceri: Görsel Tasarım, Marka, Vektör ve Üretken Görsel Stüdyosu (CR-64)

Bu beceri; marka kimliği ve estetik arketip kilitlemeden temiz vektör üretimine (`Inkscape`/`SVGO`), deterministik `ComfyUI`/`Flux` görsel ve PBR doku sentezinden **10 Maddeli Anti-AI-Slop Görsel Eleştiri Rubriği** ile canlı render doğrulamasına kadar uygulama adımlarını tanımlar.

## Adım 1: `DESIGN.md` Estetik Arketipini ve Görsel Jetonları Kilitle

Herhangi bir görsel varlık veya prototip üretmeden önce aşağıdaki 4 arketipten görev bağlamına uyan tek bir sanat yönünü seç ve `DESIGN.md` içine sabitle:

| Arketip Kodu | Görsel Karakter ve Yüzey Dili | Tipografi ve Yoğunluk | İdeal Uygulama Alanı |
| :--- | :--- | :--- | :--- |
| **`ARCH-COCKPIT`** | Linear/Raycast tarzı koyu `OKLCH` katmanlar, `1px` keskin kenarlık, sıfır süs gölgesi | Sıkı `12-15px` arayüz sans + `tabular-nums` mono | Geliştirici araçları, telemetri, finans ve mühendislik konsolları |
| **`ARCH-FLUENT`** | Windows 11 `Mica`/`Acrylic` doğal derinlik, sistem teması uyumlu yumuşak `6-8px` köşe | `Segoe UI Variable` / temiz geometrik sans, dengeli yoğunluk | Yerel Windows 11 masaüstü üretkenlik ve sistem uygulamaları |
| **`ARCH-EDITORIAL`** | Kağıt dokusu hissi veren yüksek kontrast açık/koyu zemin, güçlü optik boşluk | Karakterli serif başlık + okunaklı metin gövdesi (`65-75` karakter) | Teknik yayın, marka hikayesi, dokümantasyon ve raporlama |
| **`ARCH-HUD`** | Yüksek kontrast semantik durum renkleri (`amber`/`cyan`/`emerald`), sıfır bulanıklık | Kalın okunaklı teknik etiketler, yüksek bakış hızı | Saha tableti, oyun içi arayüz, canlı yayın katmanı ve donanım paneli |

## Adım 2: Prototipleme (`Figma` / `Penpot` / `Canva`) ve Temiz Vektör (`Inkscape` + `SVGO`)

1. **Tasarım-Kod Senkronu:** `Figma` MCP veya açık kaynak `Penpot` dosyalarından renk, boşluk ve bileşen ölçülerini doğrudan `DESIGN.md` jetonlarına eşle; sunum/sosyal kartlarda `Canva` veya SVG şablonlarını aynı tipografik ölçekle sınırla.
2. **Hassas SVG Üretimi:** Tüm UI ikonlarını sabit `viewBox="0 0 24 24"`, tam sayı/yarım piksel koordinat hizası, tek çizgi kalınlığı (`stroke-width="1.5"`), `stroke-linecap="round"` ve `stroke="currentColor"` standardında üret.
3. **Otomatik Vektör Temizliği:** Metin içeren logolarda dağıtım kopyasını `inkscape --export-text-to-path` ile kontura çevir ve `svgo` ile editör kalıntılarını temizle.

## Adım 3: Deterministik `ComfyUI` / `Flux` Üretimi, PBR Doku ve Raster Optimizasyonu

1. **Tekrarlanabilir İş Akışı Grafiği:** Yerel `${COMFYUI_HOST}` (`/prompt` REST + `/ws` WebSocket) veya bulut görsel API çağrılarında sabit `seed`, `ControlNet` (Canny/Depth) yapısal kılavuzu ve marka renk paleti kısıtını JSON iş akışı olarak kaydet. Görselin içine yapay zekâ ile küçük metin/logo yazdırma; metni vektör katmanında üstüne bindir.
2. **Dikişsiz PBR Oyun Dokusu:** Oyun ve 3B sahneler için üretilen dokularda dairesel sarma (*circular padding / seamless tiling*) aktif olmalı; `Albedo` (ışıksız saf renk), `Normal` (OpenGL/DirectX yönü belirtilmiş), `Roughness` ve `AO` haritaları `2^n` (`1024x1024` / `2048x2048`) boyutunda ayrıştırılmalıdır.
3. **Toplu Sıkıştırma Boru Hattı:** Çıktıları `ImageMagick` ile `sRGB` profiline normalize et; kayıpsız UI/sprite PNG'lerini `oxipng`, web/uygulama fotoğraflarını `cwebp` ve `avifenc` ile paketle.

## Adım 4: 10 Maddeli Anti-AI-Slop Görsel Eleştiri Rubriği (Zorunlu Canlı Render Denetimi)

Üretilen her görseli/ekranı PNG olarak render al, `read_file` veya `chrome_devtools` ile doğrudan görüntüle ve şu **10 maddenin tamamından** geçmeden teslim etme:

1. **Amaçlı Vurgu Kısıtı:** Birincil vurgu rengi toplam piksel alanının `< %10`'unda ve yalnızca odak noktalarında mı?
2. **Sıfır Mor-Neon Slop Gradyanı:** Varsayılan yapay zekâ mor-camgöbeği parlaması ve gereksiz neon `drop-shadow` tamamen temiz mi?
3. **Yüzey ve Derinlik Ayrımı:** Katmanlar iç içe ağır kart yığınları yerine `OKLCH` ton farkı ve `1px` zarif sınırlarla ayrışıyor mu?
4. **Optik Hizalama ve 4/8px Ritim:** Kenar boşlukları, görsel ağırlık merkezi ve taban çizgileri (*baseline*) milimetrik hizalı mı?
5. **Tipografik Disiplin ve Türkçe Hijyeni:** En fazla 2 yazı tipi ailesi var mı; Türkçe karakterler (`ğ, ü, ş, ı, İ, ö, ç`) kırpılmadan doğru glifle basılıyor mu?
6. **WCAG Kontrast Geçerliliği:** Arka plan üzerindeki her metin `>= 4.5:1` (büyük başlık/ikon `>= 3.0:1`) kontrast oranını sağlıyor mu?
7. **Vektör ve İkon Tutarlılığı:** Tek ikon ailesi ve tek kontur kalınlığı kullanıldı mı; UI içinde rastgele emoji veya bulanık raster ikon yok mu?
8. **Sıfır Üretken Artefakt:** AI görsellerinde bozuk parmak/anatomi, anlamsız uydurma harfler, eriyen kenar veya perspektif hatası sıfır mı?
9. **Kenar, Kırpma ve Dikiş Sürekliliği:** Farklı en-boy oranlarında güvenli alan (*safe-zone*) korunuyor ve PBR dokular izsiz döşeniyor mu?
10. **Bayt ve Profil Bütçesi:** Dosya boyutu hedef bütçenin altında, alfa kanalı temiz ve `sRGB` renk profili gömülü mü?

## Deterministik Kontrol Listesi

- [ ] `DESIGN.md` arketipi ve `OKLCH` renk jetonları üretilen tüm vektör/raster varlıklarla birebir uyumlu.
- [ ] SVG dosyaları `Inkscape`/`SVGO` ile temizlendi ve farklı ölçeklerde render edilerek kontrol edildi.
- [ ] `ComfyUI` JSON iş akışı ve `seed` kaydedildi; üretken çıktılar vektör tipografiyle temiz biçimde birleştirildi.
- [ ] **10 Maddeli Anti-AI-Slop Rubriği** gerçek render görüntüsü incelenerek `10/10 GECTI` olarak doğrulandı.

## Doğrulama Komutları

```bash
inkscape assets/src/brand_mark.svg --export-plain-svg --export-filename=assets/icons/brand_mark.svg
npx svgo --folder assets/icons --Precision 2
magick assets/raw/hero.png -strip -colorspace sRGB -resize 1920x1080^ -gravity center -extent 1920x1080 assets/dist/hero.png
oxipng -o 4 --strip safe assets/dist/hero.png
cwebp -q 82 assets/dist/hero.png -o assets/dist/hero.webp && avifenc --min 20 --max 28 assets/dist/hero.png assets/dist/hero.avif
```
