# HW-11: Yüksek Hızlı PCB, ECAD ve Gömülü Firmware — Mühendislik Yol Haritası

Bu belge; yüksek hızlı çok katmanlı PCB tasarımından sinyal/güç bütünlüğü (SI/PI) ve EMI/EMC fiziğine, `#![no_std]` gömülü Rust firmware mimarisinden kart ayağa kaldırma (*board bring-up*), `Coreboot`/`UEFI` açılış zinciri ve `DeviceTree`/`ACPI` donanım sözleşmelerine uzanan uçtan uca `L2` mühendislik yol haritasıdır.

---

## 1. Uçtan Uca ECAD, Bring-Up ve Firmware Yaşam Döngüsü Aşamaları

1. **Faz 1 — Sistem Blok Diyagramı, Güç Ağacı ve Pin Bütçeleme:**
   - `HW-10` silikon/SoC pin haritası, G/Ç gerilim alanları (`1.0V`, `1.8V`, `3.3V`), güç açılış/kapanış sıralaması (power sequencing), saat jitter bütçesi ve termal dağılım zarfı kilitlenir.
   - Yüksek hızlı arayüzlerin (`USB3`, `PCIe`, `RGMII/SGMII`, `MIPI`, `DDR4/LPDDR4`) hat bütçeleri ve sonlandırma stratejileri belirlenir.
2. **Faz 2 — Analog/Güç Simülasyonu ve Hiyerarşik Şematik:**
   - Anahtarlamalı `Buck`/`Boost` ve düşük gürültülü `LDO` katları, PDN dekuplaj empedansı ve analog filtreler `Ngspice` üzerinde geçici rejim ve AC faz marjı analizinden geçirilir.
   - `KiCad 9` üzerinde ortogonal bağlantılı, test noktaları (`TP`), TVS/ESD korumaları, akım şöntleri ve SWD/JTAG/UART başlıkları eksiksiz şematik oluşturulur.
3. **Faz 3 — Empedans Kontrollü Yığın ve Yüksek Hızlı PCB Yönlendirme:**
   - Üretici laminat parametrelerine (`FR-4` yüksek $T_g$, `Isola` veya düşük kayıplı `Megtron`) göre katman kalınlıkları ve kontrollü empedans kuralları tanımlanır.
   - Kesintisiz referans düzlemleri, diferansiyel uzunluk/faz eşleştirme, düşük endüktanslı dekuplaj via yerleşimi ve EMI dikiş kafesi tamamlanarak `IPC-2581` / `Gerber X2` / `STEP` üretim paketi çıkarılır.
4. **Faz 4 — `#![no_std]` Gömülü Firmware ve Gerçek Zamanlı Sürücüler:**
   - `Embassy` asenkron Rust yürütücüsü (veya mevcut C/RTOS ekosisteminde Zephyr/FreeRTOS) üzerinde sıfır dinamik tahsisli, çift tamponlu DMA tabanlı çevre birimi sürücüleri, donanım bekçi köpeği (watchdog) ve kriptografik imzalı A/B güncelleme akışı kodlanır.
5. **Faz 5 — Platform Açılış Zinciri (`BootROM` -> `Coreboot` / `UEFI`) ve Donanım Sözleşmesi:**
   - Sıfırlama vektöründen itibaren `BootROM`, erken saat/DRAM eğitimi (`SPL`/`FSBL`) ve sistem başlatıcısı (`Coreboot`/`Libreboot` açık hızlı açılış veya `UEFI EDK II` standart arayüzü) yapılandırılır.
   - İşletim sistemi çekirdeğine aktarılacak donanım topolojisi **DeviceTree** (`.dts`/`.dtb`) veya **ACPI** (`DSDT`/`SSDT` AML) tablolarıyla mühürlenir.
6. **Faz 6 — Deterministik Kart Ayağa Kaldırma (Board Bring-Up) ve Ön-Uyumluluk:**
   - İlk prototip kartta enerjisiz kısa devre kontrolü, akım sınırlı kademeli enerji verme, osiloskop ile ray dalgalanma/göz diyagramı ölçümü, `probe-rs` üzerinden donanım-içinde-döngü (HIL) testleri ve yakın alan EMI prob taraması yürütülür.

---

## 2. ECAD-Firmware-Boot Akış Diyagramı ve Referans PCB Yığınları

