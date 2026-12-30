# CORE-00: Baş Mimar ve DAG Orkestratörü — Mühendislik Yol Haritası

Bu belge, Linix Computer sistem mimarisinin silikon RTL katmanından işletim sistemi çekirdeğine, dağıtık ağ protokollerinden kullanıcı arayüzüne kadar tüm modülleri tek bir deterministik mühendislik disipliniyle yöneten `L2` referans kılavuzudur.

---

## 1. Uçtan Uca Mimari Yaşam Döngüsü Aşamaları

1. **Faz 0 — Problem Çerçeveleme ve Fiziksel Bütçeleme:**
   - İşlevsel gereksinimler; işlem hacmi (RPS / GB/s), p99 kuyruk gecikmesi, bellek tavanı, termal/güç zarfı (TDP) ve hata toleransı (SLO / MTBF) cinsinden sayısallaştırılır.
   - Hedef sistem nicel eşiklere göre `nano`, `growth` veya `hyperscale` ölçek profiline sabitlenir; profil dışı tüm spekülatif altyapı bileşenleri budanır.
2. **Faz 1 — Teknoloji Radarı ve Bağımlılık Denetimi:**
   - `01-research-radar` (`CORE-01`) ile koordineli olarak aday standartlar, protokoller, açık kaynak IP çekirdekleri ve kütüphaneler incelenir.
   - Çıkış maliyeti yüksek, geçişli bağımlılık ağacı şişkin veya `Hold` halkasındaki bileşenler tasarım uzayından elenir.
3. **Faz 2 — Arayüz Sözleşmesi Kilitleme (Contract-First):**
   - Donanım-yazılım sınırında yazmaç haritaları (`SystemRDL` / `SVD`) ve RTL `AXI4` / `TileLink` zamanlama diyagramları dondurulur.
   - Sistem ve ağ sınırında C/Rust ikili ABI düzenleri, yerel halka tampon (ring-buffer) IPC şemaları ve Protobuf / Cap'n Proto / ikili UDP paket çerçeveleri tek doğruluk kaynağında kilitlenir.
4. **Faz 3 — Ajan-Optimize ADR Kaydı:**
   - Tasarım tercihleri, etkilenen dizin ağaçları (`Etkilenen Yollar`) ve reddedilen alternatiflerin matematiksel elenme nedenleriyle (`Elenen Seçenekler ve Nedenleri`) kalıcı ADR belgelerine işlenir.
   - Çok ajanlı oturumlarda daha önce elenmiş hatalı yolların yeniden denenmesi (mimari sapma) bu kayıtlarla engellenir.
5. **Faz 4 — Atomik DAG Sentezi ve Paralel Worktree Dağıtımı:**
   - Uygulama işi, her biri en fazla 5 dosyayı kapsayan (`<= 5 dosya`), negatif sınırları (`Kapsam Dışı:`) çizilmiş çevrimsiz DAG düğümlerine bölünür.
   - Bağımsız düğümler izole `git worktree` dallarında uzman modüllere dosya çakışmasız paralel dağıtılır.
6. **Faz 5 — Topolojik Entegrasyon ve Sistem Değişmezlik Kapısı:**
   - Tamamlanan iş dalları DAG topolojik sırasıyla birleştirilir; çapraz modül sözleşme testleri, statik analiz, formal doğrulama ve performans bütçesi kapıları çalıştırılır.

---

## 2. Mimari Orkestrasyon Akış Diyagramı ve Ölçek Matrisi

