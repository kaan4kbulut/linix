---
name: linix-70-sec-verification-redblue
description: "Adversarial güvenlik incelemesi, TLA+/Kani formal doğrulama, SLSA L3 tedarik zinciri güvencesi ve izole laboratuvar Mavi/Mor Takım denetim becerisi."
---

# Operasyonel Beceri: Güvenlik Denetimi, Formal Doğrulama ve Mor Takım (SEC-70)

Bu kılavuz; mimari değişikliklerin, kritik kod yollarının, tedarik zinciri çıktılarının ve savunma telemetrisinin salt-okunur bağımsız denetiminde uygulanacak deterministik adımları tanımlar.

## Adım 1: STRIDE Tehdit Modelleme ve Güven Sınırı Çıkarımı

1. Denetlenen sistemdeki tüm güven sınırlarını açıkça listele:
   - Dış ağ soketleri (HTTP/gRPC/WebSocket/QUIC) ve kimlik doğrulama katmanı,
   - Yerel süreçler arası iletişim (Windows Named Pipe SDDL izinleri, Unix Domain Socket `SO_PEERCRED`),
   - FFI / `unsafe` bellek sınırları, çekirdek-kullanıcı alanı geçişleri ve eklenti/MCP araç çağrıları.
2. Her güven sınırına **STRIDE** tehdit kategorilerini uygula:
   - **S**poofing (Kimlik Sahteciliği), **T**ampering (Veri/Bellek Tahrifatı), **R**epudiation (Denetim İzi Eksikliği),
   - **I**nformation Disclosure (Sır/Veri Sızıntısı), **D**enial of Service (Bellek/CPU Tüketimi), **E**levation of Privilege (Yetki Yükseltme).
3. Web, API ve ajan yüzeylerini güncel **OWASP** kontrolleriyle (nesne düzeyi yetkilendirme hatası, komut/SQL/istem enjeksiyonu, SSRF, güvensiz serileştirme) çapraz doğrula.

## Adım 2: Bağımsız Adversarial Kod İncelemesi (`[P0]` / `[P1]` / `[P2]`)

Kodu yazan ajanın iyimser varsayımlarını reddet ve her bulguyu ciddiyet kapısına göre derecelendir:

- **`[P0]` — Bloklayıcı Kritik Açık (Birleştirme Kesin Yasak):**
  - Kimlik doğrulama veya kiracı izolasyonu atlatma, uzaktan/yerel kod yürütme, sandbox kaçışı,
  - Kanıtsız veya sınır kontrolsüz `unsafe` bellek erişimi, yarış durumu (TOCTOU), tamsayı taşmasıyla bellek ayırma,
  - Sabit kodlanmış sır/anahtar, zayıf kriptografi (tekrarlanan nonce, düz metin parola özeti, sabit zamanlı olmayan imza karşılaştırması),
  - Kriptografik özet veya imza doğrulaması yapılmadan indirilen/çalıştırılan dış ikili veya betik.
- **`[P1]` — Yüksek Öncelikli Risk (Sürüm Öncesi Zorunlu):**
  - Hız sınırlaması (rate limit) veya üst boyut sınırı olmayan ağ/kuyruk girdileri,
  - Aşırı geniş dosya/IAM/kapsayıcı yetkileri, eksik güvenlik denetim izi veya yüksek CVSS zafiyetli bağımlılık.
- **`[P2]` — Derinlemesine Savunma Önerisi:**
  - Ek güvenlik başlıkları, ayrıntılı hata mesajı sadeleştirme, modül görünürlük daraltması ve ek bulandırma korpusu.

Her bulguyu şu standart formatta raporla:
`[Derece] Başlık | Konum: dosya:satır | İstismar Senaryosu | Doğrulanabilir Düzeltme Kriteri`

## Adım 3: Formal Doğrulama ve Bulandırma (Fuzzing) Kanıt Denetimi

Örnek tabanlı birim testlerinin yetersiz kaldığı yüksek riskli bileşenlerde matematiksel kanıt talep et:

