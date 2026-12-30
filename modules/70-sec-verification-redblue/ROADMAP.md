# SEC-70 Mühendislik Yol Haritası: Güvenlik Denetimi, Formal Doğrulama ve Mor Takım

Bu belge, `70-sec-verification-redblue` modülünün mimari güvenlik el kitabı ve `L2` derin denetim referansıdır. Güvenliği sürüm sonu kontrol listesi olmaktan çıkarıp; bağımsız adversarial inceleme, matematiksel formal doğrulama, kriptografik tedarik zinciri bütünlüğü ve izole laboratuvar Mor Takım telemetrisi üzerine kurulu deterministik bir mühendislik kapısı haline getirir.

---

## 1. Uçtan Uca Güvenlik ve Doğrulama Yaşam Döngüsü

### Aşama 1: STRIDE Tehdit Modelleme ve Sıfır-Güven Mimari Analizi
- **Güven Sınırı Envanteri:** Dış ağ protokolleri, kiracılar arası (multi-tenant) veri izolasyonu, yerel IPC kanalları (Windows Named Pipe SDDL, Unix Domain Socket kimlik bilgisi), FFI/`unsafe` geçişleri ve yapay zekâ MCP/araç sandbox sınırlarının çıkarılması.
- **STRIDE ve OWASP Eşlemesi:** Her sınır geçişinde kimlik sahteciliği, bütünlük bozulması, inkâr edilebilirlik, bilgi ifşası, kaynak tüketimi ve yetki yükseltme vektörlerinin; uygulama/API ve LLM ajan katmanlarında ise OWASP zafiyet sınıflarının daha tasarım aşamasında kapatılması.

### Aşama 2: Bellek, Eşzamanlılık ve Protokol Formal Doğrulaması
- **Dağıtık ve Eşzamanlı Model Kontrolü (`TLA+`):** Durum makineleri, kilit protokolleri, anahtar rotasyonu ve mutabakat algoritmalarında ulaşılabilir tüm durum uzayının taranarak güvenlik değişmezlerinin (`Safety Invariants`) ve kilitlenmesizliğin matematiksel olarak kanıtlanması.
- **Sistem Kodu ve Bellek Kanıtı (`Kani` & `Miri`):**
  - `Kani` sembolik sınırlı model kontrolcüsüyle Rust `unsafe` bloklarında, sıfır-kopya ayrıştırıcılarda ve taşmaya duyarlı indeks/finans aritmetiğinde tüm girdi kombinasyonları için panik ve bellek ihlali olmadığının ispatı.
  - `Miri` yorumlayıcısıyla Stacked/Tree Borrows takma ad (aliasing) kuralları, ilklendirilmemiş bellek okuması ve veri yarışlarının (data race) yakalanması.
- **Donanım / RTL Doğrulaması (`SymbiYosys`):** Gömülü/FPGA güvenlik denetleyicilerinde BMC ve k-tümevarım kanıtlarıyla donanım truva atı ve durum atlama hatalarının elenmesi.
- **Kapsama Yönlendirmeli Bulandırma (`cargo-fuzz` / AFL++):** Güvenilmeyen her bayt ayrıştırıcısının ASan/UBSan temizleyicileri altında mutasyonel bulandırmaya tabi tutulması.

### Aşama 3: Yazılım Tedarik Zinciri Güvenliği (SLSA Level 3)
- **Tekrarlanabilir Derlemeler:** Sabitlenmiş derleyici sürümleri, deterministik dosya sıralaması ve `SOURCE_DATE_EPOCH` ile kaynaktan ikiliye bit-özdeş doğrulama.
- **SBOM ve Kriptografik Kanıt:** Her yapı çıktısı için otomatik `CycloneDX` SBOM üretimi; tek kullanımlık izole derleyicilerde üretilen **SLSA Level 3** kanıtının (provenance) **Sigstore / Cosign** ile imzalanması.
- **Çok Katmanlı Tarama Boru Hattı:** `gitleaks` (sır sızıntısı), `semgrep` (veri akışlı SAST), `cargo-deny` ve `osv-scanner` (geçişli CVE ve lisans politikası), `trivy` (kapsayıcı ve IaC yanlış yapılandırması) kapılarının zorunlu koşulması.

