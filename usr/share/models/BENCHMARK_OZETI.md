# `BENCHMARK_OZETI.md` — Kirlenmemiş Mühendislik Kalite Kıyaslamaları ve Alan Karnesi

> **Kaynaklar:** `models.dev` Teknik Katalog + `SWE-bench` Resmi JSON + `Aider Polyglot` (Rust/C++/Python/Go/TS/Java) YAML  
> **Güncelleme Komutu:** `./linix models sync` (çevrimdışı ortamda bu doğrulanmış taban karneye düşer)

| Mühendislik Alanı | 1. Tercih (En Yüksek Başarı) | 2. Tercih (Yedek / Farklı Aile) | Fiyat/Performans & Otomasyon Şampiyonu | Önerilen Efor |
| :--- | :--- | :--- | :--- | :--- |
| **Çok-Dosyalı Sistem/Rust & Çekirdek (`SWE-bench` / `Polyglot`)** | `anthropic/claude-opus-5-6` | `openai/gpt-6.3-astra` | `anthropic/claude-sonnet-5-6` / `openai/gpt-6.2-sol` | `high` (`xhigh` yarış durumu/kanıt) |
| **Formal Matematik, RTL & Güvenlik Kırmızı Takım** | `openai/gpt-6.3-astra` | `anthropic/claude-fable-5-2` | `deepseek/deepseek-v4-pro` | `high` -> `xhigh` |
| **Yüksek Zanaatlı UI/UX (Slint, Tauri, React, Görsel Eleştiri)** | `anthropic/claude-sonnet-5-6` | `google/gemini-4-neon` | `google/gemini-helium` | `medium` (`high` tasarım sistemi) |
| **Tam Depo (`1M+` Bağlam) Araştırma ve Çok-Kipli Sentez** | `google/gemini-4-carbon` | `anthropic/claude-opus-5-6` | `deepseek/deepseek-v4.1-flash-1214` | `high` |
| **Hızlı Kod İzcisi (*Scout*), Sembol Tarama ve Özetleme** | `anthropic/claude-haiku-5-5` | `openai/gpt-6-luna` | `google/gemini-3.8-flash` | `minimal` / `low` |
| **Çevrimdışı / Yerel GPU 7x24 Rutin İşleme** | `ollama/qwen4-35b-a3b` | `ollama/gemma-4-31b-it` | `ollama/qwen2.5-coder:14b` | `medium` |
