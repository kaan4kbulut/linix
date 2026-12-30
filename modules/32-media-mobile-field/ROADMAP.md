# `SW-32` — Mobil Saha Sistemleri ve Gerçek Zamanlı Medya Yol Haritası (`L2`)

Bu belge; kesintili hücresel ağlar, operatör CGNAT kısıtları, yüksek ortam sıcaklığı ve dar pil bütçesi altında çalışan Android/iOS saha uygulamaları, Termux uç düğümleri, düşük gecikmeli ses DSP motorları ve `WebRTC`/`LiveKit`/`FFmpeg` medya boru hatları için uçtan uca mühendislik referans el kitabıdır.

---

## 1. Uçtan Uca Mobil Saha ve Gerçek Zamanlı Medya Yaşam Döngüsü

### 1.1 Saha Kısıtları, Pil ve `< 42°C` Termal Bütçe Sözleşmesi
- **Girdi:** Saha görev süresi, ortam sıcaklığı, hücresel kapsama profili ve hedef cihaz donanımı.
- **Mekanizma:** Kamera, ekran, GPS, CPU/NPU ve radyo modeminin toplam güç zarfını modelleme; batarya sıcaklığını `< 42.0°C` altında tutan üç kademeli (`< 38°C` tam, `38-41.9°C` kısma, `>= 42°C` acil kesici) termal kontrol döngüsünü kod öncesi kilitleme.
- **Çıktı:** Cihazı aşırı ısıtmayan ve işletim sistemi tarafından arka planda öldürülmeyen çalışma sözleşmesi.

### 1.2 Mobil İstemci ve Termux Saha Uç Mimarisi
- **Girdi:** Donanım erişim derinliği (kamera, ses, BLE, USB seri) ve çapraz platform paylaşım oranı.
- **Mekanizma:** Düşük gecikmeli donanım entegrasyonunda `Kotlin` + `Jetpack Compose` ve `SwiftUI` + paylaşılan Rust (`UniFFI`) çekirdeği; form ağırlıklı akışlarda `Flutter` / `React Native`; saha ağ geçidi gereken noktalarda `Termux` + şifreli mesh üzerinde çalışan hafif Rust uç servisi.
- **Çıktı:** Süreç ölümüne (*process death*) dayanıklı mobil uygulama ve uç düğüm topolojisi.

### 1.3 Çevrimdışı-Öncelikli (*Offline-First*) Saha Senkronizasyonu
- **Girdi:** Ağ yokken toplanan saha gözlemleri, fotoğraflar, ses kayıtları ve sensör telemetrisi.
- **Mekanizma:** Tüm yazma işlemlerinin önce yerel SQLite (`WAL` modu) tabanlı kalıcı kuyruğa atomik kaydedilmesi; ağ yakalandığında parça-parça devam ettirilebilir (*resumable chunked upload*) aktarım ve idempotent sunucu birleştirmesi.
- **Çıktı:** Tünel, kırsal saha ve uçak modu geçişlerinde `%0` veri kaybı.

### 1.4 Kilit-Ücretsiz Ses DSP Boru Hattı (`cpal` + `RNNoise`)
- **Girdi:** `48 kHz` ham mikrofon sinyali ve gürültülü saha ortamı (rüzgar, motor, yankı).
- **Mekanizma:** Ses donanım geri çağrısından (*audio callback*) kilit-ücretsiz SPSC halka tamponla (`rtrb`) DSP iş parçacığına sıfır-tahsisli aktarım; `80 Hz` yüksek geçiren filtre, yankı engelleme (`AEC`), `RNNoise` sinirsel gürültü bastırma ve `-1.0 dBTP` tepe sınırlayıcı.
- **Çıktı:** Ses çıtırtısı (*xrun*) üretmeyen berrak, düşük gecikmeli konuşma akışı.

### 1.5 CGNAT Geçişi ve `WebRTC` / `LiveKit` SFU Yönlendirme
- **Girdi:** Eşzamanlı saha katılımcıları, değişken 4G/5G bant genişliği ve simetrik NAT engelleri.
- **Mekanizma:** Kısa ömürlü HMAC kimlikli `coturn` (`UDP 3478` + `TLS 443`) ile `%100` NAT geçişi; `LiveKit` SFU üzerinde `Simulcast`/`SVC` katman seçimi, `Opus` ileri hata düzeltme (`FEC` + `DTX`), donanım `H.264`/`HEVC`/`AV1` kodlama ve kesintisiz `ICE Restart`.
- **Çıktı:** Ağ dalgalanmalarında kopmayan, `< 120 ms` etkileşimli ses/video oturumu.

