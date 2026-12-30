---
name: linix-20-os-kernel-baremetal
description: "no_std çekirdek inşası, UEFI/Limine önyükleme, sayfalama/SLUB bellek yönetimi, EEVDF zamanlayıcı, sürücü/eBPF katmanı ve QEMU başsız doğrulama kılavuzu."
---

# Operasyonel Beceri: İşletim Sistemi Çekirdeği ve Bare-Metal Mimarisi (OS-20)

## Deterministik Uygulama Adımları

### Adım 1: Çapraz Derleme Hedefi, Bağlayıcı Betiği ve Önyükleme
1. Çekirdek derleme profilini sabitle:
   - `panic = "abort"`, `disable-redzone = true`, çekirdek içinde donanım SIMD kapalı.
   - Geri izleme (*stackwalk*) için kare işaretçileri (`force-frame-pointers = true`) açık.
2. Bağlayıcı betiğinde (`linker.ld`) Yüksek Yarı taban adresini tanımla; `.text` (`RX`),
   `.rodata` (`R`), `.data` ve `.bss` (`RW`) bölümlerini `4096 B` sayfa sınırlarına ayır.
3. `Limine` veya UEFI önyükleme yapılarından fiziksel bellek haritasını, ACPI `RSDP` kökünü,
   çerçeve tamponunu ve SMP işlemci listesini oku.
4. Başka hiçbir alt sisteme geçmeden önce erken seri portu (`UART 16550` / `PL011`) kur ve
   kilit gerektirmeyen acil panik/istisna yazıcısını devreye al.

### Adım 2: İstisna Tabloları ve Buddy + SLUB Bellek Alt Sistemi
1. Yığın taşması kaynaklı üçlü hatayı (*Triple Fault*) engellemek için `Double Fault`, `NMI`
   ve `Machine Check` vektörlerine ayrı `IST` yığını atayan GDT/TSS ve IDT yapılarını yükle.
2. Önyükleyici bellek haritasındaki kullanılabilir fiziksel aralıkları $2^k$ dereceli **Buddy**
   çerçeve ayırıcısına kaydet; her çekirdek yığınının altına eşlenmemiş koruma sayfası koy.
3. 4 veya 5 seviyeli sayfa tablosunu (`PML4`/`PML5`) `NX` (No-Execute) biti açık olarak kur;
   üzerine CPU-yerel önbellekli **SLUB** nesne ayırıcısını inşa et.

### Adım 3: SMP Zamanlayıcı, Syscall ABI ve `io_uring` Motoru
1. ACPI `MADT` tablosundan yerel APIC ve IOAPIC birimlerini yapılandır, eski 8259 PIC'i kapat,
   AP çekirdeklerini başlat ve `GS_BASE` / `TPIDR_EL1` yazmacına per-CPU yapısını bağla.
2. Sanal bitiş zamanı (*virtual deadline*) kullanan `EEVDF` zamanlayıcısını devreye al; kilit
   hiyerarşisini `IRQ-save spinlock` -> `sleeping mutex` yönünde tek yönlü sınırla.
3. `SYSCALL`/`SYSRET` MSR yazmaçlarını kur; kullanıcı belleğine erişimi yalnızca adres sınırı
   ve sayfa bayrağı doğrulayan `UserSlice` sarmalayıcısı üzerinden gerçekleştir.
4. Yüksek G/Ç verimi için kullanıcı-çekirdek arasında paylaşımlı gönderim (`SQ`) ve tamamlanma
   (`CQ`) halka tamponları kullanan `io_uring` arayüzünü bağla.

### Adım 4: VFS, PCIe/NVMe/VirtIO Sürücüleri, `eBPF` ve Değişmez Kök İmaj
1. VFS düğüm önbelleğini ve CoW veri bütünlüklü dosya sistemini başlat; PCIe ECAM taramasıyla
   MSI-X kesmeli `NVMe`, `VirtIO` (`blk`, `net`, `gpu`) ve `DRM/KMS` sürücülerini ayağa kaldır.
2. Sonsuz döngü ve sınır dışı bellek erişimini reddeden doğrulayıcılı (*verifier*) çekirdek
   içi `eBPF` kancalarını ağ ve izleme alt sistemine ekle.
3. `Wayland` + `Mesa` + `PipeWire` kullanıcı alanını deklaratif manifestodan salt-okunur kök
   imaj olarak paketle; `dm-verity` özet ağacıyla imzala ve atomik A/B geri dönüşünü kur.

### Adım 5: Ana Makine Birim Testleri ve Başsız QEMU Doğrulaması
1. Donanımdan bağımsız Buddy, SLUB, sayfa tablosu, halka tampon ve `EEVDF` algoritmalarını
   ana makinede `cargo test --lib` ile koştur.
2. Tam OS ISO/disk imajını `-smp 4 -display none -serial stdio -no-reboot` ve `isa-debug-exit`
   aygıtıyla başsız `QEMU` içinde önyükle; seri çıktıdaki öz-test kanıtını doğrula.

## Çekirdek Hata Triyajı Tablosu

| Çekirdek Arızası | Tipik Kök Neden | Deterministik Çözüm |
| :--- | :--- | :--- |
| Anında Reset (Triple Fault) | Eşlenmemiş IDT/yığın veya açık kalan `red-zone` | `Double Fault` için ayrı `IST` bağla ve `-d int,cpu_reset` izini incele. |
| SMP Kilitlenmesi (*Deadlock*) | Kesme açıkken alınan `spinlock`'un ISR'da tekrar istenmesi | ISR ile paylaşılan her kilitte kesmeleri maskeleyen `spin_lock_irqsave` kullan. |
| Ring-3 Geçişinde `#GP` / `#PF` | GDT seçici sırası veya `USER` sayfa bitinin unutulması | `STAR`/`LSTAR` MSR seçici düzenini ve tüm üst sayfa düzeylerindeki `U/S` bitini doğrula. |

## Uygulama Kontrol Listesi

- [ ] `llvm-readelf -l` çıktısında hiçbir ELF segmenti aynı anda `W` ve `E` bayrağı taşımıyor.
- [ ] `x86_64` hedefinde `red-zone` kapalı ve `Double Fault` ayrı `IST` yığınına sahip.
- [ ] Kesme işleyicileri içinde dinamik ayırma veya uyuyan kilit çağrısı bulunmuyor.
- [ ] Kullanıcı alanı işaretçileri `UserSlice` sınır ve SMAP kurallarıyla doğrulanıyor.
- [ ] Buddy + SLUB ayırıcıları ve `EEVDF` zamanlayıcısı 4 çekirdekli SMP stres testini geçti.
- [ ] Başsız `QEMU` seri-port önyükleme öz-testi deterministik başarı koduyla tamamlandı.
- [ ] Salt-okunur `dm-verity` kök imajı ve atomik A/B geri dönüş sayacı doğrulandı.

## Deterministik Doğrulama Komutları

```powershell
# 1. Çekirdek ve kullanıcı alanı sıfır uyarı statik analizi
cargo clippy --workspace --all-targets -- -D warnings

# 2. Ana makinede koşabilen çekirdek veri yapıları ve zamanlayıcı birim testleri
cargo test --workspace --lib

# 3. ELF segmentlerinde RWX ihlali olmadığının ikili doğrulaması
llvm-readelf -l target/kernel/release/kernel-bin

# 4. Başsız 4 çekirdekli QEMU seri-port önyükleme ve öz-test koşumu
qemu-system-x86_64 -smp 4 -m 512M -display none -serial stdio -no-reboot -device isa-debug-exit,iobase=0xf4,iosize=0x04 -cdrom build/os-image.iso
```