```mermaid
flowchart TD
    REQ["Sistem Gereksinimi ve Fiziksel Kısıtlar"] --> SCALE["Ölçek Profili Seçimi (nano / growth / hyperscale)"]
    SCALE --> RADAR["CORE-01 Teknoloji Radarı ve Kısıt Doğrulaması"]
    RADAR --> CONTRACT["Dalga 0: API / ABI / RTL / Netcode Sözleşme Kilidi"]
    CONTRACT --> ADR["Ajan-Optimize ADR (Etkilenen Yollar + Elenen Seçenekler)"]
    ADR --> DAG["Atomik DAG Ayrıştırma (<= 5 Dosya ve Kapsam Dışı Sınırı)"]
    DAG --> W1["Worktree A: Silikon ve ECAD (HW-10 / HW-11)"]
    DAG --> W2["Worktree B: Sistem ve Çekirdek Katmanı"]
    DAG --> W3["Worktree C: Dağıtık Servis ve Arayüz Katmanı"]
    W1 --> GATE["Topolojik Birleştirme ve Sözleşme Doğrulama Kapısı"]
    W2 --> GATE
    W3 --> GATE
    GATE --> REL["Doğrulanmış Sistem Sürümü"]
```

### Ölçek Profilleri Sayısal Karar Matrisi

| Boyut | `nano` Profili | `growth` Profili | `hyperscale` Profili |
| :--- | :--- | :--- | :--- |
| **Hedef Ortam** | Gömülü MCU/FPGA, CLI, tek kart, yerel masaüstü | Tek güçlü sunucu, homelab mesh, orta ölçekli SaaS | Çok bölgeli küme, veri merkezi SoC / NoC dokusu |
| **İşlem / Trafik Zarfı** | `< 100 RPS` veya deterministik yerel döngü | `100 - 10.000 RPS`, `< 50 ms` p99 uçtan uca gecikme | `> 10.000 RPS`, yüksek bant genişlikli yatay akış |
| **Durum ve Depolama** | Statik SRAM tamponu, yerel dosya, gömülü SQLite (WAL) | PostgreSQL + okuma kopyası, tek süreç içi önbellek | Bölümlenmiş (sharded) depolama, Raft/Paxos mutabakat |
| **Süreç Topolojisi** | Tek statik ikili veya `#![no_std]` firmware | Keskin modül sınırlı monolit (Modular Monolith) | Durumsuz yatay kopyalar + olay güdümlü omurga |
| **İletişim Sözleşmesi** | Doğrudan fonksiyon çağrısı, MMIO CSR, DMA halkası | Süreç içi tip güvenli trait / yerel Unix soket / HTTP | Sürüm kilitli Cap'n Proto / gRPC / QUIC / AXI4 NoC |

### Katmanlar Arası Sözleşme Haritası