### 1.6 `FFmpeg` Medya Normalizasyonu ve Saha Telemetrisi
- **Girdi:** Farklı cihaz kameralarından ve SFU kayıtlarından gelen ham medya dosyaları.
- **Mekanizma:** `FFmpeg` filtre boru hattıyla sabit kare hızı (CFR), evrensel `yuv420p` renk uzayı, `-movflags +faststart` ve EBU R128 (`-16 LUFS`) ses yüksekliği standardizasyonu; `ffprobe` ile otomatik akış doğrulaması.
- **Çıktı:** Her tarayıcı ve mobil oynatıcıda anında başlayan standart medya varlığı.

---

## 2. Gerçek Zamanlı Medya ve Saha Senkronizasyon Mimarisi

```mermaid
flowchart LR
    SENSOR["Mikrofon (48 kHz) ve Kamera Donanım Yüzeyi"] --> RING["Kilit-Ücretsiz SPSC Halka Tampon (Sıfır Heap Tahsisi)"]
    RING --> DSP["Ses DSP Zinciri (HPF -> AEC -> RNNoise -> -1.0 dBTP Limiter)"]
    DSP --> ENCODE["Donanım Kodek Katmanı (Opus FEC + H.264 / AV1 Simulcast)"]
    THERM["Termal Bekçi (<38C Tam | 38-41.9C Kısma | >=42C Kesici)"] -.->|"Çözünürlük ve FPS Kontrolü"| ENCODE
    OFFLINE["Yerel SQLite WAL Saha Kuyruğu (Çevrimdışı-Öncelikli)"] --> SYNC["Üstel Geri Çekilmeli Parçalı Senkronizasyon"]
    ENCODE --> ICE["WebRTC ICE + coturn STUN/TURN (UDP ve TLS 443 CGNAT)"]
    ICE --> SFU["LiveKit SFU (Dynacast, SVC ve Adaptif Jitter Yönlendirme)"]
    SFU --> CLIENTS["Saha ve Merkez Alıcıları (<= 120 ms Etkileşimli Ses)"]
    SFU --> FFMPEG["FFmpeg Normalizasyon (CFR, yuv420p, +faststart, -16 LUFS)"]
```

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Alt Disiplin | Açık Kaynak Şampiyonu (`ADOPT`) | Ticari / Kapalı Endüstri Standardı | Mühendislik Takas ve Seçim Kuralı |
| :--- | :--- | :--- | :--- |
| **Android ve Çapraz Mobil** | `Jetpack Compose` (Kotlin), `Flutter`, `React Native` | iOS `SwiftUI`, özel ticari saha MDM kabukları | Donanım kamera/ses/BLE derinliğinde yerel `Compose`+`SwiftUI`; hızlı çift platform form arayüzünde `Flutter`. |
| **Saha Uç Düğümü (Edge)** | `Termux` + Rust ikilisi + `Tailscale` / `iroh` | Özel endüstriyel LTE/5G IoT ağ geçitleri | Standart Android cihazı batarya yedekli, şifreli yerel saha sunucusuna dönüştürür. |
| **WebRTC SFU Sunucusu** | `LiveKit` (Go + Rust/Kotlin/Swift SDK), `mediasoup` | Agora, Twilio Video, Daily, Zoom SDK | Kendi altyapında sıfır dakika başı maliyet ve tam veri egemenliği için `LiveKit` varsayılandır. |
| **NAT / Güvenlik Duvarı** | `coturn` (STUN / TURN UDP + TLS 443) | Cloudflare Calls TURN, Twilio NTS | Kısa ömürlü HMAC sırrıyla kendi uç düğümlerinde CGNAT ve kurumsal vekil engellerini çözer. |
| **Ses DSP ve Gürültü Silme** | `cpal` + `rtrb` + `RNNoise` + WebRTC APM (AEC3) | Krisp SDK, Dolby.io, Audiokinetic Wwise | `RNNoise` GPU tüketmeden mikro-saniye gecikmeyle çalışır ve `< 42°C` mobil termal sınırı korur. |
| **Medya Transcode / Analiz** | `FFmpeg` + `ffprobe` (`libx264`, `SVT-AV1`, `libopus`) | AWS Elemental MediaConvert, Bitmovin | Donanım hızlandırma (`MediaCodec`/`NVENC`/`VAAPI`) ve deterministik filtreleme ile evrensel standarttır. |
| **Mobil Cihaz Muayenesi** | `android` CLI + `adb` + `android_device_hub` MCP | Ticari bulut cihaz çiftlikleri (BrowserStack App Live) | Yerel AVD ve USB/kablosuz fiziksel cihazda doğrudan düzen ağacı, pil ve termal telemetri verir. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları (Gate)