```mermaid
flowchart LR
    SOC["HW-10 Silikon / SoC Pin ve Güç Sözleşmesi"] --> SPICE["Ngspice Güç Katı ve PDN Simülasyonu"]
    SPICE --> SCH["KiCad 9 Hiyerarşik Şematik ve ERC Kapısı"]
    SCH --> PCB["Çok Katmanlı SI/PI Yönlendirme, DRC ve 3B STEP"]
    PCB --> FAB["Üretim Çıktısı (IPC-2581 / Gerber X2 / BOM / CPL)"]
    FAB --> BRING["Kart Ayağa Kaldırma (Güç Sıralaması + Saat + SWD/JTAG)"]
    SOC --> FW["no_std Gömülü Firmware (Embassy Rust / probe-rs / defmt)"]
    FW --> BRING
    BRING --> BOOT["Platform Açılışı (BootROM -> Coreboot / UEFI EDK II)"]
    BOOT --> HWDESC["Çekirdek Sözleşmesi (DeviceTree .dtb / ACPI AML)"]
```

### Referans Çok Katmanlı PCB Yığın (Stackup) Mimarileri

| Katman Sayısı | Önerilen Katman Dizilimi (Üstten Alta) | SI / PI ve Dönüş Akımı Karakteristiği | Hedef Uygulama Sınıfı |
| :--- | :--- | :--- | :--- |
| **4 Katman** | `L1: Sinyal+Bileşen` / `L2: Kesintisiz GND` / `L3: PWR+GND Dolgu` / `L4: Sinyal` | Dış katman microstrip hatlar yakın `GND`/`PWR` düzlemine referanslanır; yüksek hızlı izler `L1`'de tutulur. | `#![no_std]` MCU kartları, sensör düğümleri, USB FS/HS, CAN-FD |
| **6 Katman** | `L1: Hızlı Sinyal` / `L2: GND` / `L3: İç Sinyal` / `L4: PWR` / `L5: GND` / `L6: Sinyal` | `L1`, `L3` ve `L6` sinyallerinin tamamı doğrudan bitişik düzleme kupledir; `L4-L5` sıkı düzlem kapasitansı sunar. | Linux SoM taşıyıcıları, Gigabit Ethernet, USB 3.x, MIPI CSI/DSI |
| **8–10 Katman** | `Sinyal - GND - Stripline1 - GND - PWR1 - PWR2 - GND - Stripline2 - GND - Sinyal` | Çift `GND` arasına gömülü simetrik stripline kanallarıyla çapraz konuşma (crosstalk) ve ışıma minimuma iner. | `DDR4`/`LPDDR4` bellekli SBC, `PCIe Gen3/4`, çok raylı RISC-V/x86 anakart |

### Platform Açılış Zinciri ve Donanım Tanım Sözleşmeleri

