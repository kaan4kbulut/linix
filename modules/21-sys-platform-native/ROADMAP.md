# SYS-21 Mühendislik Yol Haritası: Yerel Sistem Programlama ve Çapraz Platform Kabuğu

Bu doküman; Rust 2024, modern C/C++ ve Zig kullanılarak Linux ve Windows 11 üzerinde yüksek
güvenilirlikli sistem servisleri, en az yetkili kum havuzları, masaüstü kabuk entegrasyonları
ve sıfır-kopya IPC omurgaları inşa etmek için hazırlanan L2 mühendislik başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Dil, Araç Zinciri ve Tedarik Zinciri Temeli
Yerel sistem bileşenlerinde birincil dil **Rust 2024 Edition**'dır; çalışma alanı kökünde
merkezi `[workspace.lints]` sözleşmesi uygulanır ve artımlı derleme hızı `sccache` + `rust-lld`
(Linux'ta `mold`) ile korunur. Mevcut sistem C/C++ kütüphaneleriyle entegrasyonda `LLVM/Clang`
(`C23`/`C++23`), `CMakePresets.json` ve `clang-tidy` kullanılır. Sıfır sürtünmeli çapraz
derleme ve açık bellek ayırıcı (*explicit allocator*) gereken yalın C-ABI katmanlarında `Zig`
tercih edilir. Her yeni bağımlılık `cargo-deny`, `cargo-audit` ve `cargo-machete` ile süzülür.

### Aşama 2: Güvenli `unsafe` Kapsüllemesi ve RAII Kaynak Yönetimi
İşletim sistemi sistem çağrıları, paylaşımlı bellek eşlemeleri ve Win32/POSIX FFI sınırları
doğası gereği `unsafe` içerir. Bu yüzey tüm kod tabanına yayılmaz; dar bir `pal` (*Platform
Abstraction Layer*) kasasına hapsedilir:
- `unsafe fn` gövdeleri içinde bile örtük `unsafe` işlem `unsafe_op_in_unsafe_fn = "deny"` ile yasaklanır.
- Her `unsafe { ... }` bloğu; işaretçi geçerliliği, hizalama, örtüşmeme (*aliasing*), yaşam
  süresi ve iş parçacığı güvenliği değişmezlerini kanıtlayan `// SAFETY:` yorumu taşır.
- Tüm işletim sistemi tanıtıcıları (`RawFd`, `HANDLE`, `HKEY`, bellek görünümleri, DWM/GDI
  kaynakları) oluşturulduğu satırda RAII (`Drop`) sarmalayıcısına alınarak sızıntı kapatılır.

### Aşama 3: Linux Yerel İzolasyon, Servis ve G/Ç Mimarisi
Linux üzerinde çalışan arka plan süreçleri savunma-derinliği (*defense-in-depth*) ile kurulur:
- **Kum Havuzu (*Sandboxing*)**: Harici girdi işleyen yardımcı süreçler `bwrap` (Bubblewrap)
  ile köksüz kullanıcı, PID, ağ ve bağlama ad alanlarında başlatılır; süreç kendi içinde
  çekirdek `Landlock` LSM API'si ve `seccomp-bpf` sistem çağrısı filtresiyle yetkisini daraltır.
- **Kaynak Kotası ve Servis Yaşam Döngüsü**: `cgroups v2` üzerinden `MemoryMax`, `CPUWeight`
  ve `TasksMax` kotaları uygulanır; `systemd` birim dosyalarında soket aktivasyonu,
  `WatchdogSec` ve `ProtectSystem=strict` / `NoNewPrivileges=yes` sertleştirmesi zorunludur.
- **Masaüstü Köprüsü ve G/Ç**: Sistem/masaüstü olayları için saf Rust `zbus` (D-Bus), yüksek
  eşzamanlı dosya ve soket iş yükleri için halka tamponlu `io_uring` kullanılır.

### Aşama 4: Windows 11 Yerel Servis, SDDL Güvenliği ve Masaüstü Kabuğu
Windows 11 üzerinde resmi `windows-rs` / `windows-sys` sandıkları üzerinden yerel API sürülür:
- **SCM Servisi ve Job Objects**: Arka plan ajanları SCM altında en az yetkili sanal servis
  hesabıyla (`NT SERVICE\<ServisAdi>`) çalışır; başlatılan tüm alt süreçler `JobObject` içine
  bağlanarak ana süreç sonlandığında yetim süreç kalması engellenir.
- **Named Pipe ve SDDL Yetki Sınırı**: Yerel IPC uçlarında ilk örnek ele geçirmeyi önleyen
  `FILE_FLAG_FIRST_PIPE_INSTANCE`, uzak SMB bağlantılarını kesen `PIPE_REJECT_REMOTE_CLIENTS`
  ve yalnızca yetkili kullanıcı/servis SID'lerine izin veren açık `SDDL` tanımlanır.
- **DWM/AppBar ve Anti-Cheat Kırmızı Çizgileri**: Masaüstü kabuğunda DWM (`Mica`/`Acrylic`),
  `SHAppBarMessage` kenar çubuğu çalışma alanı rezervasyonu ve Per-Monitor-V2 DPI ölçeklemesi
  kullanılır. EAC, BattlEye ve Vanguard gibi Kernel Anti-Cheat bulunan sistemlerde tam güvenlik
  ve uyumluluk için hiçbir yabancı sürecin belleğine veya iş parçacığına dokunulmaz.

### Aşama 5: Sıfır-Kopya IPC ve Kanıta Dayalı Performans Profilleme
Yüksek frekanslı süreçler arası aktarımda kopyalama maliyetini sıfırlamak için paylaşımlı bellek
(`memfd` + `SCM_RIGHTS` veya Win32 `CreateFileMappingW`) üzerinde önbellek hattı (`64 B`)
hizalı SPSC/MPSC halkalar ve doğrulamalı `rkyv` arşivleri kullanılır. Darboğaz analizleri
tahminle değil; `hyperfine` karşılaştırmalı ölçümü, Linux `perf` / Windows `ETW` donanım
sayaçları ve `Tracy` dilim/bellek telemetrisiyle yapılır.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart LR
    A["Saf Çekirdek İş Mantığı (Rust 2024 - Sıfır unsafe)"] --> B["Dar Platform Soyutlama Sınırı (PAL Trait)"]
    B --> C["Linux Katmanı (bwrap + Landlock + cgroups v2 + systemd)"]
    B --> D["Windows 11 Katmanı (windows-rs + SCM + JobObject + DWM)"]
    C --> E["Linux IPC ve G/Ç (UDS SO_PEERCRED + memfd + io_uring + zbus)"]
    D --> F["Windows IPC ve Tanılama (Named Pipe SDDL + FileMapping + ETW)"]
    E --> G["Sıfır-Kopya Doğrulamalı Çerçeve Katmanı (rkyv + Geri-Basınç)"]
    F --> G
    G --> H["Kalite Kapısı (nextest + Miri/ASan + deny + hyperfine/Tracy)"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Sistem Yeteneği | Açık Kaynak Şampiyonu | Ticari / Platform Endüstri Standardı | Mühendislik Tercih Gerekçesi |
| :--- | :--- | :--- | :--- |
| Sistem Dili ve Kalite Zinciri | Rust 2024 (`nextest`, `deny`), `LLVM/Clang`, `Zig` | MSVC Visual C++ Araç Zinciri, Intel oneAPI | Bellek güvenliği ve merkezi lint kapısında Rust 2024; Windows PDB/ETW sembol uyumunda MSVC + `rust-lld`. |
| Süreç Kum Havuzu ve İzolasyon | Linux `bwrap`, `Landlock` LSM, `seccomp-bpf`, `cgroups v2` | Windows AppContainer, Job Objects, Restricted Tokens | Hipervizör yükü olmadan doğrudan işletim sistemi çekirdeğinde en az yetki izolasyonu. |
| Yerel IPC ve Serileştirme | `rkyv`, Cap'n Proto, `zbus`, UDS + `memfd` | Windows ALPC / RPC, Named Pipe + `SDDL`, COM/WinRT | Büyük tampon aktarımında `memfd`/`FileMapping` + `rkyv` sıfır kopya; masaüstü kabukta `zbus` ve WinRT. |
| Profilleme ve Bellek Denetimi | `Tracy` Profiler, `hyperfine`, Linux `perf`, `Miri`, ASan | Windows Performance Analyzer (ETW), Intel VTune, Application Verifier | Mikrosaniye dilim izlemede `Tracy`; Windows tanıtıcı ve yığın doğrulamada Application Verifier + ETW. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Boşta (*Idle*) Sistem Kaynak Bütçesi**:
  - Arka plan servisi boşta beklerken ortalama CPU kullanımı `< %0.1` (`0` aktif yoklama döngüsü).
  - Yerleşik bellek ayak izi (RSS) sistem servisi için `< 25 MiB`.
- **Yerel IPC Gecikme Bütçesi**:
  - Aynı makinede `4 KiB` kontrol mesajı p99 gidiş-dönüş (RTT) gecikmesi `< 150 us`.
  - Paylaşımlı bellek sıfır-kopya SPSC halka tampon aktarım gecikmesi `< 20 us`.
- **Yaşam Döngüsü Tepki Bütçesi**:
  - Soğuk başlangıçtan IPC soketi hazır durumuna geçiş `< 50 ms`.
  - Durdurma sinyali (`SIGTERM` / `SERVICE_CONTROL_STOP`) sonrası temiz kapanış `< 1000 ms`.
- **Kod Hijyeni ve Tedarik Zinciri Bütçesi**:
  - İş mantığı kasalarında `0` adet `unsafe` blok ve `0` adet `.unwrap()` / `.expect()` panik yolu.
  - `cargo machete` ölü bağımlılık sayısı `0`, `cargo deny` lisans/güvenlik ihlali `0`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-SYS21-01` | Statik Analiz ve `unsafe` Kapısı | `cargo fmt --check` ve `clippy -D warnings` temiz; tüm `unsafe` bloklarda `// SAFETY:` kanıtı mevcut. |
| `G-SYS21-02` | Bellek ve Tanıtıcı Güvenliği Kapısı | `cargo nextest` `%100` başarılı; halka tampon/FFI testleri `Miri` veya `ASan/UBSan` altında hatasız. |
| `G-SYS21-03` | IPC Yetki ve SDDL Reddi Kapısı | Yetkisiz kullanıcı ve bozuk/aşırı büyük çerçeve negatif testlerinin çökmeden reddedilmesi. |
| `G-SYS21-04` | Tedarik Zinciri ve Performans Kapısı | `cargo deny` + `cargo machete` sıfır ihlal; `hyperfine` ve `Tracy`/`perf` sonuçlarının bütçe içinde kalması. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Varsayılan ACL ile Windows Named Pipe Açmak**:
   `lpSecurityAttributes = NULL` bırakmak yerel düşük yetkili süreçlerin pipe'a erişmesine veya
   ilk örneği ele geçirmesine (*pipe squatting*) kapı açar; daima `FILE_FLAG_FIRST_PIPE_INSTANCE`,
   `PIPE_REJECT_REMOTE_CLIENTS` ve açık `SDDL` tanımlayın.
2. **Paylaşımlı Bellekteki Baytları Doğrulamadan `&T` Referansına Çevirmek**:
   Karşı süreç bozuk veri yazdığında geçersiz diskriminant veya hizalama hatasıyla anında
   Tanımsız Davranış (*UB*) oluşur; her zaman `rkyv` doğrulayıcısı veya sınır kontrollü ayrıştırıcı kullanın.
3. **Olay Bekleme Yerine `sleep(10ms)` Yoklama (*Polling*) Döngüsü Yazmak**:
   İşlemcinin derin uyku (C-state) durumuna girmesini engelleyerek pil tüketir ve gecikmeyi
   artırır; `epoll`/`io_uring`, `inotify` veya Win32 `IOCP`/Event nesneleriyle bloklu bekleyin.
4. **Anti-Cheat Korumalı Ortamda Süreç İçi DLL/Kanca (*Hook*) Enjekte Etmek**:
   Arayüz katmanı amacıyla dahi yabancı sürecin belleğine müdahale etmek güvenlik ihlali ve
   hesap yasaklama sebebidir; yalnızca süreç dışı DWM penceresi ve resmi IPC kanalı kullanın.
5. **Asenkron Çalışma Zamanında Bloklayan Sistem Çağrısı Koşturmak**:
   `tokio` işçi iş parçacığında bloklayan Win32/dosya kilidi çağrısı tüm görev havuzunu dondurur;
   bloklayan OS çağrılarını `spawn_blocking` veya adanmış sistem iş parçacığına ayırın.

## 6. Çapraz Platform Eşleştirme ve Modül Sözleşme Matrisi

`SYS-21`, Linux ve Windows 11 arasındaki işletim sistemi farklılıklarını üst katmanlardan gizlerken
her iki platformda eşdeğer güvenlik ve performans garantisi üretir:

| Mimari Yetenek | Linux Yerel Karşılığı | Windows 11 Yerel Karşılığı | Ortak Güvenlik ve Kalite Değişmezi |
| :--- | :--- | :--- | :--- |
| Arka Plan Servis Yönetimi | `systemd` (`Type=notify`, `WatchdogSec`) | Win32 SCM (`SERVICE_WIN32_OWN_PROCESS`) | Temiz kapanış, otomatik yeniden başlatma ve en az yetkili hesap. |
| Süreç ve Kaynak İzolasyonu | `bwrap` + `Landlock` + `seccomp` + `cgroups v2` | Job Objects + Restricted Token / AppContainer | Bellek/CPU tavanı ve ana süreç ölünce alt süreçlerin temizlenmesi. |
| Kimlik Doğrulamalı Kontrol IPC | Unix Domain Socket (`0600` + `SO_PEERCRED`) | Named Pipe (`FIRST_PIPE_INSTANCE` + `SDDL`) | Yalnızca yetkili yerel kullanıcı/servis SID/UID kabulü. |
| Sıfır-Kopya Veri Kanalı | `memfd_create` + `mmap` + `SCM_RIGHTS` | `CreateFileMappingW` + `MapViewOfFile` | `64 B` hizalı SPSC halka ve `rkyv` sınır doğrulaması. |
| Asenkron Yüksek Hızlı G/Ç | `io_uring` gönderim/tamamlanma halkaları | I/O Completion Ports (`IOCP`) / Registered I/O | Sıfır aktif yoklama ve düşük sistem çağrısı ek yükü. |

### Modüller Arası Entegrasyon Kuralları

1. **`00-core-orchestrator` Entegrasyonu**: Tüm servisler yapılandırılmış JSON sağlık durumu,
   sürüm bilgisi ve deterministik kendi-kendini sınama (`--self-check`) çıkış kodu sunar.
2. **`01-research-radar` Entegrasyonu**: Yeni çekirdek API'leri (`Landlock` yeni ABI sürümleri,
   `windows-rs` sandık güncellemeleri) üretime alınmadan önce tedarik zinciri ve MSRV süzgecinden geçer.
3. **Kırılmaz İkili Dağıtım**: Çalışma zamanında hedef çekirdek bir özelliği desteklemiyorsa servis
   çökmez; başlangıç yetenek yoklamasıyla (*feature probe*) güvenli alt kipe düşer veya açık hata yazar.