### 4.1 Sayısal Saha, Termal ve Medya Bütçeleri

| Metrik / Kısıt | Hedef Bütçe | Kırmızı Çizgi (`[P0]` Bloklayıcı) | Ölçüm Yöntemi |
| :--- | :--- | :--- | :--- |
| **Batarya / Gövde Sıcaklığı** | `< 38.0°C` sürekli çalışma | `>= 42.0°C` (batarya bozulması ve OS kesmesi) | `adb shell dumpsys battery` / termal dinleyici |
| **Ses Callback Çalışma Süresi** | `<= 1.5 ms` (`10 ms` çerçeve başına) | `> 5.0 ms` veya tek bir dinamik tahsis / `Mutex` | Gerçek zamanlı callback profili ve `xrun = 0` |
| **Uçtan Uca Ses Gecikmesi** | `<= 120 ms` (yakalama -> oynatma) | `> 250 ms` diyalog bozucu gecikme | Akustik loopback darbe testi + WebRTC `getStats` |
| **CGNAT ICE Bağlantı Kurulumu** | `<= 800 ms` (UDP), `<= 1500 ms` (TURN/TLS 443) | `> 3000 ms` veya simetrik NAT altında kopma | Yalnızca TCP/443 açık kısıtlı ağ testi |
| **Boşta Arka Plan Pil Tüketimi** | `<= %1.5 / saat` | `> %4.0 / saat` kontrolsüz wake-lock / GPS sızıntısı | `dumpsys batterystats` uzun süreli izi |
| **Ses Yüksekliği (EBU R128)** | `-16.0 LUFS` (±1.0 LU), Tepe `<= -1.5 dBTP` | `0 dBFS` kırpılma veya normalize edilmemiş ses | `ffmpeg -af ebur128` ve `ffprobe` raporu |

### 4.2 Zorunlu Geçiş Kapıları (Gate Matrisi)

| Kapı Kodu | Tetikleyici Aşama | Zorunlu Kanıt / Doğrulama Komutu | Bloklama Kriteri (`[P0]`) |
| :--- | :--- | :--- | :--- |
| **`G1-ThermalGuard`** | Mobil servis tasarımı | `38°C` kısma ve `42°C` kesici durum makinesi testi | Termal geri bildirimi olmayan sürekli kamera/wake-lock |
| **`G2-LockFreeDSP`** | Ses motoru derlemesi | `cargo test` + callback tahsis/kilit kod denetimi | Ses geri çağrısında `Mutex`, `alloc` veya G/Ç çağrısı |
| **`G3-TurnTraversal`** | Ağ entegrasyonu | Geçici HMAC jetonlu `turns:` 443 bağlantı testi | Sabit gömülü TURN parolası veya TURN yedeksiz WebRTC |
| **`G4-MediaProbe`** | Medya çıktı üretimi | `ffprobe` akış, `yuv420p`, `+faststart` ve LUFS testi | VFR ses kayması, bozuk kapsayıcı veya uyumsuz renk uzayı |

---

## 5. Gerçek Zamanlı Ses Gecikme ve Jitter Tamponu Matematiği

Uçtan uca etkileşimli ses bütçesi, zincirdeki her halkada deterministik üst sınırla kontrol edilir:

$$L_{\text{toplam}} = L_{\text{yakalama}} + L_{\text{DSP}} + L_{\text{kodek}} + \frac{\text{RTT}}{2} + L_{\text{jitter\_tamponu}} + L_{\text{oynatma}} \le 120\text{ ms}$$

- **Çerçeve Kuantumu:** `48 kHz` örnek hızında `10 ms` (`480` örnek) yakalama/RNNoise adımı ve `20 ms` (`960` örnek) Opus paketleme toplam algoritmik gecikmeyi `~25-30 ms` bandında tutar.
- **Adaptif Jitter Tamponu:** Hedef tampon derinliği paket varış sapmasının hareketli persentiline ($J_{p95}$) göre ayarlanır; anlık paket kaybında yeniden iletim (`TCP` tarzı bekleme) yerine Opus paket içi `FEC` ve paket kaybı gizleme (`PLC`) kullanılarak gecikme tavanı korunur.

---

## 6. Kaçınılması Gereken Anti-Desenler