| Sistem Katmanı | Açık ve Gömülü Yol (`RISC-V` / `ARM` / Özel Kart) | Standart Sunucu ve Masaüstü Yolu (`x86-64` / Kurumsal ARM) | Sözleşme Doğrulama Aracı |
| :--- | :--- | :--- | :--- |
| **Erken Başlatma** | Maskeli `BootROM` -> `SPL` / `U-Boot` veya `Coreboot` `romstage` (DRAM Init) | `BootROM` / Güvenlik Çekirdeği -> `Coreboot` veya `UEFI SEC/PEI` aşaması | Erken UART izi + JTAG bellek testi |
| **Çalışma Zamanı Hizmeti** | `OpenSBI` (RISC-V M-mode) veya `TF-A` (ARM EL3) | `Coreboot` (`ramstage` + `LinuxBoot`/SeaBIOS) veya `TianoCore EDK II DXE/BDS` | Açılış süresi ve PMP/SMM kilidi denetimi |
| **Donanım Topoloji Tanımı** | **DeviceTree** (`.dts` kaynak -> `.dtb` ikili ağacı, statik donanım beyanı) | **ACPI** (`DSDT`/`SSDT` ASL kaynak -> AML bayt kodu, güç/termal olay yönetimi) | `dtc` + `dt-validate` (YAML şema) / `iasl` |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **Şematik ve PCB Tasarımı (ECAD)** | `KiCad 9` (`kicad-cli`, Python IPC, STEP) | Altium Designer, Cadence Allegro / OrCAD, Siemens Xpedition | 12 katmana ve yüksek hızlı DDR/PCIe kartlara kadar `KiCad 9` metin tabanlı `git diff` ve CI gücüyle birincildir. |
| **Analog ve Güç Simülasyonu** | `Ngspice`, `Xyce` | Cadence PSpice, Analog Devices LTspice, Keysight ADS | CI boru hattında toplu (`-b`) koşturulabilen ve `.meas` ile otomatik sınır denetleyen `Ngspice` standarttır. |
| **EM, SI ve PI Alan Çözücüleri** | `openEMS` (FDTD), `FasterCap` / `FastHenry` | Ansys HFSS / SIwave, Keysight PathWave ADS, Cadence Sigrity | Çoklu GHz SerDes via geçişlerinde `openEMS` veya lisanslı 3B çözücü ile `.s4p` Touchstone modeli doğrulanır. |
| **Gömülü Firmware ve RTOS** | `Rust (#![no_std], Embassy, RTIC)`, `Zephyr RTOS`, `FreeRTOS` | Green Hills INTEGRITY, Wind River VxWorks, IAR / Keil MDK | Derleme zamanı bellek ve eşzamanlılık güvenliğiyle `#![no_std]` `Embassy` Rust yeni kartlarda varsayılandır. |
| **Programlama ve Hata Ayıklama** | `probe-rs`, `defmt`, `OpenOCD`, `GDB` | Lauterbach TRACE32, SEGGER Ozone / J-Link Pro | Sıfır string biçimlendirme yüklü `defmt` + `probe-rs` ikilisi otomatik HIL testlerinde doğrudan kullanılır. |
| **Platform Firmware ve BIOS** | `Coreboot`, `Libreboot`, `LinuxBoot`, `U-Boot`, `OpenSBI` | AMI Aptio, InsydeH2O, Kapalı Tedarikçi UEFI İkilileri | Tam kaynak denetlenebilirliği ve milisaniye mertebesinde hızlı açılış için `Coreboot` + `OpenSBI` tercih edilir. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal SI, PI ve Gömülü Sistem Kısıtları
- **Empedans ve Skew Toleransı:** Kontrollü empedans izleri hedef değerin (`50` / `90` / `100 Ohm`) `±%10` bandında üretilmeli; yüksek hızlı diferansiyel çift içi uzunluk farkı (intra-pair skew) `< 0.15 mm` olmalıdır.
- **Güç Rayı Kararlılığı ve Faz Marjı:** Çekirdek besleme raylarında statik+dinamik toplam gerilim sapması `±%3`, anahtarlamalı regülatör kontrol döngüsü faz marjı `>= 45°` ve kazanç marjı `>= 10 dB` olmalıdır.
- **Firmware Bellek ve Kesme Bütçesi:** Üretim `#![no_std]` ikilisi statik Flash ve SRAM kapasitesinin en fazla `%80`'ini tüketmeli; yüksek öncelikli donanım ISR çalışma süresi `< 5 µs` altında kalmalıdır.
- **Termal Marj:** Sürekli tam yük altında hiçbir güç anahtarı veya işlemci bağlantı sıcaklığı ($T_J$) katalog üst sınırının `%80`'ini aşmamalıdır.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **E0** | Güç ve SPICE Kapısı | Güç ağacı ve regülatör şeması | `Ngspice` geçici yük ve kararlılık simülasyonları gerilim/faz marjı bütçesi içinde. |
| **E1** | Şematik ERC Kapısı | Tamamlanmış `KiCad 9` şematiği | `kicad-cli sch erc --exit-code-violations` çıkış kodu `0`, tanımsız güç pini yok. |
| **E2** | PCB DRC ve ECAD-MCAD Kapısı | Yönlendirilmiş çok katmanlı PCB | `kicad-cli pcb drc` çıkış kodu `0`, dönüş viaları tam ve `STEP` mekanik zarf doğrulandı. |
| **E3** | Firmware Derleme ve Bütçe Kapısı | `#![no_std]` Rust / C kaynak kodu | `cargo clippy -- -D warnings` sıfır uyarı, sıfır `unwrap` paniği, RAM/Flash `<= %80`. |
| **E4** | Açılış ve Sözleşme Kapısı | `.dts` / `ASL` + Bring-up betiği | `dtc`/`dt-validate` veya `iasl` sıfır hata; SWD/JTAG, saat, güç sırası ve konsol doğrulandı. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Yarıklı Toprak Düzlemi Üzerinden Yüksek Hız Geçirmek:**
  - *Fiziksel Etki:* Altındaki `GND` düzlemi başka bir izle yarılmış diferansiyel çiftin MHz/GHz dönüş akımı geniş bir halkaya zorlanır; empedans sıçrar ve kart güçlü bir EMI antenine dönüşür.
  - *Önlem:* Yüksek hızlı katmanların altındaki `GND` düzlemini asla bölme; katman geçişlerinde sinyal viasından `<= 1.5 mm` uzağa dönüş dikiş viası koy.
- **Uzaktaki Süs Dekuplaj Kapasitörü:**
  - *Fiziksel Etki:* Dekuplaj kapasitörünü entegre güç pininden uzağa veya ince uzun izlerle bağlamak seri döngü endüktansını artırarak yüksek frekanslı anahtarlama akımı talebinde kapasitörü işlevsiz bırakır.
  - *Önlem:* En küçük paketli (`0201`/`0402`) kapasitörü doğrudan BGA/QFN pininin dibine en kısa via çiftiyle bağla.
