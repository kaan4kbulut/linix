# CR-66: Programatik Video, Animasyon, VFX ve Canlı Yayıncılık — Mühendislik Yol Haritası

Bu belge; `Remotion` tabanlı deterministik React video kompozisyonu ve kelime-zamanlamalı dinamik altyazıdan `Manim` matematiksel/teknik animasyona, başsız `Blender bpy` VFX kurgusundan `gemini-omni-1.2-flash` ve `models/genie-4` üretken video/dünya sistemlerine, `FFmpeg` renk/kodek boru hattından `OBS Studio` WebSocket canlı yayın otomasyonuna uzanan `L2` yol haritasıdır.

---

## 1. Uçtan Uca Programatik Video ve Canlı Yayıncılık Yaşam Döngüsü Aşamaları

1. **Faz 1 — Senaryo, Zaman Çizelgesi, Çözünürlük ve Güvenli Alan Sözleşmesi:**
   - Hedef mecraya göre çerçeve geometrisi (`16:9` `1080p`/`4K` veya `9:16` dikey), sabit kare hızı (`24`/`30`/`60 fps`), `CR-61` `DESIGN.md` tipografi/renk jetonları ve `CR-62` ses/transkript JSON zaman çizelgesi kilitlenir.
2. **Faz 2 — Üretken Sinematografi ve 3B/Teknik Sahne Üretimi:**
   - Teknik açıklamalar `Manim` sahneleri, 3B ürün ve VFX planları başsız `Blender` (`Cycles`/`EEVEE` `bpy`) betikleri olarak üretilir.
   - Sinematik B-roll ve anahtar kare geçişleri `gemini-omni-1.2-flash` veya yerel `ComfyUI` ile; gerçek zamanlı etkileşimli dünya deneyimleri `models/genie-4` (`v1beta` WebRTC) ile oluşturulur.
3. **Faz 3 — `Remotion` ile Kod Tabanlı Kompozisyon ve Dinamik Altyazı:**
   - Tüm video katmanları, grafik kartlar, kod vurguları ve `Faster-Whisper` kelime-zamanlamalı dinamik altyazılar `Remotion` üzerinde kare-deterministik bileşenler olarak birleştirilir.
4. **Faz 4 — Anahtar Kare Görsel Eleştirisi (Still-Frame QA):**
   - Uzun render başlamadan kritik geçiş kareleri PNG olarak çıkarılıp `read_file` ile gözle incelenir; kırpılan metinler, güvenli bölge ihlalleri ve kontrast kusurları giderilir.
5. **Faz 5 — `FFmpeg` Renk Uzayı, CFR ve `EBU R128` Master Paketleme:**
   - Doğrusal `OpenEXR`/ara `ProRes` çıktılar `BT.709` `yuv420p` renk uzayına, sabit kare hızına (`CFR`), `CR-62` `-14`/`-16 LUFS` ses izine ve `+faststart` akış yapısına dönüştürülür.
6. **Faz 6 — `OBS Studio` WebSocket Canlı Yayın ve Otomatik Kurtarma:**
   - `obs-websocket` v5 üzerinden sahne geçişleri, alt bant tetikleyicileri, kodlayıcı kare düşme telemetrisi ve kaynak arızasında devreye giren `Fallback_Slate` sahnesi çalıştırılır.

---

## 2. Programatik Video, VFX ve Canlı Yayın Mimari Diyagramı

```mermaid
flowchart LR
    TOKENS["CR-61 DESIGN.md Görsel Jetonlar ve SVG Varlıklar"] --> REMO["Remotion Deterministik Video ve Dinamik Altyazı"]
    AUDIO["CR-62 EBU R128 Master Ses ve Kelime-Zamanlamalı JSON"] --> REMO
    MANIM["Manim 60fps Matematiksel ve Mimari Animasyon"] --> REMO
    BLEND["Başsız Blender bpy (Cycles / EEVEE / OpenEXR / VSE)"] --> REMO
    GENVID["Üretken Video ve Dünya (gemini-omni-1.2-flash / ComfyUI / genie-4)"] --> REMO
    REMO --> FFMPEG["FFmpeg Master Boru Hattı (CFR + BT.709 + yuv420p + faststart)"]
    FFMPEG --> VOD["Kayıpsız Arşiv (FFV1 / ProRes) ve Dağıtım (H.264 / AV1)"]
    FFMPEG --> OBS["OBS Studio (obs-websocket v5 Otomasyonu + Fallback Slate)"]
```