1. **Ses Callback İş Parçacığında Kilit ve Tahsis:** *Belirti:* Ses akışında periyodik çıtırtı ve kopmalar (*dropouts*). *Kök Neden:* Callback içinde `Mutex::lock` veya `Vec` büyütme nedeniyle öncelik tersinmesi. *Çözüm:* Önceden tahsisli kilit-ücretsiz SPSC halka tampon kullan.
2. **Çok Katılımcılı Odada P2P Tam Örgü (Mesh) Kurmak:** *Belirti:* 4+ kişilik görüşmede telefonun birkaç dakikada `42°C` üstüne çıkıp bağlantının çökmesi. *Çözüm:* `N > 2` için her zaman `LiveKit` SFU + `Simulcast` kullan.
3. **CGNAT Gerçeğini Yok Sayan Salt-STUN Kurulumu:** *Belirti:* Ev Wi-Fi ağında çalışıp 4G/5G sahada bağlanamayan medya. *Çözüm:* Kısa ömürlü HMAC kimlikli `coturn` (`UDP` + `TLS 443`) yedeğini zorunlu kıl.
4. **Süresiz Wake-Lock ve Termal Körlük:** *Belirti:* Ekran kapalıyken hızla tükenen pil ve işletim sisteminin süreci zorla öldürmesi. *Çözüm:* `WorkManager` toplu eşitlemesi ve `38°C / 42°C` termal kısma eğrisi uygula.
5. **Normalize Edilmemiş Ham Kamera Medyası Dağıtmak:** *Belirti:* Web/iOS oynatıcılarda açılmayan, yan dönmüş veya sesi patlayan videolar. *Çözüm:* `FFmpeg` ile CFR, `yuv420p`, `+faststart` ve `-16 LUFS` normalizasyonundan geçir.
6. **Mobil İkiliye Sabit SFU/TURN Sırrı Gömmek:** *Belirti:* APK tersine mühendislikle açıldığında sızan sunucu anahtarları. *Çözüm:* Yalnızca kimlik doğrulamalı arka uçtan üretilen kısa süreli (*ephemeral*) jeton kullan.
7. **Ağ Değişiminde Oturumu Yıkıp Yeniden Kurmak:** *Belirti:* Saha personeli binadan çıkıp Wi-Fi'dan hücresel ağa geçince çağrının düşmesi. *Çözüm:* Yerel kuyruk + kesintisiz `ICE Restart` akışı uygula.

---

## 7. Ölçek Kademelerine Göre Mimari Evrim ve Modüller Arası Sözleşme

### 7.1 Ölçek Profilleri (`Nano` -> `Growth` -> `Hyperscale`)
| Ölçek Profili | Mobil & Saha Uç Kurulumu | Gerçek Zamanlı Medya Topolojisi | Medya Arşiv ve Gözlem Katmanı |
| :--- | :--- | :--- | :--- |
| **`nano`** | Tek Android saha cihazı + `Termux` uç düğümü + yerel SQLite WAL | 1:1 WebRTC + tek düğüm `LiveKit` + `coturn` (Tailscale/VPS) | Yerel/sunucu `FFmpeg` toplu normalizasyon betiği |
| **`growth`** | `Jetpack Compose`/`SwiftUI` + paylaşılan Rust `UniFFI` DSP çekirdeği | Küme `LiveKit` SFU + Simulcast/Dynacast + çoklu `coturn` rölesi | İş kuyruğu güdümlü donanım hızlandırmalı `FFmpeg` çalışanları |
| **`hyperscale`** | Küresel çevrimdışı-öncelikli saha filosu + CRDT delta senkronizasyonu | Çok bölgeli basamaklı (*cascaded*) Anycast SFU + donanım `AV1` SVC | Dağıtık medya boru hattı + canlı QoE (`MOS`, RTT, termal) telemetrisi |

### 7.2 Komşu Modüllerle Arayüz Sınırları
- **`00-core-orchestrator` (`CORE-00`):** Mobil istemci, saha uç düğümü ve merkez sunucu arasındaki çevrimdışı senkronizasyon ve medya oturum protokolleri `CORE-00` sözleşmesiyle kilitlenir.
- **`30-dist-software-data` (`SW-30`):** Yerel SQLite `WAL` kuyruğu ile sunucu `PostgreSQL`/nesne deposu arasındaki idempotent yükleme anahtarları, parça (*chunk*) durumları ve CRDT birleştirme kuralları `SW-30` ile paylaşılır.
- **`50-cloud-sre-netops` (`INF-50`):** `LiveKit` SFU ve `coturn` rölelerinin UDP port aralıkları, TLS 443 sertifika otomasyonu, Anycast yönlendirmesi ve `Tailscale`/`WireGuard` saha mesh erişimi `INF-50` üzerinde işletilir.
- **`11-hw-embedded-ecad` (`HW-11`):** Saha telefonuna BLE, USB-C seri veya Wi-Fi Direct üzerinden bağlanan harici sensör ve mikrodenetleyici kartlarının ikili çerçeve protokolü `HW-11` ile ortak tanımlanır.
