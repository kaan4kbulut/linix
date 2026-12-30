# `experiments.md` — Ar-Ge Deney Günlüğü ve Negatif Bilgi Hafızası

> **Amaç:** `linix-computer` üzerinde yürütülen Ar-Ge hipotezlerinin hem **kanıtlanmış başarılarını (`[GECTI]`)** hem de **elenmiş çıkmaz sokaklarını (`[RED]`)** kalıcı olarak tutar. Ajanlar yeni bir mimari denemeden önce bu dosyayı kontrol ederek daha önce çürütülmüş yaklaşımlara tekrar kota ve zaman harcamaz.

---

## 2026-12-30 — [GECTI] Çapraz-OS (Windows CRLF vs Linux LF) Ortak SHA-256 Kilit Normalizasyonu
- **Hipotez:** Ham bayt SHA-256 yerine UTF-8 BOM soyulmuş ve `\n` (LF) normalize edilmiş metin özeti kullanılırsa, aynı `system.lock.json` hem Windows PowerShell 5.1/7 hem Linux Bash/Python üzerinde sıfır sapmayla (`0 drift`) doğrulanabilir.
- **Sonuç ve Kanıt:** Windows 11 (PowerShell 5.1/7), GNU Bash ve Ubuntu 24.04/26.04 Linux sunucu ile GitHub Actions Linux/Windows matrisinde `%100` aynı SHA-256 özetleri üretildi ve doğrulandı.

## 2026-12-30 — [RED] GitHub Actions Üzerinde SARIF Artifact Yüklemeli Gitleaks Eylemi
- **Hipotez:** `gitleaks/gitleaks-action@v2` varsayılan SARIF artifact yüklemesiyle CI sır kapısı olarak kullanılabilir.
- **Sonuç ve Kanıt:** Hesap artifact depolama kotası dolduğunda sır taraması temiz olsa bile CI işi başarısız oluyor (`Artifact storage quota reached`) ve sığ klonda (`fetch-depth: 1`) commit aralığı hatası veriyor. Doğrudan `gitleaks` CLI ikilisi (`fetch-depth: 0`, sıfır artifact yüklemesi) kalıcı standart olarak benimsendi.

## 2026-12-30 — [GECTI] Anahtarsız Çok-Kaynaklı Araştırma MCP Yığını (Context7 + Fetch + Exa + arXiv)
- **Hipotez:** Tekil doküman araması yerine `context7` (SDK/API) + `fetch` (RFC/şartname) + `exa` (`https://mcp.exa.ai/mcp` anahtarsız semantik arama) + `arxiv` (`uvx arxiv-mcp-server` akademik makale) dörtlüsü birleştirilirse sıfır gömülü sırla hem akademik hem endüstriyel derin araştırma yapılabilir.
- **Sonuç ve Kanıt:** Dört birincil kaynak kanalı sıfır API anahtarı sızıntısıyla `ext/mcp/registry.toml` içine bağlandı; isteğe bağlı ücretli arama motorları (`brave`, `tavily`, `firecrawl`) `stdio_env_optional` ile yalnızca ortam değişkeni varsa etkinleşecek biçimde izole edildi.
