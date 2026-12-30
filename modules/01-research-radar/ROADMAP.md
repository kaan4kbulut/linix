# CORE-01: Derin Araştırma ve Teknoloji Radarı — Mühendislik Yol Haritası

Bu belge, Linix Computer mühendislik organizasyonunda teknik bilgi doğrulamasını, standart takibini, tedarik zinciri güvenliğini ve `/usr/share/radar/` teknoloji yaşam döngüsü yönetimini düzenleyen `L2` referans yol haritasıdır.

---

## 1. Uçtan Uca Araştırma ve Radar Yaşam Döngüsü Aşamaları

1. **Faz 1 — Sinyal Yakalama ve Problem Sınırlandırma:**
   - Donanım, çekirdek, ağ veya uygulama katmanlarında ortaya çıkan yeni ihtiyaçlar ya da mevcut darboğazlar net ve yanlışlanabilir bir araştırma hipotezine dönüştürülür.
   - Değerlendirme kriterleri (p99 gecikme, bellek ayak izi, güç tüketimi, bellek güvenliği, lisans uyumu, çıkış maliyeti) önceden ağırlıklandırılır.
2. **Faz 2 — Birincil Kaynak Kazısı (Zero-Hallucination Retrieval):**
   - Kütüphane ve çerçeve API imzaları `context7` MCP köprüsünden sürüm sabitlenerek çekilir.
   - Protokol ve donanım davranışları IETF RFC dizinleri, IEEE/JEDEC/RISC-V resmi şartnameleri, hakemli sistem konferansı bildirileri (OSDI, SOSP, ISCA, MICRO, USENIX) ve etiketli kaynak kod depolarından doğrulanır.
3. **Faz 3 — Tedarik Zinciri, CVE ve Lisans Denetimi:**
   - Aday teknolojinin SBOM (Yazılım/Donanım Malzeme Listesi) ve geçişli bağımlılık ağacı çıkarılır.
   - OSV ve NVD zafiyet geçmişi, kritik açık kapatma süresi (MTTR), geliştirici dağılımı (bus factor) ve SPDX lisans uyumluluğu denetlenir.
4. **Faz 4 — Çıkış Maliyeti (Lock-in) ve Sınır Kapsülleme Analizi:**
   - Seçilen aracın veri şemasına ve iş mantığına ne ölçüde sızdığı ölçülür.
   - Açık protokol veya ince bir adaptör arayüzü arkasında izole edilip edilemeyeceği ve olası bir ikame göçünün mühendislik gün maliyeti hesaplanır.
5. **Faz 5 — Thoughtworks Halkası Sınıflandırması (`Adopt / Trial / Assess / Hold`):**
   - Kanıt dosyası puanlanarak teknoloji dört çeyrekten ve dört olgunluk halkasından birine yerleştirilir.
6. **Faz 6 — `/usr/share/radar/` Yayımı ve Periyodik Yeniden Denetim:**
   - Onaylanan radar girdisi `/usr/share/radar/` dizinine işlenir; her kayda en fazla 180 günlük yeniden doğrulama vadesi (`review_due_date`) atanarak bilgi bayatlaması engellenir.

---

## 2. Teknoloji İstihbaratı Akış Diyagramı ve Radar Çeyrekleri

```mermaid
flowchart LR
    Q["Teknik Soru veya Aday Bileşen"] --> P1["Birincil Kaynak Taraması (context7 + RFC + ISA + Makale)"]
    P1 --> P2["Kaynak Kod, CVE ve SPDX Lisans Denetimi"]
    P2 --> P3["Çıkış Maliyeti ve Lock-in Hesabı"]
    P3 --> RING{"Radar Halkası Kararı"}
    RING -->|"Üretim Varsayılanı"| ADOPT["Adopt: Doğrudan Mimari Kullanım"]
    RING -->|"Kontrollü Pilot"| TRIAL["Trial: ADR Kayıtlı Sınırlı Kapsam"]
    RING -->|"Ar-Ge İzolasyonu"| ASSESS["Assess: Yalnızca İzole Prototip"]
    RING -->|"Riskli veya Eskimiş"| HOLD["Hold: Yeni Kullanım Yasak ve Göç Planı"]
    ADOPT --> STORE["/usr/share/radar/ Bilgi Tabanı Güncellemesi"]
    TRIAL --> STORE
    ASSESS --> STORE
    HOLD --> STORE
```

### Radar Çeyrekleri ve Kapsam Haritası

| Radar Çeyreği (`/usr/share/radar/`) | Kapsadığı Mühendislik Öğeleri | Örnek Linix Kayıtları |
| :--- | :--- | :--- |
| **`techniques`** | Mimari desenler, doğrulama metodolojileri, protokol yaklaşımları | SVA Formal Doğrulama, Contract-First DAG, Sıfır Kopya IPC, Red-Green TDD |
| **`platforms`** | Donanım mimarileri, açık PDK'lar, çekirdek alt sistemleri, çalışma ortamları | RISC-V RV64GC, SkyWater SKY130, Linux `io_uring`, Coreboot, WireGuard |
| **`tools`** | Derleyiciler, EDA/ECAD araçları, statik analizörler, güvenlik tarayıcıları | Verilator, Yosys, OpenROAD, SymbiYosys, KiCad 9, Ngspice, `cargo-deny` |
| **`languages-and-frameworks`** | Programlama dilleri, HDL üreticileri, çalışma zamanı kütüphaneleri | Rust 2024, `#![no_std]` Embassy, SystemVerilog, SpinalHDL, Cap'n Proto |

