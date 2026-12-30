# HW-10: Silikon, VLSI ve Bilgisayar Mimarisi — Mühendislik Yol Haritası

Bu belge; yarı iletken fiziği ve fotolitografi kısıtlarından başlayarak açık komut kümesi (`RISC-V`) tasarımına, sentezlenebilir RTL geliştirmeye, matematiksel formal doğrulamaya, FPGA prototiplemeye ve açık PDK (`SKY130`, `GF180MCU`, `IHP SG13G2`) ile üretime hazır GDSII maske çıktısına uzanan uçtan uca `L2` silikon mühendisliği başvuru kılavuzudur.

---

## 1. Uçtan Uca Silikon ve VLSI Yaşam Döngüsü Aşamaları

1. **Faz 1 — Yarı İletken Fiziği, Litografi ve PDK Seçimi:**
   - CMOS anahtarlama gücü ($P_{\text{dinamik}} = \alpha C V_{DD}^2 f$), eşik altı sızıntı akımı, DUV (193 nm daldırmalı) ve EUV (13.5 nm) fotolitografi çözünürlük sınırları ile standart hücre kütüphanesi yoğunlukları analiz edilir.
   - Çok köşeli PVT (Süreç-Gerilim-Sıcaklık: `ss`, `tt`, `ff`) zarfına, analog/RF karma sinyal ihtiyacına ve MPW (Multi-Project Wafer) döküm maliyetine göre hedef PDK seçilir.
2. **Faz 2 — ISA Seçimi ve Mikro-Mimari Modelleme:**
   - Açık ve telifsiz `RISC-V` (`RV32IMAC` gömülü çekirdek, `RV64GC` Linux uyumlu uygulama işlemcisi, `RVV 1.0` vektör uzantısı, `M/S/U` ayrıcalık halkaları, `Sv39`/`Sv48` MMU, `PMP` bellek koruma) mimarisi; lisanslı `ARM` ve karmaşık kod çözmeli `x86-64` ile PPA (Güç-Performans-Alan) ekseninde kıyaslanır.
   - Boru hattı derinliği, dallanma öngörücü (TAGE / BTB), kesme denetleyicileri (`CLINT` / `PLIC` / `AIA`) ve çip üstü omurga (`AXI4`, `TileLink-UH`) çevrim-doğru modelle boyutlandırılır.
3. **Faz 3 — Sentezlenebilir RTL Tasarımı:**
   - `SystemVerilog`, `VHDL` veya üretici donanım dilleri (`Chisel`, `SpinalHDL`) ile tam sayı ALU, IEEE-754 uyumlu FPU, sistolik dizi tabanlı NPU/matris motoru, L1/L2 MESI önbellek denetleyicileri ve `DDR`/`HBM` PHY-kontrolcü arayüzleri (`DFI`) kodlanır.
   - SRAM makroları (`OpenRAM` veya dökümhane derleyicisi) ECC/eşlik (parity) korumalı tek/çift kapılı sarmalayıcılar arkasında soyutlanır.
4. **Faz 4 — Fonksiyonel Simülasyon ve Formal Doğrulama:**
   - `Verilator` ve `cocotb` ile rastgele kısıtlı testler ve altın ISA referans modeli (`Spike` / `Sail`) karşılaştırmalı co-simulation koşturulur.
   - `SVA` ve `SymbiYosys` ile kontrol makineleri, el sıkışma boru hatları ve hakemler (arbiters) üzerinde BMC ve `k-induction` kanıtları alınır; CDC (Saat Bölgesi Geçişi) ve LEC (`eqy`) kapatılır.
5. **Faz 5 — FPGA Prototipleme ve Ön-Silikon Ayağa Kaldırma:**
   - Tasarım FPGA dokusuna (`Yosys` + `nextpnr` veya yüksek kapasiteli kurumsal FPGA akışı) eşlenerek silikon dökümünden önce gerçek `BootROM`, `Coreboot`/`OpenSBI` ve Linux çekirdeği donanımda koşturulur.
6. **Faz 6 — RTL-to-GDSII Fiziksel Tasarım ve Tape-Out Sign-Off:**
   - `Yosys` mantık sentezi sonrasında `OpenROAD` / `OpenLane 2` üzerinde Floorplan, I/O halkası, PDN güç ızgarası, yerleştirme, CTS (Saat Ağacı Sentezi) ve yönlendirme tamamlanır.
   - Parazitik RC çıkarımı (PEX) ardından çok köşeli `OpenSTA` zamanlama kapanışı, IR-drop analizi, `Magic`/`KLayout` DRC, `Netgen` LVS ve son GDSII/OASIS maske doğrulaması gerçekleştirilir.

