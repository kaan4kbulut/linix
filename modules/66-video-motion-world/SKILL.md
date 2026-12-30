---
name: linix-66-video-motion-world
description: "Remotion kelime-zamanlamalı video, Manim teknik animasyon, Blender bpy başsız VFX, gemini-omni-1.2-flash / genie-4 üretimi, FFmpeg BT.709 paketleme ve OBS WebSocket yayın kılavuzu."
---

# Operasyonel Beceri: Programatik Video, Animasyon, VFX ve Canlı Yayıncılık (CR-66)

Bu beceri; kod tabanlı deterministik videodan (`Remotion`, `Manim`, `Blender bpy`), üretken video ve gerçek zamanlı dünya simülasyonuna (`gemini-omni-1.2-flash`, `models/genie-4`, `ComfyUI`), `FFmpeg` renk/kodek mühendisliğinden `OBS Studio` WebSocket canlı yayın otomasyonuna kadar uygulama adımlarını içerir.

## Adım 1: `Remotion` Deterministik Kompozisyon ve Kelime-Zamanlamalı Dinamik Altyazı

1. **Saf Kare Fonksiyonu Kuralı:** `Remotion` içinde tüm pozisyon, opaklık ve ölçek değerlerini `const frame = useCurrentFrame()` ile `interpolate()` veya `spring()` üzerinden hesapla; CSS `@keyframes` ve `setTimeout` kullanma.
2. **`CR-62` Altyazı ve `CR-61` Jeton Bağlaması:** `Faster-Whisper` kelime-zamanlamalı JSON dizisini (`{word, start, end}`) kare numarasına (`Math.round(start * fps)`) eşleyerek aktif kelimeyi `DESIGN.md` vurgu rengiyle aydınlat; `9:16` dikey ve `16:9` yatay varyantlarda alt `%15` güvenli bölgeyi koru.
3. **Ön-Render Kare Kontrolü:** Tam videoyu işlemeden önce `npx remotion still src/index.ts MainComp out/check.png --frame=90` komutuyla örnek kare alıp `read_file` ile görsel hizalamayı doğrula.

## Adım 2: `Manim` Algoritma Animasyonu ve Başsız `Blender bpy` VFX Boru Hattı

1. **Teknik/Matematiksel Sahneler (`Manim`):** Mimari diyagram, sinyal dalgası ve veri yapısı anlatımlarını `manim render -qh --fps 60 scenes/arch_flow.py ArchFlowScene` komutuyla temiz vektörel geçişlerle üret.
2. **Başsız 3B Sinematik (`Blender`):** Ürün çekimi ve VFX birleştirmelerinde GUI açmadan `blender -b scene.blend -P scripts/render_pass.py` çalıştır; ara birleştirme için doğrusal `OpenEXR` (`16-bit half float`), hızlı önizleme için `EEVEE`, fiziksel ışın izleme için `Cycles` seç.

## Adım 3: Üretken Video (`gemini-omni-1.2-flash`) ve Dünya Simülasyonu (`models/genie-4`)

1. **Klip Üretimi ve Uzatma (`gemini-omni-1.2-flash`):** `google-genai >= 2.30.1` `Interactions API` ve `Files API` üzerinden metinden/ilk kareden (`3s–15s`), ilk-son anahtar kare geçişinden (`3s–10s`) veya `30s`'ye kadar kademeli uzatmayla B-roll üret; uzun kaynak videoları yüklemeden önce `FFmpeg` ile `720p`/`24fps` optimize et.
2. **Etkileşimli Dünya (`models/genie-4`):** `v1beta` Live Interactions üzerinde `16:9` `720p` `24 fps` + `48 kHz` stereo ses akışını tarayıcıda `{ transport: "webrtc" }` ve geçici `auth_tokens/...` ile bağla (`120 sn` üst sınır). Oturum bittiğinde faturalandırmayı durdurmak için `detach()` değil, mutlaka `complete()` çağır:

```typescript
// Tarayici WebRTC oturum sonlandirma kurali (models/genie-4)
async function closeWorldSession(session: { complete: () => Promise<void> }) {
  try {
    await session.complete(); // Sunucu oturumunu ve faturalandirmayi kesin olarak kapatir
  } catch (err) {
    console.error("Genie oturum kapatma hatasi:", err);
  }
}
```

## Adım 4: `FFmpeg` Renk/Kodek Paketleme ve `OBS Studio` WebSocket Otomasyonu

1. **CFR ve `BT.709` Masterlama:** Farklı kaynaklardan gelen klipleri kurgu öncesi ortak kare hızına (`fps=30` veya `fps=60`), `BT.709` renk bayraklarına, `yuv420p` piksel formatına ve `CR-62` `-14 LUFS` ses izine sabitle; web akışı için `-movflags +faststart` ekle.
2. **`obs-websocket` v5 Sahne Orkestrasyonu:** `${OBS_WS_HOST}` bağlantısında ortam değişkeninden (`${OBS_WS_PASSWORD}`) kimlik doğrula; `SetCurrentProgramScene`, `GetStreamStatus` ve `GetStats` çağrılarıyla kodlama gecikmesini ve düşen kare oranını (`< %0.5`) izle; medya kaynağı hata verdiğinde otomatik olarak `Fallback_Slate` sahnesine geç.

## Deterministik Kontrol Listesi

- [ ] `Remotion` ve `Manim` sahneleri örnek PNG kare denetiminden (`read_file`) sıfır taşma ve tam kontrastla geçti.
- [ ] `gemini-omni-1.2-flash` klipleri hedef CFR kare hızına dönüştürüldü; `genie-4` akışında `complete()` garantilendi.
- [ ] `ffprobe` çıktısında video `yuv420p`, `bt709`, sabit kare hızlı ve ses `48 kHz` `EBU R128` uyumlu.
- [ ] `OBS` WebSocket otomasyonu şifreli bağlantıyla ve `Fallback_Slate` güvenlik sahnesiyle doğrulandı.

## Doğrulama Komutları

```bash
npx remotion still src/index.ts MainVideo build/frame_preview.png --frame=60
npx remotion render src/index.ts MainVideo build/program_raw.mp4 --codec=h264
ffmpeg -hide_banner -y -i build/program_raw.mp4 -i build/voice_master.wav -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart dist/final_master.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,color_space -of json dist/final_master.mp4
```