### Video Motorları, Formatlar ve Yayın Teslim Matrisi

| Üretim Katmanı | Birincil Motor | Çözünürlük / Kare Hızı | Ara / Teslim Kodeği | Kritik Mühendislik Kısıtı |
| :--- | :--- | :--- | :--- | :--- |
| **Programatik UI ve Kurgu** | `Remotion` (React + TS) | `1080p` / `4K` @ `30`/`60 fps` | `ProRes 422` (ara) / `H.264` | `%100` saf `useCurrentFrame()` fonksiyonu |
| **Algoritma / Matematik** | `Manim Community` | `1080p` / `4K` @ `60 fps` | Şeffaf `.mov` (`ProRes 4444`) / `.mp4` | Sabit LaTeX ölçeği ve yumuşak eğri enterpolasyonu |
| **3B VFX ve Ürün Çekimi** | `Blender` (`bpy` CLI) | `1080p` / `4K` @ `24`/`60 fps` | `OpenEXR` (`Linear`) -> `BT.709` | Başsız (`-b`) betik ve sabit tohumlu ışık örnekleme |
| **Üretken Video Klip** | `gemini-omni-1.2-flash` | `360p`–`4K` (`16:9` / `9:16`) | `.mp4` -> `FFmpeg` CFR normalize | `3s–15s` üretim, `30s`'ye kadar uzatma, Files API ön hazırlık |
| **Etkileşimli Dünya** | `models/genie-4` | `1280x720` (`16:9`) @ `24 fps` | `v1beta` WebRTC + `48 kHz` stereo | Maksimum `120 sn` oturum ve zorunlu `complete()` kapatma |
| **Canlı Yayın Orkestrasyonu** | `OBS Studio` + `obs-websocket` | `1080p60` (`6000–8000 kbps`) | Donanım `NVENC` / `VAAPI` (`H.264`/`AV1`) | `2 sn` anahtar kare aralığı (`keyint`), `< %0.5` kare kaybı |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **Hareketli Grafik ve Veri Videosu** | `Remotion` (kaynak-açık ekosistem), `Motion Canvas` | Adobe After Effects | `git` ile sürümlenen, JSON/veritabanı güdümlü binlerce varyant üretebilen `Remotion` kod iş akışı birincildir. |
| **Teknik / Bilimsel Animasyon** | `Manim Community` | Özel After Effects Eklentileri, Cinema 4D MoGraph | Matematiksel formül, grafik ve protokol anlatımında `Manim` rakipsiz doğruluk sunar. |
| **3B Sinematik, VFX ve Kurgu** | `Blender` (`Cycles`/`EEVEE`/`VSE`), `Natron`, `Kdenlive` | Autodesk Maya, Foundry Nuke, DaVinci Resolve Studio | Python (`bpy`) üzerinden `%100` başsız CI otomasyonu sayesinde 3B ve birleştirmede `Blender` standarttır. |
| **Üretken Video ve Dünya** | Yerel `ComfyUI` Video İş Akışları | `gemini-omni-1.2-flash`, `models/genie-4`, Runway | Yerel gizlilikte `ComfyUI`; yüksek çözünürlüklü referanslı klipte `gemini-omni-1.2-flash`, etkileşimli dünyada `genie-4` seçilir. |
| **Kodlama ve Canlı Yayıncılık** | `FFmpeg`, `OBS Studio` (`obs-websocket` v5) | Telestream Vantage, vMix Pro, Donanım Reji Masaları | Evrensel kodek doğruluğunda `FFmpeg` ve programatik WebSocket reji kontrolünde `OBS Studio` endüstri omurgasıdır. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Zamanlama, Kodek ve Yayın Kısıtları
- **Kare Hızı ve A/V Senkron Kararlılığı:** Nihai teslim videosunda `r_frame_rate` ile `avg_frame_rate` birebir eşit (`CFR`) olmalı; ses-görüntü dudak/vurgu kayması `±20 ms` sınırını aşmamalıdır.
- **Altyazı Okuma Hızı ve Güvenli Bölge:** Dinamik altyazılar saniyede `<= 18` karakter hızını aşmamalı, kenarlardan en az `%8` içeride (`title-safe`) durmalı ve arka plan hareketinden bağımsız `>= 4.5:1` kontrast sağlamalıdır.
- **Canlı Yayın Kodlayıcı Sağlığı:** `OBS Studio` canlı yayınında ağ/kodlayıcı kaynaklı düşen kare oranı `< %0.5`, kare işleme süresi `60 fps` için `< 14 ms` ve anahtar kare aralığı tam `2.0 sn` olmalıdır.
- **`genie-4` Gecikme ve Bütçe Sınırı:** Etkileşimli dünya oturumları `< 150 ms` RTT bölgelerinde `24 fps` hedefler, `120 sn` üst sınırda sonlanır ve çıkışta `complete()` ile açık oturum kaçağı `0` tutulur.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **VID-G0** | Anahtar Kare (`Still`) Görsel Kapısı | `Remotion` / `Manim` / `Blender` sahne kodu | En az 3 örnek PNG karesi gözle incelendi; kırpılma, taşma ve kontrast hatası `0`. |
| **VID-G1** | Determinizm ve Oturum Güvenliği Kapısı | Sahne kaynak kodu + `genie-4` istemcisi | `Remotion` içinde zamansal rastgelelik yok; `genie-4` akışında `complete()` zorunlu bağlı. |
| **VID-G2** | `ffprobe` Renk, CFR ve Ses Kapısı | Render edilmiş nihai `.mp4` / `.mkv` | `r_frame_rate == avg_frame_rate`, `pix_fmt=yuv420p`, `bt709` ve `EBU R128` ses doğrulandı. |
| **VID-G3** | `OBS` Yayın ve Fallback Tatbikat Kapısı | `obs-websocket` otomasyon betiği | Kimlik doğrulamalı bağlantı kuruldu, kare kaybı `< %0.5` ve `Fallback_Slate` geçişi çalıştı. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **`Remotion` Sahnelerinde `useEffect` / CSS Geçişiyle Animasyon Yapmak:**
  - *Sistem Etkisi:* Paralel başsız tarayıcı işçileri kareleri sırasız işlediği için zamana bağlı CSS animasyonları kareler arasında titreme (*flicker*) ve kopuk sıçramalar üretir.
  - *Önlem:* Tüm hareketleri yalnızca `useCurrentFrame()` değerinden matematiksel olarak türet.
