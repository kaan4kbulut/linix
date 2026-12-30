# OS-20 Mühendislik Yol Haritası: İşletim Sistemi Çekirdeği ve Bare-Metal Mimarisi

Bu doküman; çıplak donanım (*bare-metal*) önyüklemesinden `no_std` çekirdek alt sistemlerine,
doğrulanmış sürücü/eBPF mimarisine ve deklaratif/değişmez kullanıcı alanına uzanan işletim
sistemi mühendisliği L2 başvuru el kitabıdır.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Çekirdek Mimarisi ve Güven Sınırı Seçimi
Hedef donanım sınıfı, gecikme bütçesi ve tehdit modeline göre çekirdek mimarisi belirlenir:
- **Monolitik Mimari (Linux modeli)**: VFS, ağ yığını, zamanlayıcı ve aygıt sürücüleri tek
  çekirdek adres uzayında koşar; sistem çağrısı ve bağlam değişimi maliyeti minimumdur.
  Genişletilebilirlik güvenli `Rust` modülleri ve doğrulanmış `eBPF` programlarıyla sağlanır.
- **Mikroçekirdek Mimarisi (seL4 / Fuchsia Zircon modeli)**: Çekirdekte yalnızca adres uzayı,
  iş parçacığı zamanlama ve yetenek (*capability*) tabanlı IPC bulunur; dosya sistemi, ağ ve
  sürücüler izole Ring-3 süreçlerinde çalışır. Sürücü çökmesi çekirdeği düşürmez.
- **Hibrit Mimari (Windows NT / Apple XNU modeli)**: Mikroçekirdek IPC ve nesne yetki modeli
  korunurken, yüksek bant genişlikli G/Ç ve grafik yolları çekirdek uzayında hızlandırılır.
- **Deklaratif ve Değişmez Sistem Mimarisi (NixOS / `ostree` modeli)**: Kök dosya sistemi
  salt-okunur ve `dm-verity` Merkle ağacıyla imzalıdır; sistem durumu tek bir deklaratif
  tanımdan deterministik üretilir ve atomik A/B bölüm geçişiyle sıfır sürüklenmeyle güncellenir.

### Aşama 2: Erken Önyükleme, Donanım Keşfi ve Bellek Alt Sistemi
UEFI bellenimi veya `Limine` protokolü çekirdeği Yüksek Yarı (*Higher-Half*) sanal adresine
yerleştirir. İlk talimatlardan itibaren:
1. Erken seri konsol (`UART`) ve kilit-bağımsız panik dökümü etkinleştirilir.
2. GDT, ayrı `IST` istisna yığınlarına sahip TSS ve tüm donanım vektörlerini yakalayan IDT kurulur.
3. ACPI (`RSDP`, `MADT`, `MCFG`, `HPET`) veya `DeviceTree` tabloları ayrıştırılır.
4. Fiziksel RAM aralıkları dış parçalanmayı sınırlayan **Buddy** çerçeve ayırıcısına verilir.
5. 4/5 seviyeli sayfa tabloları (`PML4`/`PML5`) katı `W^X`, koruma sayfaları (*guard pages*) ve
   PCID/ASID desteğiyle etkinleştirilir; üzerine CPU-yerel önbellekli **SLUB** ayırıcısı oturur.

### Aşama 3: SMP Çok Çekirdekli Zamanlama, Syscall ABI ve `io_uring`
Uygulama işlemcileri (AP) uyandırılır, yerel APIC/GIC zamanlayıcıları ve TSC saat kaynağı
kalibre edilir. Her çekirdek kendi koşu kuyruğunu per-CPU yazmacı üzerinden yönetir:
- **Zamanlayıcı (`CFS` / `EEVDF`)**: Hem CPU adaletini hem de gecikme-duyarlı iş parçacıkları
  için sanal bitiş zamanını (*Earliest Eligible Virtual Deadline First*) garanti eder.
- **Syscall ve `io_uring`**: İnce bir sistem çağrısı ABI'si (ve saat okuma için `vDSO`) yanında,
  yüksek IOPS depolama/ağ trafiği için kullanıcı-çekirdek paylaşımlı `SQ`/`CQ` halka tamponu
  kullanan sıfır-kopya `io_uring` asenkron G/Ç hattı sunulur.

### Aşama 4: VFS, CoW Dosya Sistemi, Sürücüler ve Çekirdek İçi `eBPF`
- **PCIe ve Depolama**: PCIe ECAM uzayı taranır, MSI-X kesmeli `NVMe` gönderim/tamamlanma
  kuyrukları ve sanallaştırma hedefleri için `VirtIO` (`blk`, `net`, `gpu`) sürücüleri bağlanır.
- **VFS ve CoW Bütünlüğü**: Sayfa önbelleği (*page cache*) üzerinde uçtan uca blok sağlama
  toplamlı (*checksummed*) Copy-on-Write dosya sistemi çalışır.
