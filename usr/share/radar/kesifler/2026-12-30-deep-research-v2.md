# Radar Keşif Kaydı — Kapsamlı Deep Research Sentezi (`2026-12-30` · v2.0)

- **Tarih:** `2026-12-30`
- **Kapsam:** Yapay Zekâ Ajan Koşumu, Protokoller, Bellek, Bildirimsel Cihaz Uzlaştırma, Çok-Modlu Stüdyo, Computer-Use ve Evrensel Bilişim Dalları

## Birincil Kaynak Araştırmasından Sisteme İşlenen 7 Temel Bulgu

1. **Bağlam Mühendisliği ve Önek Önbelleği (*Anthropic Context Engineering* — `ADOPT`):**
   - Milyon-token pencerelerde bile ham geçmiş biriktiğinde *context rot* oluşur. Değişmez çekirdek kurallarını token-0 öneğinde kilitlemek (*prefix caching* — `%90`'a varan gecikme/maliyet düşüşü), modülleri *Just-in-Time* (`L0 -> L1 -> L2`) seçmek ve Üretici ile Denetçiyi (*Generator vs. Evaluator*) ayırmak en yüksek kaliteyi verir.
2. **Üç Katmanlı Açık Ajan Protokol Yığını (`ACP + MCP + A2A` — `ADOPT`):**
   - İstemci/IDE ↔ Ajan yaşam döngüsü için **ACP**, Ajan ↔ Araç/Veri (`Tools`, `Resources`, `Prompts`, `Roots`, `Sampling`, `Elicitation`, `Streamable HTTP`) için **MCP**, Ajan ↔ Akran Ajan opak iş devri için Linux Foundation AAIF **A2A** protokolü standartlaşmıştır.
3. **4 Katmanlı Bilişsel Ajan Belleği (*Letta MemFS + Zep/Graphiti Bi-Temporal* — `ADOPT`):**
   - Çalışma Belleği (aktif bağlam), Epizodik Bellek (`WORLD_STATE.md`), Semantik Bellek (`preferences.md` + zamansal geçerlilikli ADR'ler + SOTA Matrisi) ve Prosedürel Bellek (`lessons.md` + `SKILL.md`) ayrımı kendi kendini geliştiren işletim sistemi semantiğini tamamlar.
4. **Çapraz-Platform Bildirimsel Uzlaştırma (*NixOS + Microsoft DSC v3 + WinGet + Mise* — `ADOPT`):**
   - Ağır arka plan servisi olmadan `Desired State (Kaynak Kod)` → `GET/TEST (Canlı Fark / Drift Planı)` → `SET/APPLY (İdempotent Uygulama)` ve `Capture (Canlıdan Kaynağa Yakalama)` döngüsü tüm işletim sistemlerinde en sağlam modeldir (`linixctl plan | apply | capture`).
5. **3 Katmanlı Computer-Use Etkileşim Hiyerarşisi (`ADOPT`):**
   - Saf ekran görüntüsü üzerinden `(x, y)` piksel tıklamak yavaş ve kırılgandır. Doğru sıra: (1) Web'de `Playwright`/CDP erişilebilirlik ağacı, (2) Masaüstünde yerel OS erişilebilirlik ağacı (`Windows UIA` / `Linux AT-SPI2` / `macOS AX`), (3) Yalnızca Canvas/WebGL için VLM piksel geri dönüşü.
6. **Niyet Genişletme + 10 Maddeli Anti-AI-Slop Görsel Rubrik + Saklı Denetçi (`ADOPT`):**
   - Kısa kullanıcı istekleri koddan önce 5 eksende genişletilmeli; arayüzlerde kart/mor-gradyan klişeleri yasaklanıp canlı render üzerinde 10 maddeli rubrik koşulmalı; kod doğrulamasında özellik-tabanlı testler (*Property-Based Testing*) ve *reward hacking* önleyici salt-okunur test sınırı uygulanmalıdır.
7. **Kod-Güdümlü Çok-Modlu Stüdyo ve Yerel-Öncelikli Açık Yığın (`ADOPT` / `TRIAL`):**
   - Görselde `ComfyUI + Flux` + `Inkscape/SVGO`, seste `Gemini Live Duplex (v1beta WebRTC)` + `Faster-Whisper` + `F5-TTS` + `Strudel`/`lyria-4`, videoda `Remotion` + `Manim` + `OBS WebSocket`; bilimde ve bilgide `Marimo`, `Polars`, `DuckDB`, `Z3`, `OR-Tools`, `Typst`, `Obsidian`, `Beancount` ve `Home Assistant + MQTT + Matter` tam yerel-öncelikli ekosistemi kurar.