1. **Dağıtık Protokol ve Durum Makineleri (`TLA+`):** Güvenlik değişmezlerinin (`TypeOK`, `MutualExclusion`, `NoReplay`) ve kilitlenmesizliğin model kontrolcüsüyle doğrulandığını denetle.
2. **Rust Bellek ve Aritmetik Doğruluğu (`Kani` & `Miri`):**
   - Her `unsafe` bloğun üstünde somut değişmezleri açıklayan `// SAFETY:` yorumu bulunmasını şart koş.
   - İşaretçi aritmetiği ve sıfır-kopya ayrıştırıcılar için `#[kani::proof]` koşumlarını ve `cargo miri test` tanımsız davranış temizliğini kontrol et.
3. **Donanım / RTL Güvenlik Mantığı (`SymbiYosys`):** Gömülü durum kilitleri ve erişim kapılarında sınırlı model kontrolü (BMC) ve tümevarım kanıtlarını incele.
4. **Sürekli Bulandırma (`cargo-fuzz` / AFL++):** Güvenilmeyen bayt akışı işleyen her ayrıştırıcı için ASan/UBSan altında çökmesiz fuzz hedefi bulunduğunu teyit et.

## Adım 4: Yazılım Tedarik Zinciri Güvenliği (SLSA Level 3)

1. **Sır, SAST ve Zafiyet Kapıları:** `gitleaks` sır taraması, `semgrep` veri akış kuralları, `cargo-deny` / `osv-scanner` bağımlılık taraması ve `trivy` kapsayıcı/IaC analiz çıktılarında sıfır kritik ihlal olduğunu doğrula.
2. **Tekrarlanabilir Derleme ve SBOM:** Kilit dosyalarının tam özet sabitlemeli olduğunu ve her sürümde eksiksiz `CycloneDX` SBOM üretildiğini kontrol et.
3. **SLSA L3 ve Sigstore/Cosign:** Yapı çıktılarının izole CI ortamında üretilmiş **SLSA Level 3** kanıtına sahip olduğunu ve `cosign` ile imzalanıp doğrulandığını teyit et.

## Adım 5: İzole Laboratuvar Mavi Takım (DFIR) ve Mor Takım Döngüsü

Yalnızca yasal ve ağdan tamamen yalıtılmış laboratuvar ortamında saldırı-savunma doğrulamasını yürüt:

1. **MITRE ATT&CK Eşlemesi:** Tehdit modelindeki kritik saldırı davranışlarını ATT&CK teknik kimlikleriyle (`Txxxx.xxx`) eşle.
2. **Çekirdek ve Sistem Telemetrisi:** Windows'ta `Sysmon` olay kurallarının, Linux'ta `eBPF` güvenlik kancalarının ilgili süreç, bellek ve soket hareketlerini yakaladığını doğrula.
3. **Tespit Mühendisliği:** Davranışsal günlükler için `Sigma` kuralları, dosya ve bellek artefaktları için `YARA-X` imzaları tasarla.
4. **DFIR Doğrulaması:** `Hayabusa` ile Windows olay günlüklerinden adli zaman çizelgesi çıkarılmasını ve `Velociraptor` VQL sorgularıyla hızlı uç nokta triyaj hazırlığını denetle.

## Denetim Kontrol Listesi

- [ ] Salt-okunur görevler ayrılığı korundu; hedef kod üzerinde hiçbir yazma/düzenleme yapılmadı.
- [ ] Tüm güven sınırları STRIDE, OWASP ve MITRE ATT&CK matrisleriyle eksiksiz eşlendi.
- [ ] Her `[P0]`/`[P1]`/`[P2]` bulgusuna kesin `dosya:satır` kanıtı ve doğrulama kriteri eklendi.
- [ ] Kritik `unsafe`, protokol ve ayrıştırıcı kodları için `Kani`/`Miri`/`TLA+`/`cargo-fuzz` kanıtı arandı.
- [ ] `CycloneDX` SBOM, SLSA Level 3 kanıtı, Sigstore imzası ve `gitleaks`/`osv-scanner` temizliği doğrulandı.
- [ ] Mavi/Mor Takım kuralları (`Sysmon`, `eBPF`, `Sigma`, `YARA-X`, `Hayabusa`, `Velociraptor`) yalnızca izole lab kapsamında tutuldu.

## Referans Doğrulama Kapısı Komutları (CI / Uygulayıcı Tarafından Koşulur)

```bash
gitleaks detect --no-git
cargo deny check
semgrep scan --error
osv-scanner scan .
cargo miri test
trivy fs --scanners vuln,misconfig,secret --exit-code 1 .
```
