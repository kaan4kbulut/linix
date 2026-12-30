---
name: linix-21-sys-platform-native
description: "Rust 2024 güvenli unsafe izolasyonu, Linux bwrap/Landlock/systemd/io_uring, Windows 11 windows-rs/SCM/SDDL/DWM, sıfır-kopya IPC ve profilleme uygulama kılavuzu."
---

# Operasyonel Beceri: Yerel Sistem Programlama ve Çapraz Platform Kabuğu (SYS-21)

## Deterministik Uygulama Adımları

### Adım 1: Çalışma Alanı Lintleri ve Platform Sınır İzolasyonu
1. Kök `Cargo.toml` içinde `edition = "2024"` ve `[workspace.lints]` tablosunu sabitle:
   - `rust.unsafe_op_in_unsafe_fn = "deny"`
   - `clippy.undocumented_unsafe_blocks = "deny"`
   - `clippy.unwrap_used = "deny"`
2. Platform kodunu `#[cfg(target_os = "linux")] mod linux;` ve
   `#[cfg(target_os = "windows")] mod windows;` olarak iki dar alt modülde izole et;
   iş mantığı kasalarında `#![forbid(unsafe_code)]` bayrağını etkinleştir.
3. C/C++ veya `Zig` alt bileşenlerinde `CMakePresets.json` / `build.zig` içinde
   `-Wall -Wextra -Werror` ve test profilinde `-fsanitize=address,undefined` zorunlu tut.

### Adım 2: Linux Kum Havuzu, `systemd` ve Asenkron Sistem Entegrasyonu
1. Güvenilmeyen yardımcı alt süreçleri `bwrap` ile izole ad alanlarında başlat:
   `bwrap --unshare-all --ro-bind /usr /usr --tmpfs /tmp --proc /proc --dev /dev --die-with-parent`.
2. Süreç içi öz-kısıtlama için `Landlock` kural kümesiyle yalnızca gerekli dosya yollarına ve
   TCP portlarına yetki ver; `cgroups v2` (`MemoryMax`, `CPUQuota`, `TasksMax`) kotalarını bağla.
3. `systemd` servis biriminde `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`,
   `NoNewPrivileges=yes` ve `SystemCallFilter=@system-service` direktiflerini tanımla.
4. D-Bus mesajlaşmasında saf Rust `zbus`, yüksek IOPS dosya/ağ yollarında `io_uring` kullan.

### Adım 3: Windows 11 SCM Servisi, Named Pipe SDDL ve Masaüstü Kabuğu
1. `windows-rs` çağrılarından dönen her tanıtıcıyı oluşturulduğu satırda RAII (`OwnedHandle`)
   sarmalayıcısına al; `WIN32_ERROR` kodlarını bağlamlı yapılandırılmış hataya çevir.
2. Named Pipe oluştururken şu bayrakları ve yetki sınırını zorunlu kıl:
   - İlk örnek koruması: `FILE_FLAG_FIRST_PIPE_INSTANCE`
   - Ağ üzerinden SMB erişim engeli: `PIPE_REJECT_REMOTE_CLIENTS`
   - Açık `SDDL` ACL: yalnızca `SYSTEM` (`SY`), `Administrators` (`BA`) ve hedef kullanıcı SID'i.
3. Alt süreçleri `JobObject` (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) içine bağla; SCM servis
   durdurma sinyalinde (`SERVICE_CONTROL_STOP`) temiz kapanış olayını tetikle.
4. DWM (`Mica`/karanlık başlık) ve `SHAppBarMessage` masaüstü kabuk entegrasyonlarında
   Per-Monitor-V2 DPI ölçeklemesini uygula; anti-cheat korumalı süreçlere asla dokunma.

### Adım 4: Sıfır-Kopya IPC Sözleşmesi ve Geri-Basınç
1. Kontrol mesajları için Unix Domain Socket (`0600` izin + `SO_PEERCRED`) veya SDDL korumalı
   Named Pipe; yüksek hızlı veri akışı için paylaşımlı bellek (`memfd` / `FileMapping`) üzerinde
   hizalı tek-üretici tek-tüketici (SPSC) halka tampon kur.
2. Paylaşımlı bellekteki veriyi doğrudan `&T` referansına dönüştürme; `rkyv` doğrulayıcısı
   (`check_archived_root`) ve üst çerçeve boyutu kontrolünden geçir, dolu halkada geri-basınç uygula.

### Adım 5: Test, Sanitizer, Tedarik Zinciri ve Profilleme Kapısı
1. Pozitif akış, bozuk çerçeve, yetkisiz istemci reddi ve ani bağlantı kopması senaryolarını
   `cargo nextest` ile doğrula.
2. Halka tampon ve FFI sınırlarını `Miri` veya `ASan/UBSan` altında koştur; bağımlılıkları
   `cargo deny` + `cargo machete` ile denetle; `hyperfine` ve `Tracy` ölçümlerini kaydet.

## Platform Hata Triyajı Tablosu

| Arıza Belirtisi | Tipik Kök Neden | Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| Windows `ERROR_ACCESS_DENIED` / Pipe Hata | Yanlış `SDDL` SID dizgesi veya eksik `FIRST_PIPE_INSTANCE` | Süreç kullanıcı SID'ini dinamik sorgulayıp `SDDL` içine açıkça enjekte et. |
| Linux `EPERM` (`bwrap` / `Landlock`) | Çekirdekte kısıtlı kullanıcı ad alanı veya eksik LSM ABI kontrolü | Çalışma zamanında `Landlock ABI` sürümünü sorgulayıp uyumlu kural kümesine düş. |
| Boşta Yüksek CPU (`%2-%5`) | Olay bekleme yerine `sleep` döngüsü veya meşgul bekleme | Aktif yoklamayı kaldır; `epoll`/`io_uring` veya Win32 `IOCP`/Event beklemesine geç. |

## Uygulama Kontrol Listesi

- [ ] Merkezi `[workspace.lints]` etkin; iş mantığında `unsafe` ve `.unwrap()` kullanımı `0`.
- [ ] Her `unsafe` FFI/OS bloğu üstünde geçerli `// SAFETY:` değişmez kanıtı bulunuyor.
- [ ] Windows Named Pipe uçlarında `PIPE_REJECT_REMOTE_CLIENTS` ve açık `SDDL` zorunlu.
- [ ] Linux servislerinde `Landlock` / `bwrap` izolasyonu ve `systemd` sertleştirmesi aktif.
- [ ] Anti-cheat korumalı süreçlere bellek okuma/yazma veya kanca girişimi bulunmuyor.
- [ ] Paylaşımlı bellek ve IPC çerçevelerinde maksimum boyut ve arşiv doğrulaması çalışıyor.
- [ ] `cargo nextest`, `cargo deny`, `cargo machete` ve `hyperfine` kapıları temiz geçti.

## Deterministik Doğrulama Komutları

```powershell
# 1. Biçimlendirme ve sıfır uyarı statik analiz kapısı
cargo fmt --all -- --check
cargo clippy --workspace --all-targets -- -D warnings

# 2. Paralel birim, negatif yetki ve IPC entegrasyon testleri
cargo nextest run --workspace

# 3. Bağımlılık lisansı, güvenlik açığı ve kullanılmayan paket denetimi
cargo deny check
cargo machete

# 4. Soğuk başlangıç ve IPC gecikme karşılaştırmalı performans ölçümü
hyperfine --warmup 5 "target/release/sys-daemon --self-check"
```
