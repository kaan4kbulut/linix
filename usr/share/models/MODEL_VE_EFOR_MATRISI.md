# `MODEL_VE_EFOR_MATRISI.md` — Canlı Model İstihbaratı, Kıyaslama ve Efor Yönlendirme Rehberi

> **Canlı Veri Kaynağı:** [`https://models.dev/api.json`](https://models.dev/api.json) (`./linix models sync` ile anahtarsız güncellenir)  
> **Son Doğrulama:** `2026-12-30` (`330` sağlayıcı tarandı)

---

## 1. Güncel Sınır (*Frontier*), İşgücü (*Workhorse*), Hızlı (*Fast*) ve Yerel (*Local*) Şampiyonlar

Aşağıdaki tablo `models.dev` canlı kayıtlarından doğrulanmış güncel amiral gemisi modelleri, bağlam/çıktı pencerelerini ve 1M token başına standart API fiyatlarını (`Girdi / Çıktı USD`) özetler:

| Sınıf | Sağlayıcı / Model Kimliği | Çıkış Tarihi | Bağlam / Çıktı | Girdi / Çıktı ($/1M) | En Güçlü Olduğu Mühendislik Alanı |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`frontier`** | `anthropic/claude-opus-5-6` | `2026-12-21` | `1.00M / 128K` | `\$4.00 / \$20.00` | Çok-dosyalı yazılım mimarisi, sistem/Rust refaktörü, ajan orkestrasyonu |
| **`frontier`** | `google/gemini-4-carbon` | `2026-11-10` | `1.05M / 65K` | `\$4.00 / \$20.00` | Tam depo bağlamlı çok-modlu analiz, derin araştırma ve mimari sentez |
| **`frontier`** | `google/gemini-4-neon` | `2026-11-18` | `1.05M / 65K` | `\$3.00 / \$15.00` | Yüksek hızlı akıl yürütme, ajan planlama ve görsel/UI doğrulama |
| **`frontier`** | `openai/gpt-6.3-astra` | `2026-12-11` | `1.05M / 128K` | `\$8.00 / \$40.00` | Formal matematik, algoritmik kanıt, RTL/çekirdek kök neden çözümü |
| **`frontier+`** | `anthropic/claude-fable-5-2` | `2026-11-09` | `1.00M / 128K` | `\$8.00 / \$40.00` | Ultra-derin güvenlik denetimi ve `xhigh` salınım kesici kurtarma |
| **`workhorse`** | `anthropic/claude-sonnet-5-6` | `2026-12-21` | `1.00M / 128K` | `\$2.00 / \$10.00` | Günlük üretim kodlaması, TDD, Tauri/Slint/React UI zanaatı (fiyat/performans lideri) |
| **`workhorse`** | `openai/gpt-6.2-sol` | `2026-11-17` | `1.05M / 128K` | `\$2.00 / \$10.00` | Codex CLI otomasyonu, arka uç servisleri, veri/SQL boru hatları |
| **`workhorse`** | `google/gemini-helium` | `2026-12-18` | `1.05M / 65K` | `\$1.50 / \$7.50` | Çok-modlu kodlama, doküman/görsel inceleme ve hızlı iterasyon |
| **`workhorse`** | `deepseek/deepseek-v4-pro` | `2026-08-13` | `1.05M / 393K` | `\$0.66 / \$1.98` | Yüksek hacimli kod üretimi ve uzun çıktılı (`393K`) dönüşüm işleri |
| **`fast`** | `anthropic/claude-haiku-5-5` | `2026-10-07` | `1.00M / 128K` | `\$0.10 / \$0.50` | Paralel sürü izcileri (*scouts*), hızlı dosya tarama ve alt-ajan özetleme |
| **`fast`** | `google/gemini-3.8-flash` | `2026-09-02` | `1.05M / 65K` | `\$1.50 / \$7.50` | Tarayıcı otomasyonu, hızlı çok-modlu sınıflandırma ve telemetri |
| **`fast`** | `openai/gpt-6-luna` | `2026-09-22` | `1.05M / 128K` | `\$0.10 / \$0.50` | Yüksek frekanslı şema doğrulama, commit/başlık üretimi |
| **`fast`** | `deepseek/deepseek-v4.1-flash-1214` | `2026-12-14` | `1.05M / 393K` | `\$0.15 / \$0.60` | Düşük maliyetli toplu kod analizi ve otomasyon kuyrukları |
| **`local`** | `ollama/qwen4-35b-a3b` | `2026-12-04` | `1.00M / 262K` | `\$0.00 (Yerel GPU)` | MoE (`3B` aktif parametre!) sayesinde iş istasyonu GPU'sunda çevrimdışı yüksek hız |
| **`local`** | `ollama/gemma-4-31b-it` | `2026-12` | `128K+` | `\$0.00 (Yerel GPU)` | Tam gizlilik gerektiren yerel kod/belge inceleme ve 7/24 nöbet otomasyonu |

---

## 2. Akıl Yürütme Eforu (*Reasoning Effort*) Seçim Matrisi

2026 test-zamanı hesaplama (*Test-Time Compute*) araştırmalarının kanıtladığı en kritik kural: **Her soruya maksimum düşünme bütçesi (`xhigh`) vermek hem kotayı 5–10 kat hızlı yakar hem de basit görevlerde "aşırı-düşünme sapması" (*overthinking degradation*) yaratır.**

| Görev Tipi | Önerilen Sınıf | Önerilen Efor | Düşünme Bütçesi | Örnek Mühendislik Senaryosu |
| :--- | :--- | :--- | :--- | :--- |
| **İzci & Tarama (*Scout*)** | `fast` | `minimal` / `low` | `0 – 2K token` | Depoda sembol bulma, log filtreleme, format/lint kontrolü |
| **Standart Uygulama** | `workhorse` | `medium` | `~8K token` | Yeni API uç noktası, React/Slint ekranı, birim testi, CLI komutu |
| **Zorlu Kodlama & Tasarım** | `workhorse` / `frontier` | `high` | `~24K token` | Çok-modüllü sözleşme kilitleme, veritabanı migrasyonu, 5-eksenli araştırma |
| **Kritik Kanıt & Kurtarma** | `frontier` | `xhigh` | `~64K token` | Yarış durumu (*race condition*), RTL/çekirdek hatası, `[P0]` güvenlik denetimi, 2-kez başarısız olmuş görev eskalasyonu |

---

## 3. Model Değerlendirme Kıyaslamaları (*Hangi Benchmark Neyi Ölçer?*)

Yeni bir model çıktığında pazarlama tweet'lerine değil, şu **5 kirlenmemiş (*contamination-free*) birincil ölçüte** bakılır:

1. **SWE-bench Verified / SWE-bench Pro & Terminal-Bench:** Gerçek çok-dosyalı GitHub sorunlarını ve kabuk/derleyici döngülerini uçtan uca çözme başarısı (*Ajanik kodlama için 1 numaralı ölçüt*).
2. **LiveBench (`livebench.ai`):** Düzenli yenilenen, eğitim verisine sızmamış kodlama, matematik, veri analizi ve talimat takibi soruları.
3. **GPQA Diamond & Humanity's Last Exam (HLE):** Lisansüstü bilimsel, fiziksel ve matematiksel derin akıl yürütme (`high`/`xhigh` efor kalitesini ölçer).
4. **Artificial Analysis (*Intelligence vs. $/Task & Latency*):** Ham zekâ puanını `TTFT` (ilk token gecikmesi), `tok/s` üretim hızı ve **çözülen görev başına gerçek dolar maliyetiyle** birlikte ölçer.
5. **Yerel `promptfoo` Altın Veri Seti:** Genel liderlik tablosu ne derse desin, senin kendi kod tabanındaki ve Türkçe/mimari kurallarındaki gerçek başarıyı ölçen nihai kapıdır.

---

## 4. Sistem İçinde Canlı Takip ve Seçim Komutları

```powershell
.\linix.cmd models                    # Aktif model + efor eşlemelerini ve son canlı senkron durumunu göster
.\linix.cmd models sync               # https://models.dev/api.json üzerinden 330+ sağlayıcıyı canlı çek ve önbellekle
.\linix.cmd models recommend "görev"  # Görevin zorluğuna göre en uygun (Model Sınıfı + Efor + Aday Model) öner
.\linix.cmd models set workhorse anthropic/claude-sonnet-5-6 high   # Sınıfın aktif model ve eforunu güncelle
```
