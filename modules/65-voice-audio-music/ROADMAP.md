# CR-65: Sesli Ajan, Konuşma Sentezi, DSP Mastering ve Müzik Üretimi — Mühendislik Yol Haritası

Bu belge; `v1beta` Gemini Live Interactions API (`gemini-live-1` ve `gemini-live-duplex-1`) tabanlı gerçek zamanlı sesli ajanlardan `Faster-Whisper` ve `gemini-transcribe-live-1` konuşma tanıma sistemlerine, `F5-TTS` ses sentezinden UI mikro-sesleri, `Strudel`/`SuperCollider`/`lyria-4` müzik üretimi ve `SoX` + `FFmpeg` `EBU R128` mastering mühendisliğine uzanan `L2` yol haritasıdır.

---

## 1. Uçtan Uca Ses, Konuşma ve Müzik Mühendisliği Yaşam Döngüsü Aşamaları

1. **Faz 1 — Akustik Bütçe, Kanal Sözleşmesi ve Gizlilik Kilidi:**
   - Hedef kullanım senaryosuna göre örnekleme hızı (`16 kHz` ASR, `24/48 kHz` oynatma/yayın), bit derinliği (`16-bit` akış, `24-bit` master), gecikme tavanı ve ses klonlama/kayıt rıza kuralları sabitlenir.
2. **Faz 2 — Gerçek Zamanlı Çift Yönlü Sesli Ajan (`v1beta` WebRTC / WebSocket):**
   - Arka uçta `interactions.create(store=False)` ile oturum açılır ve kısa ömürlü etkileşim jetonu (`auth_tokens/...`) istemciye verilir.
   - Dönüşümlü ajanlarda `gemini-live-1`, eşzamanlı doğal konuşmada `gemini-live-duplex-1` bağlanarak AEC, VAD ve anlık *barge-in* oynatma kesmesi devreye alınır.
3. **Faz 3 — Yüksek Doğruluklu ASR ve Kelime-Zamanlamalı Transkripsiyon:**
   - Kayıtlı medyada `Faster-Whisper` (`Silero VAD` + `word_timestamps`), canlı akışlarda `gemini-transcribe-live-1` (`custom_vocabulary`) çalıştırılarak kelime düzeyinde zaman damgalı JSON/VTT üretilir.
4. **Faz 4 — Doğal TTS, UI Mikro-Sesleri ve Prosedürel Oyun SFX:**
   - Anlatım katmanı `F5-TTS` veya hazır bulut sesleriyle sentezlenir; arayüz etkileşim sesleri ve oyun SFX varlıkları sıfır-geçiş zarflı DSP betikleriyle oluşturulur.
5. **Faz 5 — Algoritmik ve Üretken Müzik Kompozisyonu (`Strudel` / `SuperCollider` / `lyria-4`):**
   - Uyarlanabilir/döngüsel ses katmanları `Strudel` ve `SuperCollider` kodu olarak yazılır; sinematik parçalar `lyria-4` ile üretilip tempo ve döngü sınırlarına oturtulur.
6. **Faz 6 — İki Geçişli `EBU R128` DSP Mastering ve Akustik Kalite Kapısı:**
   - `SoX` ve `FFmpeg` üzerinde DC temizliği, yüksek geçiren filtreleme, konuşma-müzik yan zincir (*sidechain ducking*) dengesi ve iki geçişli `-14`/`-16 LUFS` + `-1.0 dBTP` normalizasyonu tamamlanır.

---

## 2. Gerçek Zamanlı Sesli Ajan ve DSP Mastering Mimari Diyagramı

```mermaid
flowchart LR
    MIC["Mikrofon / Saha Girişi (AEC + RNNoise + VAD)"] --> WEBRTC["Live Interactions v1beta (WebRTC + Geçici auth_tokens)"]
    WEBRTC --> LIVE["Sesli Ajan Motoru (gemini-live-1 / gemini-live-duplex-1)"]
    MIC --> ASR["ASR ve Kelime Zamanlama (Faster-Whisper / gemini-transcribe-live-1)"]
    ASR --> SUB["Kelime Zamanlamalı JSON / VTT (CR-63 Video Köprüsü)"]
    TTS["Konuşma Sentezi (F5-TTS / Hazır Bulut Sesleri)"] --> MIX["Çok Kanallı DSP Miks ve Sidechain Ducking"]
    MUSIC["Müzik ve SFX (Strudel / SuperCollider / lyria-4 / SoX UI SFX)"] --> MIX
    LIVE --> PLAY["Düşük Gecikmeli Oynatma ve Anlık Barge-In Kesici"]
    MIX --> MASTER["SoX + FFmpeg İki Geçişli EBU R128 Mastering (-14/-16 LUFS, -1.0 dBTP)"]
```

