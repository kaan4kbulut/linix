# Çok-Ajanlı İş Akışı 2 — Yaratıcı Görsel, Ses, Müzik ve Programatik Video Stüdyosu

Bu boru hattı; rastgele AI video/görsel halüsinasyonları yerine **üretken modelleri (`ComfyUI`/`Flux`/TTS/Live) deterministik kod motorlarıyla (`Remotion`/`Manim`/`Faster-Whisper`/`FFmpeg`/`OBS`)** birleştirir.

```mermaid
flowchart LR
    S0["Senaryo & Sanat Yönetimi\n(DESIGN.md + Zaman Çizelgesi)"]
    V1["Görsel & Doku Üretimi\n(CR-64: ComfyUI/Flux + Inkscape SVG)"]
    A1["Seslendirme & Kelime Zamanlama\n(CR-65: TTS + Faster-Whisper JSON)"]
    M1["Müzik & SFX Mastering\n(CR-65: Strudel/Lyria + EBU R128)"]
    C1["Kodla Video & Dünya Kompozisyonu\n(CR-66: Remotion / Manim / Blender / Genie 4)"]
    B1["Çıktı & Yayın Kontrolü\n(FFmpeg yuv420p + OBS WebSocket)"]

    S0 --> V1 & A1 & M1
    V1 & A1 & M1 --> C1 --> B1
```

## Uygulama Kuralları
1. **Görsel Tutarlılık (`CR-64`):** Tüm görseller aynı renk paleti, tohum (*seed*)/stil referansı ve çözünürlük bütçesiyle üretilir; ikonlar piksel yerine temiz `SVGO` optimize SVG olarak tutulur.
2. **Milisaniye Hassasiyetli Ses-Altyazı Eşlemesi (`CR-65`):** Üretilen veya kaydedilen her ses dosyası `Faster-Whisper` üzerinden geçirilerek kelime bazlı `start/end` JSON zaman damgaları çıkarılır; müzik ve diyalog `-16 LUFS` / `-1.0 dBTP` tavanında dengelenir.
3. **Kod-Güdümlü Kurgu (`CR-66`):** Dinamik arayüz/altyazı bindirmeleri `Remotion` (React), teknik ve matematiksel diyagramlar `Manim`, 3B sahneler `Blender bpy` ile deterministik kare hızında (`60 FPS` CFR) render edilir.