- **Ekran, Ağ ve `eBPF`**: Çekirdek mod ayarlama (`DRM/KMS`) çerçeve tamponunu yönetir;
  doğrulayıcılı `eBPF` sanal makinesi paket filtreleme ve çalışma zamanı telemetrisini yürütür.

### Aşama 5: Kullanıcı Alanı, MAC Sandboxing ve Başsız QEMU Doğrulaması
Kullanıcı alanında `Wayland` birleştiricisi, `Mesa` (Vulkan/OpenGL) sürücüleri ve `PipeWire`
düşük gecikmeli ses/video yönlendiricisi çalışır. Servisler ad alanları, `seccomp-bpf` ve MAC
(SELinux/Landlock) politikalarıyla hapsedilir. Her çekirdek ve imaj değişikliği CI üzerinde
başsız `QEMU` seri-port öz-testinden ve A/B önyükleme geri dönüş simülasyonundan geçer.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["UEFI Bellenimi ve Limine Önyükleyici"] --> B["Erken Seri Konsol + ACPI/DTB + GDT/IDT/IST"]
    B --> C["Fiziksel Buddy Ayırıcı + 4/5 Seviye W^X Sayfalama + SLUB"]
    C --> D["SMP AP Başlatma + Yerel APIC + EEVDF Zamanlayıcı"]
    D --> E["Syscall ABI + vDSO + io_uring Halka Tampon Motoru"]
    D --> F["PCIe MSI-X + NVMe / VirtIO / DRM-KMS + Ağ + eBPF"]
    E --> G["VFS + Sayfa Önbelleği + CoW ve dm-verity Kök İmajı"]
    F --> G
    G --> H["Wayland / Mesa / PipeWire + MAC Sandboxing Kullanıcı Alanı"]
    H --> I["Başsız QEMU Seri-Port Öz-Test ve Atomik A/B Doğrulama"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Sistem Katmanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Mimari Güç ve Kullanım Alanı |
| :--- | :--- | :--- | :--- |
| Genel Amaçlı Çekirdek | Linux (`Rust-for-Linux`, `eBPF`, `io_uring`) | Windows NT, Apple XNU, RHEL | Sunucu, bulut ve gömülü sistemlerde açık standart; masaüstü ticari oyun/uygulama ABI'sinde Windows NT. |
| Yüksek Güvenceli Mikroçekirdek | `seL4` (formel kanıtlı), `Zircon`, `Redox OS` | QNX Neutrino, Green Hills INTEGRITY, VxWorks | Matematiksel izolasyon kanıtında `seL4`; ISO 26262 ASIL-D otomotiv ve aviyonik sertifikasyonunda QNX/VxWorks. |
| Değişmez / Deklaratif OS | `NixOS`, Fedora `ostree` / Bootc, Flatcar | Android A/B (`dm-verity`), ChromeOS, Apple SSV | Atomik tekrarlanabilir sistem inşası ve sıfır sürüklenmeli filo yönetiminde `NixOS` ve `ostree`. |
| Önyükleyici ve Sistem Emülasyonu | `Limine`, EDK2 UEFI, `QEMU` / KVM | VMware ESXi, Intel Simics, Lauterbach TRACE32 | Otomatik başsız çekirdek CI doğrulamasında `QEMU`/KVM; silikon öncesi donanım getirmede Simics/TRACE32. |
| Grafik ve Medya Kullanıcı Alanı | `Wayland`, `Mesa`, `PipeWire` | Windows DWM/DirectX 12, Apple Metal/CoreAudio | Yırtılmasız kompozisyon, açık kaynak Vulkan sürücüleri ve düşük gecikmeli ses yönlendirmede `Wayland`+`PipeWire`. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Çekirdek Yığın (*Kernel Stack*) Bütçesi**:
  - İş parçacığı başına sabit `16 KiB` veya `32 KiB` (+ tabanda `4 KiB` eşlenmemiş koruma sayfası).
  - Çekirdek içinde özyineleme (*recursion*) yasaktır; tek fonksiyonda yerel çerçeve `< 512 B`.
- **Kesme ve Zamanlayıcı Gecikme Bütçesi**:
  - Kesmeler kapalıyken geçen en uzun kritik bölge süresi `< 50 us`.
  - Ağır G/Ç tamamlama işlemleri ISR içinde değil, alt yarı (*bottom-half*) kuyruğunda koşturulur.
- **Bellek Güvenliği ve İzolasyon Bütçesi**:
  - ELF bölümlerinde ve çalışma zamanı sayfa tablolarında `%100 W^X` (`0` adet `RWX` sayfa).
  - `unsafe` kod yalnızca donanım soyutlama (`arch::hal`) ve ayırıcı/sayfa çekirdeğinde bulunabilir.
- **Önyükleme Süresi Bütçesi**:
  - Başsız `QEMU` üzerinde çekirdek girişinden ilk Ring-3 `init` sürecine geçiş `< 1500 ms`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-OS20-01` | Derleme ve ELF `W^X` Kapısı | `-D warnings` ile sıfır uyarı ve `llvm-readelf -l` çıktısında `RWE` segment sayısının `0` olması. |
| `G-OS20-02` | Ayırıcı ve Kilit Birim Kapısı | Buddy birleştirme, SLUB geri kazanım ve kilit sıralama birim testlerinin ana makinede `%100` geçmesi. |
| `G-OS20-03` | Başsız QEMU SMP Öz-Test Kapısı | `-smp 4 -display none -serial stdio` koşumunda tüm çekirdeklerin uyanması, Ring-3 testinin geçmesi ve temiz çıkış. |
| `G-OS20-04` | Değişmez A/B Bütünlük Kapısı | `dm-verity` bozuk blokta anında G/Ç hatası üretmesi ve hatalı önyüklemede otomatik A/B geri dönüşü. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Kesme İşleyicisinde (ISR) Bellek Ayırmak veya Uyuyan Kilit Beklemek**:
   Kesilen iş parçacığı zaten SLUB/Buddy kilidini tutuyorsa çekirdek anında donar (*deadlock*);
   ISR içinde yalnızca önceden ayrılmış kilitsiz halka tampon ve atomik bayrak kullanın.
2. **Kullanıcı İşaretçisini Sınır Kontrolsüz Çözümlemek**:
   Kötü niyetli Ring-3 süreci çekirdek adresini sistem çağrısına parametre vererek çekirdek
   belleğini okuyup ezebilir; her kullanıcı adresini `UserSlice` ve SMAP korumasıyla doğrulayın.
3. **`x86_64` Çekirdek Hedefinde `red-zone` Özelliğini Açık Bırakmak**:
   Donanım kesmesi `RSP` altındaki `128 B` kırmızı bölgeyi anında üzerine yazarak rastgele
   bellek bozulması üretir; çekirdek hedefinde `disable-redzone` tavizsiz uygulanmalıdır.
4. **Tek Büyük Çekirdek Kilidi (*Big Kernel Lock*) ile SMP Kurmak**:
   Çok çekirdekli işlemciyi önbellek hattı sıçramasıyla tek çekirdekten bile yavaş hale getirir;
   per-CPU yapılar, ince taneli sıralı kilitler ve okuma yoğun yollarda RCU anlık görüntüleri kullanın.
5. **Canlı Kök Dosya Sistemini Yerinde Değiştirerek Güncellemek**:
   Elektrik kesintisi veya yarım kalan paket yazımı sistemi kurtarılamaz biçimde bozar; kök
   dosya sistemini salt-okunur tutun ve imzalı atomik A/B bölüm geçişi kullanın.

## 6. Modüller Arası Sözleşme ve Çekirdek Kilit Hiyerarşisi

`OS-20` çekirdek katmanı, alttaki donanım/bellenim ile üstteki yerel sistem servisleri arasında
kesin ABI ve senkronizasyon sözleşmeleri uygular:

| Komşu Modül | Girdi Sözleşmesi (Tüketilen) | Çıktı Sözleşmesi (Üretilen) | Doğrulama Kriteri |
| :--- | :--- | :--- | :--- |
| `00-core-orchestrator` | Hedef ISA (`x86_64`/`aarch64`/`riscv64`) ve güvenlik profili | Başsız `QEMU` seri-port öz-test günlüğü ve imzalı A/B imajı | `G-OS20-01..04` kapılarının eksiksiz geçmesi. |
| `11-hw-embedded-ecad` | Bellek haritası, kesme hatları, UART/PCIe/ACPI/DTB donanım tablosu | MMIO sürücü yapılandırması ve DMA tutarlılık gereksinimleri | Donanım yazmaç erişimlerinde sıfır hizalama/istisna hatası. |
| `21-sys-platform-native` | Sistem çağrısı, `io_uring`, `Landlock` ve `cgroups v2` talepleri | Kararlı syscall ABI, `vDSO` saat sayfası ve süreç izolasyon garantisi | Ring-3 sınır testlerinde sıfır yetki sızıntısı. |

### Çekirdek İçi Zorunlu Kilit Sıralama Kuralları

1. **Uyuyan Kilit -> Döngüsel Kilit Sırası**: Bir iş parçacığı uyuyabilen `Mutex` / `RwLock`
   tutarken kısa süreli `spinlock` alabilir; ancak `spinlock` tutarken **asla** uyuyan kilit alamaz.
2. **Kesme Maskeleme Disiplini**: Hem görev bağlamında hem de donanım kesme işleyicisinde (ISR)
   erişilen her veri yapısı `IrqSafeSpinLock` (`CLI`/`STI` veya `DAIF` durumu kaydedilerek) ile korunur.
3. **Adres Uzayı ve Sayfa Tablosu Güncellemesi**: Çok çekirdekli sistemde sayfa eşlemesi kaldırıldığında
   fiziksel çerçeve Buddy havuzuna iade edilmeden önce ilgili çekirdeklere IPI (*TLB shootdown*)
   gönderilip onay alınması zorunludur.