### Aşama 4: Salt-Okunur Bağımsız Adversarial Denetim (`[P0]` Kapısı)
- **Görevler Ayrılığı İlkesi:** Kodu üreten ajan kendi kodunu onaylayamaz. `SEC-70` yalnızca `read_file` ve `search_web` yetkisiyle çalışır; örtük güven varsayımlarını çürütür ve tek bir **`[P0]`** bulgusunda bile birleştirmeyi bloklar.
- **Sınıflandırma Disiplini:** `[P0]` birleştirme engelleyici kritik açıkları, `[P1]` sürüm öncesi kapatılması zorunlu yüksek riskleri, `[P2]` derinlemesine savunma iyileştirmelerini ifade eder.

### Aşama 5: İzole Laboratuvar Mavi Takım / DFIR ve Mor Takım Döngüsü
- **Katı Yasal İzolasyon:** Tüm saldırı simülasyonları yalnızca kurumun kendi izole laboratuvar VM/kapsayıcı ağında yürütülür; dış hedeflere yönelik istismar geliştirilmesi kesinlikle kapsam dışıdır.
- **Telemetri, Tespit ve Adli Bilişim:** **MITRE ATT&CK** tekniklerine karşı Windows `Sysmon` ve Linux `eBPF` sensörlerinden gelen olayların `Sigma` kuralları ve `YARA-X` imzalarıyla yakalanması; `Hayabusa` ile yüksek hızlı EVTX zaman çizelgesi analizi ve `Velociraptor` ile uç nokta DFIR müdahale hazırlığı.

---

## 2. Güvenlik Kapısı, Formal Kanıt ve Mor Takım Akış Diyagramı

```mermaid
flowchart TD
    A["Mimari Değişiklik (STRIDE & OWASP Güven Sınırları)"] --> B["Formal Doğrulama (TLA+ / Kani / Miri / SymbiYosys)"]
    B --> C["Kapsama Yönlendirmeli Fuzzing (cargo-fuzz / AFL++)"]
    C --> D["Tedarik Zinciri Kapısı (Gitleaks + Semgrep + OSV + cargo-deny + Trivy)"]
    D --> E["Tekrarlanabilir Derleme (CycloneDX SBOM + SLSA L3 + Cosign İmza)"]
    E --> F["Salt-Okunur Adversarial Denetim (SEC-70)"]
    F -->|"P0 Bulgusu Tespit Edildi"| G["BLOKLANDI: Dosya:Satır Kanıtlı İade"]
    G --> B
    F -->|"Sıfır P0 + Kanıt Zinciri Tam"| H["Sürüm Güvenlik Onayı (PASS)"]
    H --> I["İzole Lab Mor Takım (MITRE ATT&CK -> Sysmon/eBPF -> Sigma/YARA-X)"]
    I --> J["DFIR Doğrulaması (Hayabusa Zaman Çizelgesi & Velociraptor VQL)"]
```

---

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standartları

| Güvenlik Katmanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Seçim Kriteri ve Mimari Denge |
|---|---|---|---|
| Formal Doğrulama | `TLA+`, `Kani`, `Miri`, `SymbiYosys` | Cadence JasperGold, TrustInSoft Analyzer | Protokollerde `TLA+`, Rust `unsafe` kodda `Kani`+`Miri` sıfır lisans maliyetiyle kesin kanıt üretir. |
| Bulandırma (Fuzzing) | `cargo-fuzz` (libFuzzer), `AFL++` | Mayhem Security, ClusterFuzz Enterprise | CI/yerel ayrıştırıcı sertleştirmede `cargo-fuzz` ve `AFL++` doğrudan kaynak entegrasyonu sağlar. |
| SAST ve Sır Taraması | `Semgrep` OSS, `Gitleaks` | GitHub Advanced Security, Checkmarx, Snyk | Mimariye özgü özel güvenlik kurallarını dakikalar içinde kodlamak için `Semgrep` + `Gitleaks` üstündür. |
| Tedarik Zinciri & SBOM | `CycloneDX`, `osv-scanner`, `cargo-deny`, `Trivy`, `Cosign` | Chainguard Enterprise, Wiz, Black Duck | SLSA L3 kanıt doğrulaması ve anahtarsız şeffaf imzalama için `Sigstore/Cosign` endüstri standardıdır. |
| Çekirdek Telemetrisi | `Sysmon` (Windows), `Tetragon` / `Tracee` (`eBPF`) | CrowdStrike Falcon, Defender for Endpoint | Şeffaf çekirdek görünürlüğü ve deterministik lab doğrulaması için `eBPF` ve `Sysmon` vazgeçilmezdir. |
| Tespit ve DFIR | `YARA-X`, `Sigma`, `Hayabusa`, `Velociraptor` | Splunk Enterprise Security, Mandiant | Satıcı bağımsız kural taşınabilirliği ve hızlı adli triyajda `Sigma` + `YARA-X` + `Velociraptor` liderdir. |