---

## 2. RTL-to-GDSII Silikon Akış Diyagramı ve Açık PDK Matrisi

```mermaid
flowchart TD
    ISA["ISA ve Mikro-Mimari Sözleşmesi (RISC-V + SystemRDL)"] --> RTL["Sentezlenebilir RTL (SystemVerilog / Chisel / SpinalHDL)"]
    RTL --> LINT["Statik Lint ve CDC Denetimi (Verilator -Wall)"]
    LINT --> FORMAL["SVA Formal Kanıt (SymbiYosys BMC ve k-Induction)"]
    LINT --> SIM["Çevrim-Doğru Co-Simulation (Verilator + cocotb + Spike)"]
    FORMAL --> SYNTH["Mantık Sentezi ve LEC (Yosys + eqy)"]
    SIM --> FPGA["FPGA Prototipleme (nextpnr / Ön-Silikon Yazılım Boot)"]
    SYNTH --> PNR["Fiziksel Tasarım: Floorplan, PDN, Place, CTS, Route (OpenROAD)"]
    PNR --> PEX["Parazitik RC Çıkarımı ve Çok Köşeli STA (OpenSTA)"]
    PEX --> SIGN["Fiziksel Sign-Off: DRC ve LVS (Magic + KLayout + Netgen)"]
    SIGN --> GDS["Üretime Hazır GDSII / OASIS Tape-Out Paketi"]
```

### Açık Kaynak PDK Karşılaştırma Matrisi (`Tape-Out` Hedefleri)