### Ses Modelleri, Protokoller ve Teslim Hedefleri Matrisi

| İşitsel Katman | Seçilen Motor / Model | Taşıma / Format | Kritik Yapılandırma Kuralı | Hedef Performans / Seviye |
| :--- | :--- | :--- | :--- | :--- |
| **Dönüşümlü Sesli Ajan** | `gemini-live-1` | `v1beta` WebRTC / WS | `store=False`, geçici `auth_tokens/...`, `mode="immediate"` | `< 350 ms` ilk ses tepkisi |
| **Tam Çift Yönlü Ajan** | `gemini-live-duplex-1` | Yalnızca Live Interactions `v1beta` | `store=False`, `60 sn` boşta kalma sınırı, açık kullanıcı bildirimi | Eşzamanlı doğal geri-kanal |
| **Canlı / Toplu ASR** | `gemini-transcribe-live-1` / `Faster-Whisper` | `16 kHz` PCM16 / WAV -> JSON | `word_timestamps=True`, `Silero/Hybrid VAD`, `custom_vocabulary` | Kelime kayması `< ±40 ms` |
| **UI Mikro-Ses / SFX** | `SoX` / `SuperCollider` | `48 kHz` WAV / `.ogg` (`Opus`) | Sıfır-geçiş `5 ms` fade-in/out, sıfır DC kayması | Süre `25–120 ms`, `-18 dBFS` tepe |
| **Yayın / Podcast Master** | `SoX` + `FFmpeg` (`loudnorm`) | `48 kHz` `24-bit` WAV / `AAC`/`Opus` | İki geçişli `linear=true` `EBU R128` normalizasyon | Konuşma `-16 LUFS`, Müzik `-14 LUFS`, `<= -1.0 dBTP` |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **Konuşma Tanıma (ASR)** | `Faster-Whisper` (`CTranslate2`), `WhisperX` | `gemini-transcribe-live-1`, Deepgram Nova | Çevrimdışı toplu kelime zamanlamada yerel `Faster-Whisper`; düşük gecikmeli canlı akışta `gemini-transcribe-live-1` seçilir. |
| **Gerçek Zamanlı Sesli Ajan** | `LiveKit Agents` + Yerel STT/LLM/TTS | Gemini Live Interactions (`gemini-live-1` / `duplex-1`) | Doğal tonlama, düşük gecikmeli WebRTC ve tam çift yönlü *barge-in* gerektiğinde `v1beta` Live Interactions birincildir. |
| **Konuşma Sentezi (TTS)** | `F5-TTS`, `Kokoro`, `Piper` | Gemini Live / Cloud TTS, ElevenLabs | Çevrimdışı/yerel anlatımda `F5-TTS` veya ultra hızlı `Piper`; çok dilli canlı etkileşimde Gemini hazır sesleri kullanılır. |
| **Algoritmik ve Üretken Müzik** | `Strudel` (TidalCycles), `SuperCollider`, `Csound` | `lyria-4`, Ableton Live, FMOD / Wwise | Deterministik kodlanabilir döngülerde `Strudel`/`SuperCollider`; zengin enstrümantal klip üretiminde `lyria-4` kullanılır. |
| **DSP ve Mastering Zinciri** | `FFmpeg` (`ebur128`/`loudnorm`), `SoX`, `Ardour` | iZotope Ozone, FabFilter Pro-L2, Adobe Audition | CI boru hattında `%100` tekrarlanabilir iki geçişli LUFS/dBTP uyumluluğu için `SoX` + `FFmpeg` standarttır. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Gecikme, Doğruluk ve Mastering Kısıtları
- **Sesli Ajan Etkileşim Bütçesi:** Kullanıcı konuşmaya başladığında (*barge-in*) ajan ses çıkışını `< 200 ms` içinde kesmeli; ağ üzerinden uçtan uca ses-ses yanıt gecikmesi `P95 < 500 ms` altında tutulmalıdır.
- **EBU R128 Ses Yüksekliği ve Tavanı:** Konuşma/podcast çıktıları `-16.0 LUFS` (`±0.5 LU`), müzik ve video yayın miksleri `-14.0 LUFS` (`±0.5 LU`) entegre ses yüksekliğinde olmalı; hiçbir örnekte gerçek tepe değeri `-1.0 dBTP` sınırını aşmamalıdır.
- **Gürültü Tabanı ve Konuşma-Müzik Ayrımı:** Arka plan fon müziği aktif konuşma sırasında yan zincirle (*sidechain ducking*) konuşma seviyesinin en az `12–16 dB` altına çekilmeli; sessiz bölümlerde taban gürültüsü `<= -60 dBFS` olmalıdır.
- **Altyazı Senkron Bütçesi:** Kelime-zamanlamalı JSON altyazı başlangıç/bitiş noktaları gerçek ses zarfından `±40 ms`'den fazla sapmamalıdır.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **AUD-G0** | `v1beta` Güvenlik ve Jeton Kapısı | Live ajan arka uç ve istemci kodu | İstemcide API anahtarı yok; `auth_tokens/...`, `v1beta` ve `store=False` doğrulandı. |
| **AUD-G1** | Eko, VAD ve Barge-In Kapısı | Canlı WebRTC/WS ses oturumu | Kendi sesini geri dinleme (eko döngüsü) `0`; araya girmede tampon `< 200 ms` sustu. |
| **AUD-G2** | Kelime-Zamanlama ve SFX Kapısı | ASR JSON çıktısı ve UI/SFX WAV seti | Zaman damgaları monotonik ve tam; SFX baş/sonlarında sıfır-geçiş zarfı var. |
| **AUD-G3** | `EBU R128` Mastering Kapısı | Nihai miks ve yayın ses dosyası | `FFmpeg` `loudnorm` ölçümü hedef LUFS (`±0.5`) ve `TP <= -1.0 dBTP` olarak geçti. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Tarayıcıya Ham `GEMINI_API_KEY` Göndermek veya `v1` Varsayılanında Çağrı Yapmak:**
  - *Sistem Etkisi:* İstemci paketine gömülen anahtar anında çalınır; SDK `>= 3.0` varsayılan `v1` uç noktasına gittiğinde Live Interactions ve `auth_tokens` çağrıları `404` ile çöker.
  - *Önlem:* Sunucuda `api_version="v1beta"` sabitleyip etkileşim kapsamlı geçici `auth_token` üret.