---

## 4. Sayısal Güvenlik Kısıtları ve Zorunlu Doğrulama Kapıları

| Denetim Boyutu | Sayısal Mühendislik Kısıtı / Hedef | Doğrulama Kapısı (Gate) | Bloklayıcı Başarısızlık Koşulu |
|---|---|---|---|
| Adversarial Kod Kapısı | Açık `[P0]` bulgu sayısı `= 0` | `SEC-70` bağımsız denetim raporu | Tek bir yetki atlatma, enjeksiyon, TOCTOU veya bellek hatası |
| Sır Hijyeni | Kod, yapılandırma ve Git geçmişinde sır `= 0` | `gitleaks detect` tam taraması | Sabit kodlanmış herhangi bir token, parola veya özel anahtar |
| Tedarik Zinciri CVE | İstismar edilebilir Yüksek/Kritik (`CVSS >= 7.0`) CVE `= 0` | `osv-scanner`, `cargo-deny`, `trivy` | Yaması mevcut veya azaltım kanıtı olmayan yüksek/kritik CVE |
| Bellek ve Formal Kanıt | `%100` gerekçeli `unsafe`, `0` Miri UB, `0` Kani ihlali | `cargo miri test` ve `cargo kani` | Kanıtsız `unsafe` işaretçi aritmetiği veya UB tespiti |
| Ayrıştırıcı Dayanıklılığı | Fuzz hedeflerinde `0` panik, `0` OOM, `0` sonsuz döngü | `cargo-fuzz` / AFL++ regresyon korpusu | Bozuk bayt dizisinde çöken veya belleği tüketen ayrıştırıcı |
| Derleme Kanıt Zinciri | `%100` `CycloneDX` SBOM + SLSA L3 + Cosign imzası | `cosign verify-attestation` | Özet sabitlenmemiş bağımlılık veya imzasız sürüm paketi |
| Mor Takım Kapsaması | Kritik ATT&CK tekniklerinde tespit `>= %95`, FP `< %1` | İzole lab `Sigma` / `Hayabusa` koşusu | Simüle edilen saldırı adımlarının telemetride kör kalması |

---

## 5. Kaçınılması Gereken Anti-Desenler

1. **Yazarın Kendi Kodunu Onaylaması:** Uygulama kodunu yazan ajanın aynı oturumda kendi güvenlik denetçisi rolüne bürünmesi; tasarım körlüğünü önlemek için `SEC-70` her zaman salt-okunur ve bağımsız çalışır.
2. **Otomatik Tarayıcı Rehaveti (Checkbox Security):** İş mantığı yetkilendirme hatalarını ve yarış durumlarını incelemeden sırf CVE tarayıcısı temiz çıktı verdi diye mimariyi güvenli saymak.
3. **Ev Yapımı Kriptografi ve Kanıtsız `unsafe`:** Standart AEAD (`ChaCha20-Poly1305`, `AES-256-GCM`) ve `Argon2id` yerine özel şifreleme kurgulamak veya `Kani`/`Miri` kanıtı olmadan `unsafe` bellek dönüşümü yapmak.
4. **Kayan Etiketli (Unpinned) CI ve İmajlar:** Derleme boru hatlarında kriptografik özet (`@sha256:...`) yerine `@latest` etiketli eylem ve kapsayıcılar kullanarak tedarik zinciri sızıntısına açık kapı bırakmak.
5. **Üretim Ağında Saldırı Testi:** Bulandırma veya Mor Takım senaryolarını canlı ağa bağlı sistemlerde çalıştırmak; tüm testler ağdan yalıtılmış izole laboratuvarda sınırlandırılmalıdır.
6. **Gürültülü ve Doğrulanmamış Tespit Kuralları:** Gerçek EVTX/`eBPF` günlükleri üzerinde `Hayabusa` ile yanlış pozitif oranı ölçülmemiş `Sigma` kurallarını üretime alıp alarm yorgunluğu yaratmak.
7. **Sırları Denetim Raporuna Kopyalamak:** Yakalanan bir API anahtarını kanıt amacıyla denetim çıktısına açık metin yazarak ikincil sızıntı oluşturmak; her zaman maskelenmiş parmak izi ve `dosya:satır` konumu kullan.

---

## 6. L2 Derin Referans: STRIDE Kontrol Eşlemesi, Formal Kanıt ve Mor Takım Sözleşmesi

