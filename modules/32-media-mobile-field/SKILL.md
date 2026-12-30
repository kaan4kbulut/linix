---
name: linix-32-media-mobile-field
description: "Android CLI/ADB saha uygulaması, <42C pil/termal bütçe yönetimi, WebRTC/LiveKit SFU + coturn kurulumu, FFmpeg medya normalizasyonu ve cpal/RNNoise ses DSP uygulama prosedürü."
---

# `SW-32` Operasyonel Beceri Kılavuzu — Mobil Saha ve Gerçek Zamanlı Medya (`L1`)

## 1. Mobil Saha ve Medya Mimarisi Seçim Matrisi

| Senaryo / İş Yükü | Birincil Yığın (`ADOPT`) | Kritik Bütçe | Mimari Gerekçe |
| :--- | :--- | :--- | :--- |
| **Kamera / Ses / BLE Yoğun Saha** | `Kotlin` + `Jetpack Compose` / `SwiftUI` + Rust FFI | `< 42°C` batarya, `60 FPS` UI | Donanım `MediaCodec`/`VideoToolbox`, Oboe/CoreAudio ve ön plan servis kontrolü |
| **Form ve İş Akışı Odaklı Çapraz Mobil** | `Flutter` veya `React Native` + yerel köprü | `< %1.5 / saat` boşta pil | Tek kod tabanıyla hızlı saha formu; ağır DSP/medya Rust modülünde kalır |
| **Android Saha Uç Sunucusu / Geçit** | `Termux` + statik Rust ikilisi + `Tailscale`/`iroh` | Sıfır veri kaybı, UPS pil etkisi | Saha telefonunu şifreli mesh üzerinde yerel önbellek ve sensör geçidine dönüştürür |
| **Çoklu Gerçek Zamanlı Ses/Video** | `WebRTC` + `LiveKit` SFU + `coturn` (UDP + TLS 443) | `<= 120 ms` uçtan uca ses | `N > 2` katılımcıda yükleme trafiğini sabitler ve CGNAT duvarlarını aşar |
| **Gerçek Zamanlı Ses DSP Çekirdeği** | Rust `cpal` + SPSC halka tampon + `RNNoise` + AEC | `<= 1.5 ms` callback, `0` tahsis | Çapraz platform deterministik gürültü bastırma ve sıfır ses çıtırtısı (*xrun*) |

## 2. Adım Adım Deterministik Uygulama Protokolü

### Adım 1: Android Cihaz Doğrulaması, Çevrimdışı Kuyruk ve `< 42°C` Termal Bekçi
1. `android_device_hub` MCP, `android` CLI ve `adb devices -l` ile hedef AVD veya fiziksel saha cihazını bağla; arayüz değişikliklerinden sonra `android layout` ve ekran önizlemesiyle düzeni doğrula.
2. Tüm saha veri girişlerini ve medya yükleme görevlerini önce yerel SQLite (`WAL` modu) tabanlı kalıcı kuyruğa yaz; ağ kesintilerinde üstel geri çekilmeli (*exponential backoff*) `WorkManager` ile idempotent eşitle.
3. Sisteme zorunlu üç kademeli **Termal ve Pil Koruma Politikası** bağla:
   - **Normal (`< 38.0°C`):** Tam yakalama profili (`1080p30` veya `720p60` donanım enkoder) aktif.
   - **Kısma (`38.0°C – 41.9°C`):** Video akışını `540p15` seviyesine çek, ekran parlaklık/önizleme efektlerini azalt ve arka plan toplu `FFmpeg` işlerini duraklat.
   - **Kesici (`>= 42.0°C`):** Donanımı ve batarya sağlığını korumak için video kodlamayı durdur; yalnızca düşük bit hızlı `Opus` ses ve kritik saha konum/durum telemetrisini sürdür.

### Adım 2: `WebRTC`, `LiveKit` SFU ve `coturn` ile CGNAT Geçişi
1. İstemciye asla kalıcı API sırrı gömme; sunucudan oda ve rol bazlı kısa ömürlü (`<= 15 dk` TTL) `LiveKit` erişim jetonu ile HMAC-SHA1 tabanlı geçici `coturn` kimlik bilgisi üret.
2. Hücresel simetrik NAT ve yalnızca 443 portu açık kurumsal ağlar için ICE sunucu listesine hem `stun:` hem de `turn:` (UDP) ve `turns:` (TLS 443) uçlarını ekle.
3. Video yayında `Simulcast` (3 katman) ve `Dynacast` (izlenmeyen katmanı uyutma) aç; ses kanalında `Opus` (`48 kHz`, `20 ms` çerçeve, konuşmada `24-32 kbps` + `inband FEC` + `DTX`) kullan.
4. Wi-Fi ile 4G/5G hücresel ağ arasındaki geçişlerde oturumu kapatmadan otomatik `ICE Restart` çalıştır.