- **Hoparlör Ekosunu Mikrofona Geri Beslemek (AEC Eksikliği):**
  - *Akustik Etki:* Ajan kendi ürettiği sesi kullanıcı konuşması sanarak kendi sözünü keser ve sonsuz geri besleme döngüsüne girer.
  - *Önlem:* WebRTC `getUserMedia` katmanında donanım/tarayıcı `echoCancellation` özelliğini zorunlu aç ve kulaklıksız saha testini doğrula.
- **Tek Geçişli Kaba Tepe Normalizasyonu (`-0.0 dBFS` Peak Normalize):**
  - *Akustik Etki:* Yalnızca en yüksek tek tepeye göre ses yükseltmek bölümler arasında rahatsız edici ses şiddeti sıçramalarına ve AAC/Opus kodlayıcılarda örnekler-arası kırpılmaya (*intersample clipping*) yol açar.
  - *Önlem:* Daima iki geçişli `EBU R128` (`loudnorm`, `-1.0 dBTP` tavan) uygula.
- **Kapatılmış `lyria-realtime-exp` Modeline Bağımlılık:**
  - *Sistem Etkisi:* Kullanımdan kaldırılmış deneysel akış uç noktalarını kodlamak üretimde doğrudan hata verir.
  - *Önlem:* Bulut müzik üretiminde güncel `lyria-4`, gerçek zamanlı kodlanmış döngülerde `Strudel` veya `SuperCollider` kullan.

---

## 6. Ses, Konuşma ve Mastering Teslim (Sign-Off) Dizin Yapısı

```text
release/audio-studio-v1/
├── live_agent/                       # v1beta gecici token sunucusu ve WebRTC barge-in istemcisi
├── transcripts/                      # Faster-Whisper kelime-zamanlamali .json ve .vtt dosyalari
├── sfx_ui/                           # 48kHz sifir-gecis zarfli arayuz mikro-sesleri ve oyun SFX
├── music_code/                       # Surumlenmis Strudel (.mjs) ve SuperCollider (.scd) kaynaklari
├── masters/                          # 48kHz 24-bit WAV ve dagitim Opus/AAC master dosyalari
└── reports/loudness_ebur128.json     # FFmpeg iki gecisli LUFS ve True Peak dogrulama raporu
```