| Sınır Tipi | Tek Doğruluk Kaynağı Formatı | Zorunlu Sözleşme Unsurları |
| :--- | :--- | :--- |
| **RTL <-> Firmware** | `SystemRDL` / `SVD` / Paketli SV Struct | Yazmaç ofseti, bit maskesi, erişim semantiği (`RW`/`RO`/`W1C`), sıfırlama değeri, saat bölgesi |
| **Çekirdek <-> Kullanıcı Alanı** | C ABI (`#[repr(C)]`), `ioctl` / `io_uring` şeması | Bellek hizalaması, sahiplik devri, hata numaraları (`errno`), sıfır kopya ömür sınırı |
| **İstemci <-> Sunucu / Netcode** | `Protobuf` / `Cap'n Proto` / Sabit İkili Çerçeve | Protokol sürüm baytı, sıra numarası, zaman aşımı, geri basınç (backpressure), idempotency |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Mimari Seçim Kuralı |
| :--- | :--- | :--- | :--- |
| **Arayüz ve Şema Sözleşmesi (IDL)** | `Protocol Buffers`, `Cap'n Proto`, `FlatBuffers`, `WebAssembly WIT`, `SystemRDL` | Kurumsal API Ağ Geçitleri, Özel EDA IP Paketleyicileri (Ticari IP-XACT) | Sıfır kopya ve deterministik bellek için `Cap'n Proto`/C ABI; donanım yazmaçları için `SystemRDL`. |
| **Mimari Modelleme ve ADR** | `Markdown Ajan-Optimize ADR`, `Mermaid`, `Structurizr DSL (C4)` | Sparx Enterprise Architect, Dassault MagicDraw / Cameo Systems Modeler | Kodla aynı depoda yaşayan, `git diff` ile denetlenebilir düz metin ADR ve `Mermaid` diyagramları. |
| **Paralel İzolasyon ve Yapı (Build) DAG** | `git worktree`, `Cargo`, `Bazel`, `Buck2`, `Just`, `Ninja` | Perforce Helix Streams, ClearCase, Özel Kurumsal ALM Orkestratörleri | Ajan izolasyonu için yerel `git worktree`; tekrarlanabilir hermetik derleme grafı için `Cargo`/`Bazel`. |
| **Politika ve Sözleşme Uyumluluk Denetimi** | `Buf`, `CUE`, `Open Policy Agent`, `cargo-semver-checks` | Ticari Mimari Yönetişim ve SOA Kayıt Platformları | CI kapısında kırıcı şema değişikliğini yakalayan `cargo-semver-checks`, `Buf` ve tip doğrulayıcılar. |
| **Resmi Sistem Spesifikasyonu** | `TLA+`, `Alloy 6`, `Lean 4` | Ticari Model Tabanlı Sistem Mühendisliği (MBSE) Doğrulayıcıları | Dağıtık mutabakat ve kilitlenme riski taşıyan durum makinelerinde kod öncesi `TLA+` / `Alloy` modeli. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Mimari Kısıt İlkeleri
- **Atomik Görev Genişliği:** Bir DAG düğümü en fazla `5` kaynak dosyayı değiştirebilir ve tek oturumluk bağlam penceresinde (`<= 25 tur`) doğrulanabilir olmalıdır.
- **Paralel Çakışma Bütçesi:** Eşzamanlı yürütülen görevler arasındaki yazılabilir dosya kesişimi tam olarak `0` olmalıdır (`Yazma(A) ∩ Yazma(B) = ∅`).
- **Gecikme ve Katman Bütçesi:** Her ek ağ sıçraması veya serileştirme sınırı uçtan uca gecikme bütçesinden düşülür; bütçenin `%15`'inden fazlasını tüketen soyutlama katmanı elenir.
- **Bağımlılık Bütçesi:** Standart kütüphane veya mevcut çalışma alanı ile `<= 50 satır` temiz kodla çözülebilen işlevler için yeni dış bağımlılık eklenemez.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **G0** | Ölçek ve Bütçe Kapısı | Ham sistem gereksinimi | `nano`/`growth`/`hyperscale` seçimi sayısal darboğaz hesabıyla kanıtlanmış olmalı. |
| **G1** | Sözleşme Kilidi Kapısı | `CORE-01` radar onayı | Tüm sınır tipleri, hata kodları, bit genişlikleri ve zamanlama kuralları tek kaynakta tanımlanmış olmalı. |
| **G2** | Ajan-Optimize ADR Kapısı | Kilitlenmiş sözleşme | ADR içinde `Etkilenen Yollar` ve en az 2 alternatifli `Elenen Seçenekler ve Nedenleri` bulunmalı. |
| **G3** | DAG Topoloji Kapısı | Kabul edilmiş ADR | Graf çevrimsiz (acyclic), her düğüm `<= 5 dosya`, `Kapsam Dışı:` tanımlı ve yazma kümeleri ayrık olmalı. |
| **G4** | Entegrasyon Bütünlük Kapısı | Worktree görev çıktıları | `git diff --check` hatasız, sözleşme uyumluluk testleri ve hedef modül derleme/lint kapıları yeşil olmalı. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Özgeçmiş Güdümlü Mimari (Resume-Driven Architecture):**
  - *Belirti:* Saniyede 20 istek alan veya tek kartta çalışan `nano` sisteme dağıtık mesaj kuyruğu, konteyner orkestratörü ve mikroservis ağları eklemek.
  - *Düzeltme:* Trafik ve durum hacmi tek düğüm sınırlarını zorlayana kadar keskin modül sınırlı monolit veya tek ikili mimaride kal.
