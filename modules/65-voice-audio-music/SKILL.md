---
name: linix-65-voice-audio-music
description: "Gemini Live v1beta (gemini-live-1 / duplex-1) sesli ajan kurulumu, Faster-Whisper kelime zamanlama, F5-TTS/SFX/Strudel/lyria-4 üretimi ve SoX/FFmpeg EBU R128 mastering kılavuzu."
---

# Operasyonel Beceri: Sesli Ajan, Konuşma Sentezi, DSP Mastering ve Müzik Üretimi (CR-65)

Bu beceri; düşük gecikmeli çift yönlü sesli ajanlardan (`gemini-live-1`, `gemini-live-duplex-1`), kelime-zamanlamalı ASR (`Faster-Whisper`, `gemini-transcribe-live-1`), doğal TTS (`F5-TTS`), UI mikro-sesleri, algoritmik/üretken müzik (`Strudel`, `SuperCollider`, `lyria-4`) ve `SoX`/`FFmpeg` `EBU R128` mastering boru hattına kadar deterministik uygulama adımlarını içerir.

## Adım 1: Gerçek Zamanlı Sesli Ajan (`v1beta` Live Interactions + Geçici Token + Barge-In)

1. **Model Seçimi:** Çok dilli dönüşümlü sesli asistan ve araç çağırma için `gemini-live-1`; doğal söz kesme ve eşzamanlı konuşma (*full-duplex*) için yalnızca Live Interactions `v1beta` üzerinde çalışan `gemini-live-duplex-1` seç (`BidiGenerateContent` Duplex modelini desteklemez).
2. **Arka Uç Geçici Jeton Üretimi (`google-genai >= 3.11.0`):** İstemciye asla `${GEMINI_API_KEY}` gönderme; etkileşimi sunucuda açıp tek oturumluk `auth_tokens/...` üret:

```python
import os
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options={"api_version": "v1beta"})

def mint_voice_session() -> dict:
    interaction = client.interactions.create(
        model="gemini-live-1",
        store=False,
        system_instruction="Kisa, dogal ve net yanit veren Turkce sesli muhendislik asistanisin.",
        generation_config={
            "thinking_level": "low",
            "speech_config": [{"voice": "Fola", "language": "tr-TR"}],
        },
        api_version="v1beta",
    )
    tok = client.interactions.auth_tokens.create(interaction.id, api_version="v1beta")
    return {"interaction_id": interaction.id, "auth_token": tok.auth_token}
```

3. **WebRTC, VAD ve Barge-In:** Tarayıcı/mobil istemcide `@google/genai` ile `apiKey: authToken`, `apiVersion: "v1beta"` ve `{ transport: "webrtc" }` bağla; eko engellemeyi (`echoCancellation: true`, `noiseSuppression: true`) aç ve kullanıcı araya girdiğinde yerel ses tamponunu anında sustur.

## Adım 2: Kelime-Zamanlamalı ASR (`Faster-Whisper` & `gemini-transcribe-live-1`) ve `F5-TTS`

1. **Yerel Kelime Zamanlama (`Faster-Whisper`):** Video altyazısı (`CR-63` `Remotion` girişi) veya arşiv indeksleme için `vad_filter=True` ve `word_timestamps=True` kullanarak `{word, start, end, probability}` JSON şeması üret.
2. **Canlı Transkripsiyon:** Sürekli telefon/saha akışlarında `v1beta` `BidiGenerateContent` üzerinden `gemini-transcribe-live-1` (`16 kHz` mono PCM16LE) ve alana özel terimler için `custom_vocabulary` kullan.
3. **Doğal Konuşma Sentezi (`F5-TTS`):** Yalnızca açık rızalı/telifsiz referans seslerle `24 kHz` veya `48 kHz` WAV üret; cümle sonlarında nefes payını koruyarak sert kesilmeleri önle.

## Adım 3: UI Mikro-Sesleri, Oyun SFX ve Algoritmik/Üretken Müzik (`Strudel` / `SuperCollider` / `lyria-4`)

1. **UI Mikro-Ses Tasarımı (`SoX`):** Onay, odak ve uyarı seslerini `< 120 ms` sürede, yumuşak saldırı/sönüm (`fade h 0.005 0 0.04`) zarfıyla ve `200 Hz – 4 kHz` bandında sentezle; ani kare dalga çıtırtılarından kaçın.
2. **Kod Tabanlı ve Üretken Müzik:** Döngüsel oyun/yayın arka planlarını `Strudel` örüntü kodu veya `SuperCollider` SynthDef olarak sürümlendir; doğrusal yüksek kaliteli parça üretiminde `lyria-4` kullan ve döngü birleşim noktalarını sıfır-geçişte (*zero-crossing*) hizala.

## Adım 4: `SoX` + `FFmpeg` İki Geçişli `EBU R128` Ses Mastering Boru Hattı

1. **Ön Temizlik (`SoX`):** DC kaymasını sıfırla, `80 Hz` altındaki mekanik uğultuyu (*rumble*) yüksek geçiren filtreyle temizle ve örnekleme hızını `48 kHz` standardına sabitle.
2. **İki Geçişli Loudness Normalizasyonu (`FFmpeg`):** 1. geçişte gerçek `input_i`, `input_tp`, `input_lra` ve `input_thresh` değerlerini JSON olarak ölç; 2. geçişte konuşma/podcast için `I=-16:TP=-1.0:LRA=11`, müzik/yayın için `I=-14:TP=-1.0:LRA=9` parametreleriyle doğrusal (`linear=true`) uygula.

## Deterministik Kontrol Listesi

- [ ] Live Interactions çağrılarında `api_version="v1beta"` ve `store=False` sabitlendi; istemcide ham API anahtarı yok.
- [ ] `Faster-Whisper` kelime zamanlamalı JSON çıktısı `CR-63` video altyazı şemasıyla doğrulandı.
- [ ] UI mikro-seslerinde ve SFX dosyalarında baş/son DC sıçraması veya tıklama artefaktı yok.
- [ ] Mastering sonrası tüm sesler hedef LUFS (`-14` veya `-16 LUFS ±0.5`) ve `<= -1.0 dBTP` tavanında.

## Doğrulama Komutları

```bash
sox assets/audio/ui_confirm_raw.wav -r 48000 -b 16 assets/audio/ui_confirm.wav highpass 80 fade h 0.005 0 0.08
ffmpeg -hide_banner -i assets/audio/voice_raw.wav -af loudnorm=I=-16:TP=-1.0:LRA=11:print_format=json -f null -
ffmpeg -hide_banner -y -i assets/audio/voice_raw.wav -af aresample=48000,loudnorm=I=-16:TP=-1.0:LRA=11 -c:a pcm_s24le assets/dist/voice_master.wav
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,duration -of json assets/dist/voice_master.wav
```