### Adım 3: Kilit-Ücretsiz Ses DSP Boru Hattı (`cpal` + `RNNoise`)
1. Ses donanım akışını `48000 Hz` örnek hızında ve `480` örnek (`10 ms`, `RNNoise` doğal penceresi) katlarında yapılandır.
2. Gerçek zamanlı ses geri çağrısı (*audio callback*) içinde `Vec::push`, `Box::new`, `Mutex::lock`, sistem çağrısı ve log yazımı kesinlikle kullanma; veriyi önceden tahsisli kilit-ücretsiz SPSC halka tampona (`rtrb`) kopyala.
3. DSP işleme sırasını sabitle: `80 Hz Yüksek Geçiren Filtre -> Akustik Yankı Engelleme (AEC) -> RNNoise Gürültü Bastırma -> Otomatik Kazanç ve -1.0 dBTP Limiter`.
4. Ağdan gelen paketlerde adaptif *jitter buffer* kullan; kısa paket kayıplarını Opus PLC/FEC ile gizle, tampon şiştiğinde sessizlik aralıklarında hızlandırılmış okuma ile gecikmeyi erit.

### Adım 4: `FFmpeg` Çapraz Platform Medya Normalizasyonu
Saha kameralarından gelen değişken kare hızlı (VFR), döndürme bayraklı ve dengesiz sesli dosyaları dağıtmadan önce tek komutta normalize et:
- Sabit kare hızı (CFR), `H.264` veya `AV1` donanım/hızlı profil, evrensel `yuv420p` piksel formatı ve akış uyumlu `-movflags +faststart`.
- EBU R128 ses yüksekliği normalizasyonu (`loudnorm=I=-16:TP=-1.5:LRA=11`) ve `48 kHz` örnek hızı.

## 3. Hata Ayıklama ve Saha Arıza Kurtarma Protokolü
- **Ses Çıtırtısı / Kesilmesi (`xrun`):** Callback süresini ölç; kilit veya bellek tahsisi varsa SPSC halka tampon dışına taşı, tampon boyutunu `10 ms` -> `20 ms` adımına çıkar.
- **Hücresel Ağda Siyah Ekran / Bağlantı Hatası:** WebRTC `iceCandidatePair` istatistiklerini incele; `relay` adayı oluşmuyorsa `coturn` TLS 443 sertifikasını ve UDP relay port aralığını doğrula.
- **Arka Planda Servis Öldürülmesi:** Android 14+ uygun `foregroundServiceType` (`microphone`, `camera`, `mediaProjection`, `dataSync`) bildiriminin ve bildirim kanalının eksiksiz olduğunu kontrol et.

### Referans Kilit-Ücretsiz Ses Geri Çağrısı İskeleti (Rust `cpal`)
```rust
// Gerçek zamanlı ses callback içinde: SIFIR alloc, SIFIR Mutex, SIFIR I/O
let mut producer = spsc_ring_buffer_producer;
let audio_callback = move |data: &[f32], _: &cpal::InputCallbackInfo| {
    let available = producer.slots();
    let count = data.len().min(available);
    if let Ok(mut chunk) = producer.write_chunk_uninit(count) {
        chunk.fill_from_iter(data[..count].iter().copied());
    }
};
```

## 4. Deterministik Doğrulama Komutları
```powershell
# 1. Bağlı Android cihaz/emülatör, pil seviyesi ve batarya sıcaklığı kontrolü
if (Get-Command adb -ErrorAction SilentlyContinue) {
  adb devices -l
  adb shell dumpsys battery
}

# 2. FFmpeg deterministik normalizasyon ve ffprobe akış bütünlüğü testi
ffmpeg -v error -f lavfi -i testsrc=duration=2:size=1280x720:rate=30 -f lavfi -i sine=frequency=440:duration=2 -c:v libx264 -pix_fmt yuv420p -movflags +faststart -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -ar 48000 "$env:TEMP\linix_sw32_verify.mp4" -y
ffprobe -v error -show_entries stream=codec_name,pix_fmt,sample_rate,width,height "$env:TEMP\linix_sw32_verify.mp4"

# 3. Android Gradle veya Rust DSP çekirdeği birim testleri
if (Test-Path "gradlew.bat") { .\gradlew.bat testDebugUnitTest lintDebug }
if (Test-Path "Cargo.toml") { cargo clippy --workspace -- -D warnings ; cargo test --workspace }
```

## 5. Teslim Öncesi Kalite Kontrol Listesi
- [ ] Ses geri çağrısı (*callback*) kod yolunda sıfır heap tahsisi ve sıfır `Mutex` kilidi olduğu doğrulandı mı?
- [ ] Batarya sıcaklığı `38°C` ve `42°C` eşiklerini geçtiğinde kademeli kısma ve acil kesici devreye giriyor mu?
- [ ] Yalnızca TCP/TLS 443 açık CGNAT simülasyonunda `turns:` üzerinden ses/video akışı kurulabiliyor mu?
- [ ] Bluetooth/kablolu kulaklık tak-çıkar (*audio route change*) ve ekran döndürmede medya oturumu kopmadan sürüyor mu?
- [ ] Üretilen tüm medya çıktıları `ffprobe` ile `yuv420p`, `+faststart` ve `-16 LUFS` uyumu açısından doğrulandı mı?
