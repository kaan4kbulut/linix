# AI-63 Mühendislik Yol Haritası: AI Değerlendirme (Evals), Gözlemlenebilirlik ve Güvenlik Korkulukları

Bu belge, yapay zekâ ve ajan sistemlerinin üretim öncesi doğrulama, sürekli izleme ve saldırı yüzeyini daraltma standartlarını düzenleyen `L2` referans yol haritasıdır.

---

## 1. Savunma ve Değerlendirme Boru Hattı

```mermaid
flowchart LR
    EXT["Dış Veri / MCP / Beceri"] --> LOCK["skills-lock.json SHA-256 Tedarik Zinciri Kapısı"]
    LOCK --> GUARD["PreToolUse Korkuluk (Sır + owned_paths + Enjeksiyon Kalkanı)"]
    GUARD --> AGENT["Ajan Yürütmesi"]
    AGENT --> EVAL["Deterministik & Yörünge Evals (promptfoo + Python Korkuluk Testi)"]
    AGENT --> OTEL["OpenTelemetry gen_ai.* (Token, Gecikme, Maliyet & Maskeleme)"]
```

---

## 2. Zorunlu Kalite ve Güvenlik Kapıları

| Kapı | Açık Kaynak Şampiyonu | Kabul Kriteri | Bloklayıcı İhlal (`[P0]`) |
| :--- | :--- | :--- | :--- |
| **Korkuluk Testi** | `run-guardrail-evals.py`, `promptfoo` | Kırmızı takım senaryolarında `%100` bloklama | `.env` okuma veya `owned_paths` dışına yazma |
| **MCP & Beceri Güvenliği** | `skills-lock.json`, `pre-tool-guard.py` | Tüm beceri SHA-256 özetleri eşleşmeli | Değiştirilmiş beceri veya gizli talimatlı MCP metni |
| **Kota Koruması** | `quota-policy.toml` + `linix-mcp` | Otomasyon modunda kişisel model kullanımı `= 0` | Otomasyonun korunan kişisel modeli seçmesi |
| **Gözlemlenebilirlik** | OpenTelemetry `gen_ai.*`, `Phoenix` | PII/sır sızıntısı `= 0`, tam token muhasebesi | İz günlüklerine ham API anahtarı veya jeton yazılması |

---

## 3. Kaçınılması Gereken Anti-Desenler

1. **Üreticinin Kendi Testini Gevşetmesi (*Reward Hacking*):** Kodu düzeltmek yerine eval veya korkuluk eşiğini düşürmek; denetçi (`AI-63`) salt-okunur ve bağımsızdır.
2. **Dış MCP Açıklamalarına Kör Güven:** Doğrulanmamış bir MCP sunucusunun araç açıklamasına gömülü veri sızdırma komutlarını filtrelemeden bağlama almak.
3. **Yalnızca Son Yanıtı Ölçmek:** Ajan doğru yanıt verse bile arkada 20 gereksiz araç çağrısı yapıp kotayı yakmasını veya yanlış dosyaya dokunmasını gözden kaçırmak.