| PDK Özellikleri | `SkyWater SKY130` | `GlobalFoundries GF180MCU` | `IHP SG13G2` |
| :--- | :--- | :--- | :--- |
| **Süreç Düğümü** | `130 nm` CMOS (Hibrit 180 nm I/O) | `180 nm` CMOS MCU Süreci | `130 nm` SiGe BiCMOS |
| **Metal Yığını** | 1 Yerel Bağlantı (`li1`) + 5 Al/Cu Metal | 3 ila 6 Metal Katmanı (Kalın Üst Metal) | 5 İnce Al Metal + 2 Kalın Üst Metal (`TopMetal1/2`) |
| **Çalışma Gerilimi** | `1.8 V` çekirdek / `3.3 V - 5.0 V` I/O | `3.3 V` ve `5.0 V` doğal yüksek gürültü marjı | `1.2 V` çekirdek / `3.3 V` I/O |
| **Ayırt Edici Güç** | Zengin standart hücre kütüphanesi (`hd`, `hs`, `lp`) ve `OpenRAM` olgunluğu | Dayanıklı `5 V` endüstriyel/otomotiv MCU ve güç elektroniği uyumu | Yüksek hızlı dijital + yüksek $f_T$ SiGe HBT RF/mmWave entegrasyonu |
| **Tipik Saat Hedefi** | `50 - 150 MHz` SoC çekirdekleri | `25 - 80 MHz` dayanıklı gömülü denetleyici | `150 - 350+ MHz` dijital çekirdek ve GHz RF ön uç |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| VLSI / EDA Katmanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Mühendislik Değerlendirmesi |
| :--- | :--- | :--- | :--- |
| **Komut Kümesi (ISA)** | `RISC-V` (`RV32`/`RV64`, `RVV`, Özel Uzantılar) | `ARMv8/v9-A/M`, `x86-64` | Özel hızlandırıcı komut alanı ve sıfır telif maliyetiyle `RISC-V` birincil hedeftir. |
| **RTL ve Üretici HDL** | `SystemVerilog`, `Chisel`, `SpinalHDL`, `Amaranth` | `SystemVerilog`, `VHDL` (Kurumsal VIP Kütüphaneli) | Üst seviye sınırda standart `SystemVerilog`; parametrik veri yollarında `SpinalHDL`/`Chisel`. |
| **RTL Simülasyon** | `Verilator`, `Icarus Verilog`, `GHDL`, `cocotb` | Synopsys `VCS`, Cadence `Xcelium`, Siemens `Questa` | Çok iş parçacıklı C++ derleme hızıyla `Verilator`, çevrim-doğru regresyonda üstün verim sunar. |
| **Formal Doğrulama ve LEC** | `SymbiYosys (sby)`, `Bitwuzla`/`Z3`, `eqy` | Cadence `JasperGold`, Synopsys `VC Formal` / `Formality` | Protokol ve birim kontrol mantığında `SymbiYosys` sıfır lisans darboğazıyla matematiksel kanıt üretir. |
| **Mantık Sentezi ve STA** | `Yosys`, `ABC`, `OpenSTA` | Synopsys `Design Compiler` / `PrimeTime`, Cadence `Genus` / `Tempus` | `180 nm - 130 nm` açık PDK hedeflerinde `Yosys` + `OpenSTA` uçtan uca silikon doğrulanmıştır. |
| **Fiziksel Tasarım (P&R)** | `OpenROAD`, `OpenLane 2`, `OpenRAM` | Synopsys `IC Compiler II`, Cadence `Innovus` | İleri `<= 7 nm` FinFET/GAAFET kurumsal araç gerektirir; açık PDK MPW üretiminde `OpenROAD` esastır. |
| **DRC / LVS / Maske Sign-Off** | `Magic VLSI`, `KLayout`, `Netgen` | Siemens `Calibre`, Synopsys `IC Validator`, Cadence `Pegasus` | Dökümhane tasarım kuralları `KLayout` ve `Magic` kural güverteleriyle CI'da tam otomatik koşar. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Silikon Tasarım Kısıtları
- **Zamanlama Marjı (Slack Budget):** Parazitik RC çıkarımı sonrası en kötü PVT köşesinde kurulum marjı `Setup WNS >= 0.0 ns` (hedef saat periyodunun en az `%5` güvenlik payı ile) ve tüm köşelerde tutma marjı `Hold WNS >= 0.0 ns` olmalıdır.
- **Mantık Derinliği (FO4 Bütçesi):** Yüksek frekanslı boru hattı yazmaçları arasındaki kombinasyonel mantık derinliği `25 - 35 FO4` (Fan-Out-of-4) kapı gecikmesini aşmamalıdır.
- **Çekirdek Kullanım Yoğunluğu (Utilization):** Yönlendirme tıkanıklığını ve yerel IR düşümünü önlemek için başlangıç standart hücre yerleşim yoğunluğu `%55 - %70` aralığında sınırlandırılır.
- **Formal Kanıt Derinliği:** `SymbiYosys` BMC derinliği, doğrulanan modülün en uzun boru hattı veya FIFO derinliğinin en az `2x` katı saat çevrimini kapsamalıdır.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **S0** | RTL Lint ve Hijyen Kapısı | Sentezlenebilir RTL kodu | `verilator --lint-only -Wall` sıfır uyarı, sıfır örtük ağ ve sıfır istenmeyen `latch`. |
| **S1** | Formal ve CDC Kanıt Kapısı | SVA özellikleri + `.sby` | `SymbiYosys` `bmc`/`prove`/`cover` tam geçiş; tüm CDC sınırları 2-FF veya Gray-FIFO ile izole. |
| **S2** | Çevrim-Doğru Simülasyon Kapısı | Referans ISA altın modeli | `Verilator`/`cocotb` regresyonunda komut ve yazmaç izleri altın modelle `%100` bit-eşleşmeli. |
| **S3** | Sentez ve STA Kapanış Kapısı | PDK Liberty + `.sdc` kısıtları | `Yosys` kontrolü hatasız, `eqy` LEC eşdeğer, `OpenSTA` tüm PVT köşelerinde `WNS >= 0` ve `TNS == 0`. |
| **S4** | GDSII Fiziksel Sign-Off Kapısı | Yönlendirilmiş yerleşim + PEX | `Magic`/`KLayout` DRC `0` ihlal, `Netgen` LVS tam eşleşme, anten ve IR-drop sınırlar içinde. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Yazılım Zihniyetiyle RTL Yazmak:**
  - *Kök Neden:* Donanımın uzaysal eşzamanlı devre sentezlediğini göz ardı edip tek çevrimde geniş bölme/modulo veya açılan dev `for` ağacı kurarak kritik yolu patlatmak.
  - *Çözüm:* Ağır aritmetiği çok çevrimli boru hattına (pipelined) veya durum makinesine böl; her aşamada FO4 derinliğini ölç.