### Nicel Çıkış Maliyeti (Lock-in) Değerlendirme Matrisi

| Değerlendirme Ekseni | Düşük Risk (`Adopt` Adayı) | Orta Risk (`Trial` + Adaptör Şartı) | Yüksek Risk (`Assess` veya `Hold`) |
| :--- | :--- | :--- | :--- |
| **Veri ve Kayıt Formatı** | Açık standart (SQLite, Parquet, GDSII, Gerber, JSON/TOML) | Belgelendirilmiş ancak tek araca özgü şema | Şifreli veya belgelenmemiş kapalı ikili format |
| **Protokol ve Arayüz** | IETF RFC / IEEE / standart C ABI / AXI4 uyumlu | Özel SDK gerektirir ancak ince trait ile sarılabilir | İş mantığının tamamına yayılan özel çalışma zamanı |
| **Araç Zinciri Özgürlüğü** | Tam açık kaynak, çevrimdışı ve deterministik derlenebilir | Açık çekirdek (open-core), yerel CLI ile çalışır | Yalnızca bulut SaaS hesabı veya donanım dongle ile çalışır |
| **Tahmini Göç Süresi** | `<= 2 mühendislik günü` | `3 - 10 mühendislik günü` | `> 1 ay` mimari yeniden yazım |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Radar Yaklaşımı |
| :--- | :--- | :--- | :--- |
| **Zafiyet ve Tedarik Zinciri (SCA)** | `OSV-Scanner`, `cargo-deny`, `cargo-audit`, `Trivy`, `Grype` | Snyk Enterprise, Synopsys Black Duck, Veracode SCA | Derleme kapısında sıfır telemetrili `cargo-deny` ve açık `OSV` veritabanı entegrasyonu. |
| **SBOM ve Lisans Uyumluluğu** | `Syft`, `SPDX`, `CycloneDX`, `REUSE`, `scancode-toolkit` | FOSSA Enterprise, Flexera Code Insight | Her modül için deterministik `CycloneDX` / `SPDX` çıktısı ve izin verici lisans beyaz listesi. |
| **API ve Spesifikasyon Erişimi** | `context7`, Resmi RFC/ISA Git Depoları, `docs.rs` | Gartner / Forrester Analist Portalları, Kapalı Tedarikçi Bilgi Tabanları | Analist yorumu yerine doğrudan çalıştırılabilir kaynak kod ve birincil protokol şartnamesi. |
| **Akademik ve Standart Arşivi** | `arXiv`, `IETF Datatracker`, `RISC-V Specs`, `USENIX Open Access` | IEEE Xplore Kurumsal Abonelik, ACM Digital Library, ISO Mağazası | Açık standartların (`RISC-V`, `IETF`, açık erişim sistem makaleleri) birincil temel alınması. |
| **Teknoloji Radarı Yayımı** | `/usr/share/radar/` (TOML + Markdown + Statik SVG Üretici) | Thoughtworks Radar SaaS / Kurumsal İç Yönetişim Portalları | Yerel dosya sisteminde (`/usr/share/radar/`) sürüm kontrollü, çevrimdışı okunabilir ajan-uyumlu şema. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Araştırma ve Sağlık Kısıtları
- **Kanıt Tazelik Bütçesi:** Hızlı evrilen yazılım SDK'larında `180 gün`den eski radar kayıtları yeniden doğrulanmadan `Adopt` halkasında tutulamaz.
- **Bağımlılık Ağacı Tavanı:** Yeni önerilen bir kütüphane hedef ikiliye gereksiz yere `> 50` geçişli alt paket ekliyorsa alternatif ince çözümler veya standart kütüphane uygulaması zorunlu tutulur.
- **Kritik CVE Toleransı:** Yamalanmamış `CVSS >= 7.0` zafiyeti bulunan veya aktif bakımı `18 ay`dan uzun süredir durmuş (standartlaşmış saf matematiksel algoritmalar hariç) paketler `Hold` halkasına çekilir.
- **Çıkış Maliyeti Eşiği:** Çıkış maliyeti `Yüksek` (`> 1 ay` yeniden yazım) ölçülen hiçbir bileşen, açık bir soyutlama arayüzü ve `CORE-00` ADR onayı olmadan `Trial` veya `Adopt` alamaz.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **R0** | Birincil Kanıt Kapısı | Araştırma talebi | Her API/protokol iddiası resmi spesifikasyon bölümü, RFC numarası veya etiketli kaynak koda bağlanmış olmalı. |
| **R1** | Güvenlik ve Lisans Kapısı | Aday bileşen listesi | SPDX lisansı doğrulanmış, kritik açık CVE sayısı `0` ve geçişli bağımlılık ağacı çıkarılmış olmalı. |
| **R2** | Çıkış Maliyeti Kapısı | Mimari entegrasyon taslağı | Tedarikçi/çerçeve kilitlenme derecesi ve açık standart ikame yolu sayısallaştırılmış olmalı. |
| **R3** | Radar Sınıflandırma Kapısı | Tamamlanmış kanıt matrisi | Aday bileşen `Adopt`, `Trial`, `Assess` veya `Hold` halkalarından birine somut gerekçeyle atanmış olmalı. |
| **R4** | `/usr/share/radar/` Şema Kapısı | Radar güncelleme kaydı | Kayıt zorunlu meta verileri (`verified_version`, `spdx_license`, `exit_cost`, `review_due_date`) eksiksiz içermeli. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **İkincil Kaynak Zinciri (Echo-Chamber Research):**
  - *Belirti:* Resmi şartnameyi okumak yerine birbirinden kopyalanmış blog yazılarına güvenerek var olmayan derleyici bayrakları veya kaldırılmış API imzaları önermek.
  - *Koruma Bariyeri:* Her kod ve protokol önerisini `context7` veya resmi sürüm etiketli kaynak ağacıyla doğrula.
