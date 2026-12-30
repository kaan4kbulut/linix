---
name: linix-11-hw-embedded-ecad
description: "KiCad 9 ile yüksek hızlı çok katmanlı PCB tasarımı, Ngspice SI/PI doğrulaması, no_std Embassy Rust firmware geliştirme ve Coreboot/DeviceTree bring-up kılavuzu."
---

# Operasyonel Beceri: Yüksek Hızlı PCB, ECAD ve Gömülü Firmware (HW-11)

Bu beceri; yüksek hızlı elektronik kart tasarımından (`KiCad 9`), güç/sinyal bütünlüğü simülasyonuna (`Ngspice`), `#![no_std]` gömülü Rust firmware kodlamasından kart ayağa kaldırma ve `Coreboot`/`UEFI` + `DeviceTree`/`ACPI` teslimine kadar deterministik uygulama adımlarını içerir.

## Adım 1: Güç Dağıtım Ağı (PDN) ve `Ngspice` Doğrulaması

Şematik dondurulmadan önce her güç rayını (`VDD_CORE`, `VDD_IO`, `VDD_DDR`, `VBUS`) nicel olarak doğrula:

1. **Buck / LDO Boyutlandırma:** Maksimum sürekli ve darbe akımına `%30` marj ekle; indüktör tepe akımını doyum sınırının (`I_sat`) en az `%25` altında tut. Düşük gürültülü PLL/ADC raylarını yüksek PSRR'li LDO veya $\pi$-filtre ile izole et.
2. **Hedef PDN Empedansı:** $Z_{\text{hedef}} = \frac{V_{DD} \times \text{Dalgalanma (\%)}}{\Delta I_{\text{geçici}}}$ sınırının altında kalacak biçimde yığın kapasitörleri ile düşük ESL'li `0402`/`0201` MLCC dekuplaj gruplarını paralel yerleştir.
3. **Toplu SPICE Testi (`ngspice -b`):** Geçici yük adımında gerilim çökmesini (`droop`) otomatik ölç:

```spice
* PDN Gecici Yuk Adimi Dogrulamasi (1.0V Cekirdek Rayi, 2A Hizli Yuk Darbesi)
Vreg v_reg 0 DC 1.0
Lplane v_reg vdd_core 1.2n
Rplane v_reg vdd_core 8m
Cbulk vdd_core 0 47u IC=1.0
Cmlcc vdd_core 0 4.7u IC=1.0
Iload vdd_core 0 PULSE(0.2 2.2 1u 10n 10n 4u 10u)
.tran 5n 15u UIC
.meas tran v_min MIN v(vdd_core) FROM=1u TO=12u
.meas tran v_pp  PP  v(vdd_core) FROM=1u TO=12u
.end
```

## Adım 2: Çok Katmanlı PCB Yığını, SI ve EMI/EMC Yönlendirmesi

1. **Referans Yığın (Stackup):** Yüksek hızlı tasarımlarda en az 4 katman (`Sinyal - GND - PWR/GND - Sinyal`), DDR/PCIe/SoC kartlarında 6–10 katman simetrik stripline/microstrip yığın kullan. Sinyal katmanlarının hemen altında kesintisiz `GND` düzlemi bulundur.
2. **Empedans ve Uzunluk Eşleştirme:** Tek uçlu hatları $50\,\Omega$, USB hatlarını $90\,\Omega$, PCIe/Ethernet diferansiyel çiftlerini $85\text{--}100\,\Omega$ olarak laminat $\varepsilon_r$ değerinden hesapla. Çift içi faz farkını (intra-pair skew) `< 0.15 mm` sınırında tut.
3. **Dönüş Akımı ve ESD:** Dış konnektör girişlerinin hemen ağzına düşük kapasitanslı TVS diyot dizileri koy; katman değiştiren her yüksek hızlı vianın yanına `<= 1.5 mm` mesafede `GND` dikiş viası ekle.
4. **Otomatik ECAD/MCAD Kapısı:** `kicad-cli` ile ERC, DRC, Gerber/matkap üretimi ve kasa çakışma kontrolü için 3B `STEP` dışa aktarımını çalıştır.

## Adım 3: `#![no_std]` Gömülü Rust (`Embassy`) ve DeviceTree/ACPI Sözleşmesi

1. **Bellek ve Donanım Güvenliği:** `memory.x` bağlayıcı betiğinde Flash/SRAM sınırlarını kilitle; yığın taşmasına karşı `flip-link` kullan. Çevre birimlerini ham işaretçiler yerine `Embassy` HAL ve çift tamponlu DMA ile sür; günlükleme için `defmt` + `probe-rs` bağla.
2. **Platform Açılışı ve Donanım Tanımı:** `BootROM -> SPL -> Coreboot (veya UEFI EDK II)` zincirinde erken seri konsolu doğrula; çekirdek donanım haritasını sabit kodlamak yerine `.dts` (DeviceTree) veya ACPI (`ASL`) kaynağında mühürle:

```dts
/dts-v1/;
/ {
    compatible = "linix,compute-node-v1";
    #address-cells = <2>;
    #size-cells = <2>;
    soc {
        compatible = "simple-bus";
        uart0: serial@10000000 {
            compatible = "ns16550a";
            reg = <0x0 0x10000000 0x0 0x100>;
            clock-frequency = <50000000>;
            status = "okay";
        };
    };
};
```

## Adım 4: Kart Ayağa Kaldırma (Board Bring-Up) Sırası

1. **Enerjisiz Kontrol:** Tüm güç rayları ile `GND` arasında kısa devre empedans ölçümü ve polarite denetimi yap.
2. **Akım Sınırlı İlk Güç:** Kaynak akım sınırını boşta beklenen değerin `1.5x` katına ayarla; sıralı ray gerilimlerini, `PG` (Power Good) sinyallerini ve termal dağılımı doğrula.
3. **Saat, Sıfırlama ve Hata Ayıklama:** Osilatör kararlılığını, `POR_N` sıfırlama bırakma gecikmesini ve `probe-rs info` ile SWD/JTAG çekirdek kimliğini oku; çevre birimi geri döngü testlerini tamamla.

## Deterministik Kontrol Listesi

- [ ] Şematik ERC ve PCB DRC (`kicad-cli`) sıfır ihlalle geçti; 3B `STEP` modelinde mekanik çakışma yok.
- [ ] Güç katları `Ngspice` geçici rejim testinde izin verilen gerilim toleransı (`±%3`) içinde kaldı.
- [ ] Yüksek hızlı çiftlerde referans düzlemi kesintisiz, dönüş viaları tam ve çift içi skew `< 0.15 mm`.
- [ ] `#![no_std]` firmware `clippy` uyarısız derlendi, `unwrap` panik yolu yok ve Flash/RAM `<= %80`.
- [ ] DeviceTree (`.dtb`) veya ACPI (`AML`) tablosu derleyiciden sıfır hatayla geçti.

## Doğrulama Komutları

```bash
kicad-cli sch erc --severity-error --exit-code-violations hardware/board.kicad_sch
kicad-cli pcb drc --severity-error --exit-code-violations hardware/board.kicad_pcb
kicad-cli pcb export step --subst-models -o build/board.step hardware/board.kicad_pcb
ngspice -b hardware/sim/pdn_buck_transient.cir
cargo clippy --all-targets -- -D warnings && cargo size --release
dtc -I dts -O dtb -W no-unit_address_vs_reg -o build/board.dtb firmware/board.dts
```