- **Kombinasyonel El Sıkışma Döngüsü:**
  - *Kök Neden:* `AXI` / `valid-ready` sınırında `m_valid` çıkışını `m_ready` girişinden kombinasyonel türetip iki modül bağlandığında sıfır gecikmeli sonsuz mantık halkası oluşturmak.
  - *Çözüm:* Skid-buffer veya yazmaç dilimi (register slice) kullanarak `valid` ve `ready` yollarını zamansal olarak ayır.
- **Çıplak Saat Bölgesi Geçişi (Raw CDC):**
  - *Kök Neden:* Asenkron iki osilatör arasında çok bitli sayaç veya veri otobüsünü doğrudan örnekleyerek yarı-kararlılık (metastability) ve veri bozulması yaratmak.
  - *Çözüm:* Tek bit kontrol bayraklarında 2-FF senkronizatör, çok bitli akışlarda Gray kodlu işaretçili asenkron FIFO zorunluluğu uygula.
- **Yalnızca Dalga Formu Bakarak Doğrulama:**
  - *Kök Neden:* Gözle birkaç VCD dalga formunu inceleyip FIFO tam dolu/boş sınırındaki eşzamanlı geri basınç hatalarını kaçırmak.
  - *Çözüm:* Tüm el sıkışma ve taşma değişmezlerini `SVA` ile kodlayıp `SymbiYosys` formal motoruna matematiksel olarak kanıtlat.
- **Elle Kapılanmış Saat Ağacı (Manual Clock Gating):**
  - *Kök Neden:* RTL içinde `assign gated_clk = clk & en;` yazarak glitch (iğne darbesi) ve saat çarpıklığı (clock skew) üretmek.
  - *Çözüm:* Yalnızca PDK standart kütüphanesindeki mandallı entegre saat kapılama (ICG) hücrelerini veya yazmaç etkinleştirme (`CE`) girişlerini kullan.

---

## 6. Donanım-Yazılım Sözleşmesi ve Referans STA Kısıt Disiplini

### `HW-10` <-> `HW-11` El Sıkışma Teslimatları
- **Yazmaç ve Kesme Sözleşmesi:** Tüm bellek eşlemeli çevre birimleri `4 KB` sayfa hizalı taban adreslerine yerleştirilir; kesme tetikleme tipi (seviye veya kenar duyarlı) ve `W1C` temizleme davranışı `SystemRDL` çıktısında kilitlenir.
- **DMA ve Önbellek Tutarlılığı:** Önbelleksiz (non-coherent) DMA kanallarında tampon hizalama boyutu (önbellek satırı `64 Byte`) ve yazılım önbellek temizleme/geçersiz kılma (`CBO.CLEAN` / `CBO.INVAL`) sırası açıkça belgelenir.
- **Pin ve Pad Çerçevesi:** I/O sürücü akımı (mA), dahili çekme direnci, Schmitt-trigger histerezisi ve ESD hücre gereksinimleri `HW-11` PCB şematik ekibine pin tablosu olarak teslim edilir.

### Referans `OpenSTA` Zamanlama Kısıt Şablonu (`.sdc`)

Açık PDK sentez ve fiziksel tasarım akışında hiçbir saat veya G/Ç portu kısıtsız bırakılamaz:

```tcl
# Referans 100 MHz Sistem Saati (10.0 ns Periyot)
create_clock -name clk_core -period 10.0 [get_ports clk_i]

# Saat Belirsizligi (Jitter + CTS Marj Payi) ve Gecis Sinirlari
set_clock_uncertainty -setup 0.35 [get_clocks clk_core]
set_clock_uncertainty -hold  0.15 [get_clocks clk_core]
set_max_transition 0.75 [current_design]

# Dis G/C Zamanlama Butcesi (%30 Dis Kart Payi)
set_input_delay  -clock clk_core -max 3.0 [get_ports {data_i[*] valid_i}]
set_input_delay  -clock clk_core -min 0.5 [get_ports {data_i[*] valid_i}]
set_output_delay -clock clk_core -max 3.0 [get_ports {data_o[*] ready_o}]
set_output_delay -clock clk_core -min 0.5 [get_ports {data_o[*] ready_o}]

# Izole CDC Senkronizatorleri Icin Asenkron Saat Gruplari
# Yalnizca 2-FF ve Gray-FIFO sinirlarina uygulanir; genis veri yolunda yasaktir
set_clock_groups -asynchronous -group [get_clocks clk_core] -group [get_clocks clk_io]
```