- **Popülerlik Güdümlü Seçim (Hype-Driven Selection):**
  - *Belirti:* Sosyal medya popülerliğine veya yıldız sayısına bakarak henüz üretimde kanıtlanmamış, kararsız API'li bir aracı doğrudan `Adopt` halkasına sokmak.
  - *Koruma Bariyeri:* Olgunlaşmamış yüksek potansiyelli araçları `Assess` halkasında izole tut; üretim onayı için pilot kanıtı iste.
- **Çıkış Maliyeti Körlüğü:**
  - *Belirti:* İlk kurulumu kolay görünen kapalı bir SDK'yı soyutlama sınırı koymadan çekirdek veri modeline gömüp tüm sistemi tek tedarikçiye kilitlemek.
  - *Koruma Bariyeri:* Radar değerlendirmesinde çıkış maliyetini ve açık standart ikamesini zorunlu kabul kriteri olarak puanla.
- **Lisans Zehirlenmesi:**
  - *Belirti:* Statik derlenen gömülü firmware veya izin verici kütüphane içine fark etmeden `AGPL-3.0` ya da kısıtlayıcı özel lisanslı geçişli bağımlılık sızdırmak.
  - *Koruma Bariyeri:* Her bağımlılık eklemesinde SPDX lisans ağacını `cargo-deny` veya SBOM tarayıcısıyla denetle.
- **Mezarlık Radar:**
  - *Belirti:* Bir kez yazılan `/usr/share/radar/` kayıtlarını yıllarca güncellemeyip güvenlik açığı birikmiş eski kütüphaneleri varsayılan standart olarak tutmak.
  - *Koruma Bariyeri:* `review_due_date` süresi dolan kayıtları otomatik yeniden inceleme kuyruğuna düşür.

---

## 6. `/usr/share/radar/` Dizin Mimarisi ve Kanıt Standartları

Linix sistemlerinde kurumsal teknoloji hafızası `/usr/share/radar/` altında çevrimdışı okunabilir, deterministik ve sürüm denetimli bir ağaçta yaşar:

```text
/usr/share/radar/
├── index.toml                        # Tum kayitlarin ozet dizini ve sema surumu
├── techniques/                       # Mimari, dogrulama ve protokol desenleri
│   ├── contract-first-dag.toml
│   └── sva-formal-verification.toml
├── platforms/                        # ISA, acik PDK, cekirdek ve ag platformlari
│   ├── riscv-rv64gc.toml
│   └── skywater-sky130.toml
├── tools/                            # Derleyici, EDA/ECAD ve guvenlik araclari
│   ├── verilator.toml
│   └── kicad-9.toml
└── languages-and-frameworks/         # Diller, HDL ureticileri ve calisma zamanlari
    ├── rust-2024.toml
    └── embassy-rs.toml
```

### Halka Geçiş ve Kanıt Atıf Kuralları
- **`Assess -> Trial` Geçişi:** En az bir izole prototipte hedef performans/alan bütçesinin ölçülmüş olması ve kritik CVE bulunmaması gerekir.
- **`Trial -> Adopt` Geçişi:** Üretim veya tam entegrasyon kapısında başarıyla doğrulanmış olması, çıkış maliyetinin kabul edilebilir sınırda kalması ve dokümantasyonun tamamlanması şarttır.
- **`Herhangi Bir Halka -> Hold` Geçişi:** Yamalanmamış yüksek şiddetli güvenlik açığı, kırıcı lisans değişimi (ör. açık kaynaktan kısıtlı ticari lisansa dönüş) veya üstün açık standart ikamesinin olgunlaşması durumunda derhal uygulanır.
- **Zorunlu Atıf Formatı:** Her kaydın `primary_sources` alanı doğrudan IETF RFC numarasını (`RFC 9000`), IEEE/JEDEC/RISC-V şartname sürümünü, DOI kimliğini veya resmi kaynak deposunun sürüm etiketini (`tag`) içermelidir.