- **Hata Ayıklama Körlüğü (Zero-Testpoint Board):**
  - *Fiziksel Etki:* İlk revizyonda güç raylarına, `POR_N` sıfırlama hattına, `SWD/JTAG` ve erken `UART` konsoluna erişilebilir test noktası koymamak ilk kart açılmadığında teşhisi imkansızlaştırır.
  - *Önlem:* Her güç rayına, saat/reset sinyaline ve hata ayıklama portuna yakın toprak iğneli erişilebilir test pedleri yerleştir.
- **Bloklayan ve Panikleyen Kesme İşleyicisi (ISR):**
  - *Yazılım Etkisi:* ISR içinde meşgul bekleme (busy-wait) çalıştırmak veya `unwrap()` ile paniklemek gerçek zamanlı kontrol döngüsünü ve DMA akışını kilitler.
  - *Önlem:* ISR içinde yalnızca donanım bayrağını temizleyip `AtomicWaker` / kanal sinyali gönder; asıl işlemi `Embassy` görevinde yürüt.
- **Çekirdeğe Sabit Kodlanmış Donanım Adresleri:**
  - *Yazılım Etkisi:* Pin çoklama (pinmux), kesme numaraları ve MMIO taban adreslerini `DeviceTree` veya `ACPI` sözleşmesi yerine doğrudan sürücü kodunun içine gömmek kart revizyonlarında kırılgan çatallanma yaratır.
  - *Önlem:* Sürücüyü platformdan bağımsız yaz; tüm kart topolojisini şema doğrulamalı `.dts` veya `ACPI` tablosundan bağla.

---

## 6. Laboratuvar Bring-Up Protokolü ve Üretim Sign-Off Paketi

### 6 Aşamalı Fiziksel Kart Ayağa Kaldırma Matrisi

| Sıra | Laboratuvar Aşaması | Ölçüm Ekipmanı | Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **1** | **Empedans ve Kısa Devre Denetimi** | Multimetre, TDR Kupon Okuyucu | Tüm raylarda `GND` kısa devresi yok; PCB kenar kuponu empedansı `±%10` içinde. |
| **2** | **Akım Sınırlı Güç Sıralaması** | Programlanabilir PSU, 4 Kanallı Osiloskop | Sıralı ray yükselişi monotonik, aşırı yükselme (overshoot) `< %5`, boşta akım nominal. |
| **3** | **Saat ve Sıfırlama Doğrulaması** | Aktif Düşük Kapasitanslı Prob | Kristal/PLL frekans hatası `< 50 ppm`, `POR_N` tüm raylar oturduktan sonra temiz kalkıyor. |
| **4** | **SWD/JTAG ve Erken Seri Konsol** | `probe-rs` Uyumlu Hata Ayıklayıcı, Logic Analyzer | Çekirdek `IDCODE` okundu, Flash yazma/doğrulama hatasız, `defmt`/UART açılış izi alındı. |
| **5** | **Bellek ve Yüksek Hızlı G/Ç Stresi** | Yüksek Bant Genişlikli Osiloskop, HIL Betiği | DRAM/SRAM bit-hata oranı `0`, SPI/Ethernet/USB DMA döngü testinde paket kaybı `0`. |
| **6** | **Termal ve Yakın Alan EMI Taraması** | Termal Kamera, H-Alan Yakın Alan Probu | Tam yükte sıcak nokta `< %80 T_J_max`, yarıklı düzlem kaynaklı dar bant ışıma tepeciği yok. |

### Standart Fabrikasyon ve Teslim Dizin Yapısı

Üretime gönderilen her kart sürümü aşağıdaki eksiksiz ve otomatik üretilmiş dosya ağacını içerir:

```text
release/hw-revA/
├── ipc2581/board_revA.xml            # Tek dosyada tam yigin, ag, bakir ve bilesen verisi
├── gerber_x2/                        # Bakir, maske, serigrafi ve delik dosyalari (.gbr / .drl)
├── mcad/board_revA.step              # Tum 3B bilesen modelleri gomulu mekanik dogrulama paketi
├── assembly/                         # Uretici uyumlu BOM (.csv) ve Pick-and-Place CPL (.csv)
├── sim/pdn_transient_report.txt      # Ngspice guc ve dalgalanma dogrulama ciktisi
└── firmware/                         # Imzali no_std ikili (.elf/.bin) ve derlenmis board.dtb
```