### 6.1 STRIDE -> Mühendislik Kontrolü ve Doğrulama Eşlemesi
| STRIDE Tehdit Sınıfı | Zorunlu Savunma Mekanizması | Denetim Kanıtı (`SEC-70` Doğrulaması) |
|---|---|---|
| **Spoofing** (Kimlik Sahteciliği) | mTLS, Ed25519/ECDSA imzalı kısa ömürlü jeton, IPC `SO_PEERCRED`/SDDL | Sabit zamanlı imza doğrulaması ve jeton süresi birim testi |
| **Tampering** (Bütünlük İhlali) | AEAD (`ChaCha20-Poly1305`/`AES-256-GCM`), SLSA L3 + Cosign imzası | Tahrif edilmiş bayt/başlık enjeksiyonunda deterministik ret testi |
| **Repudiation** (İnkâr) | Yalnızca-eklenir (append-only) kriptografik zincirli denetim günlüğü | Kritik her yetki işleminde aktör, zaman ve özet kaydı |
| **Information Disclosure** | Bellek sıfırlama (`zeroize`), PII/sır maskeleme, kiracı satır düzeyi izolasyon | `gitleaks` temizliği ve çapraz kiracı erişim reddi testi |
| **Denial of Service** | Ön-ayırma sınırları, jeton kovası hız sınırı, ayrıştırıcı derinlik tavanı | `cargo-fuzz` / AFL++ altında OOM ve sonsuz döngü sıfırlaması |
| **Elevation of Privilege** | En az yetki, `seccomp`/`Landlock`/`AppContainer`, `Kani` kanıtlı `unsafe` | Sandbox kaçış denemesi ve yetki matrisi sınır testleri |

### 6.2 Formal Doğrulama Yükümlülük Şablonu (`TLA+` / `Kani` / `Miri`)
Aşağıdaki kod sınıfları klasik birim testiyle onaylanamaz; formal kanıt veya UB doğrulaması zorunludur:

```rust
// Örnek Kani Sınırlı Model Kontrolü Kanıt Yükümlülüğü Şablonu
#[cfg(kani)]
#[kani::proof]
#[kani::unwind(16)]
fn proof_frame_slice_never_panics_or_overflows() {
    let buf: [u8; 128] = kani::any();
    let declared_len: usize = kani::any();
    // Güvenilmeyen uzunluk alanı her kombinasyonda panik üretmeden Err/Ok dönmelidir
    let _ = parse_untrusted_frame(&buf, declared_len);
}
```

- **Durum Makineleri:** Anahtar değişimi, oturum yenileme ve dağıtık kilit algoritmalarında `TLA+` `Safety` (hiçbir zaman iki düğüm aynı anda lider olamaz) ve `Liveness` (her istek sonlu adımda sonuçlanır) özellikleri kontrol edilir.
- **Donanım / RTL:** Gömülü kriptografik anahtar kasası ve sıfırlama mantığında `SymbiYosys` ile erişimsiz durum geçişmezliği kanıtlanır.

### 6.3 SLSA Level 3 ve Tedarik Zinciri Doğrulama Protokolü
1. Tüm bağımlılıklar tam kriptografik özetle kilitlenir; kayan dal veya etiket başvuruları `[P0]` bulgusudur.
2. Derleme boru hattı `CycloneDX` formatında makine-okunur SBOM üretir ve `osv-scanner` + `cargo-deny` kapısından geçirir.
3. Üretilen ikili ve kapsayıcı özetleri izole CI koşucusunda imzalanarak Sigstore şeffaflık kaydına işlenir.

### 6.4 İzole Laboratuvar Mor Takım Telemetri Zinciri
1. **Olay Kaynağı:** Windows'ta süreç oluşturma, bellek erişimi (`ProcessAccess`), imaj yükleme ve DNS olaylarını kapsayan sertleştirilmiş `Sysmon` profili; Linux'ta `eBPF` LSM ve sistem çağrısı izleme noktaları.
2. **Kural ve İmza:** Davranışsal zincirler için satıcı-bağımsız `Sigma` kuralı, bellek içi veya diskteki ikili örüntüler için yüksek performanslı `YARA-X` kuralı.
3. **Adli Doğrulama:** Laboratuvar senaryosu sonrası üretilen EVTX kayıtları `Hayabusa` ile taranır; çoklu uç nokta avcılık sorguları `Velociraptor` VQL paketleriyle doğrulanır ve yanlış pozitif oranı `< %1` altında mühürlenir.