- **Sözleşmesiz Paralel Kodlama:**
  - *Belirti:* Ortak veri yapıları ve hata kodları kilitlenmeden arka uç, ön uç ve firmware ajanlarını aynı anda başlatıp entegrasyonda uyumsuz arayüzlerle çarpışmak.
  - *Düzeltme:* Dalga-0 görevinde yalnızca paylaşılan sözleşme/IDL dosyasını kilitle; paralel kodlama dallarını bu taahhüt (commit) üzerinden çatalla.
- **Hayalet ADR (Gerekçesiz Karar Kaydı):**
  - *Belirti:* Yalnızca seçilen çözümü yazıp `Elenen Seçenekler ve Nedenleri` ile `Etkilenen Yollar` alanlarını boş bırakmak.
  - *Düzeltme:* Elenen her seçeneğin hangi sayısal kısıta (gecikme, RAM, lisans, donanım limiti) takıldığını açıkça kaydet.
- **Monolitik Görev Düğümü:**
  - *Belirti:* 20'den fazla dosyaya dokunan tek bir görev kartı açarak ajan bağlamını taşırmak ve yarım kalmış kırık durumlar üretmek.
  - *Düzeltme:* Her görevi dikey veya katmansal alt adımlara bölerek `<= 5 dosya` ve tek doğrulama komutu sınırına indir.
- **Paylaşılan Çalışma Ağacı Kirliliği:**
  - *Belirti:* Birden fazla yazma ajanını izole `git worktree` oluşturmadan aynı dizinde çalıştırarak yarış durumu ve dosya ezilmesi yaratmak.
  - *Düzeltme:* Her paralel yazma düğümüne adanmış bir `git worktree` dalı tahsis et ve topolojik kapı sırasıyla birleştir.

---

## 6. Çapraz Modül Orkestrasyon Protokolü ve Referans DAG Şeması

`CORE-00`, alt uzman modüllere görev devrederken aşağıdaki deterministik iş paketi sözleşmesini üretir. Hiçbir uygulayıcı modül bu şemada tanımlanan `touched_paths` kümesinin dışına çıkamaz:

```toml
[plan]
adr_id = "ADR-0042"
scale_profile = "growth"
contract_commit = "lock/axi4-mmio-v1"

[[waves]]
index = 0
description = "Paylasilan donanim-yazilim yazmac haritasi ve ABI kilidi"

[[waves.nodes]]
id = "DAG-00"
owner = "10-hw-silicon-rtl"
worktree = "wt/dag-00-csr-contract"
touched_paths = ["contracts/soc_csr.rdl", "contracts/soc_mmio.h"]
out_of_scope = "RTL veri yolu uygulamasi, PCB sematigi ve surucu mantigi"
gate_command = "git diff --check"

[[waves]]
index = 1
description = "Dosya cakismasiz paralel RTL ve gomulu surucu gelistirme"

[[waves.nodes]]
id = "DAG-01A"
owner = "10-hw-silicon-rtl"
depends_on = ["DAG-00"]
worktree = "wt/dag-01a-uart-rtl"
touched_paths = ["rtl/uart_ctrl.sv", "formal/uart_ctrl.sby"]
out_of_scope = "Firmware suruculeri, DeviceTree ve kart yerlesimi"
gate_command = "verilator --lint-only -Wall rtl/uart_ctrl.sv && sby -f formal/uart_ctrl.sby"

[[waves.nodes]]
id = "DAG-01B"
owner = "11-hw-embedded-ecad"
depends_on = ["DAG-00"]
worktree = "wt/dag-01b-uart-driver"
touched_paths = ["firmware/src/uart.rs", "firmware/board.dts"]
out_of_scope = "SystemVerilog RTL modulleri ve sentez betikleri"
gate_command = "cargo clippy --all-targets -- -D warnings"
```