- **`models/genie-4` Oturumunda Yalnızca `detach()` Çağırmak:**
  - *Maliyet Etkisi:* Yerel WebSocket/WebRTC bağlantısını kapatmak sunucudaki dünya simülasyonunu durdurmaz; oturum zaman aşımına kadar arka planda ücret yazmaya devam eder.
  - *Önlem:* Sekme kapanışı ve çıkış akışlarında her zaman `await session.complete()` çağır.
- **Değişken Kare Hızlı (`VFR`) Kayıtları Doğrudan Kurguda Birleştirmek:**
  - *Görsel/İşitsel Etki:* Telefon veya ekran kayıtlarındaki değişken kare aralıkları kurgu ilerledikçe sesin görüntüden saniyelerce kaymasına yol açar.
  - *Önlem:* Kurgudan önce tüm ham girdileri `FFmpeg` `-fps_mode cfr` ile hedef sabit kare hızına dönüştür.
- **Doğrusal (`Linear` / `OpenEXR`) Render Çıktısını Dönüşümsüz MP4 Yapmak:**
  - *Görsel Etki:* `Blender` doğrusal ışık verisini uygun ton eşleme (`AgX` / `Filmic` -> `BT.709`) olmadan doğrudan sıkıştırmak karanlık veya patlamış yanlış renkler üretir.
  - *Önlem:* Renk yönetimi dönüşümünü (`OCIO` / `BT.709` etiketleri) boru hattında açıkça uygula ve örnek kare üzerinde doğrula.

---

## 6. Video, Animasyon ve Yayıncılık Teslim (Sign-Off) Dizin Yapısı

```text
release/video-broadcast-v1/
├── remotion/                         # Kare-deterministik React sahneleri ve dinamik altyazi bilesenleri
├── manim_blender/                    # Manim .py sahneleri ve bassiz Blender bpy kamera/isik betikleri
├── generative/                       # gemini-omni-1.2-flash / ComfyUI is akislari ve genie-4 istemcisi
├── previews/                         # Kalite kapisinda gozle denetlenmis anahtar kare .png ciktilari
├── masters/                          # CFR, BT.709, yuv420p, faststart ve EBU R128 muhurlu .mp4/.mov
└── obs_automation/                   # obs-websocket v5 sahne profili ve Fallback_Slate kurtarma betigi
```
