---
name: linix-71-re-binary-modding
description: "Yasal kapsamda PE/ELF/Mach-O statik/dinamik ikili analizi, ImHex format çözümleme, ABI geri kazanımı ve BepInEx/UE4SS motor köprüsü geliştirme becerisi."
---

# Operasyonel Beceri: Etik Tersine Mühendislik ve Oyun/Sistem Köprüleri (SEC-71)

Bu kılavuz; derlenmiş yazılımların yasal analizinde, ikili protokollerin çözümlenmesinde ve çevrimdışı/co-op motor köprülerinin inşasında izlenecek deterministik mühendislik akışını tanımlar.

## Adım 1: Yasal Kapsam, Anti-Cheat Kapısı ve Ön Triyaj

1. **Mutlak Kırmızı Çizgi Kontrolü:**
   - Talebin yalnızca kendi yazılımlarımız, birlikte çalışabilirlik, yetkili güvenlik analizi veya çevrimdışı/co-op modlama kapsamında olduğunu doğrula.
   - Hedef dizinde anti-cheat sürücüsü/servisi (`EasyAntiCheat`, `BattlEye`, `Vanguard`, `Ricochet` vb.) veya ticari DRM atlatma gereksinimi varsa hiçbir dinamik araç çağırmadan işlemi reddet ve durdur.
2. **İkili Kimliklendirme (`Detect-It-Easy` & Konteyner Başlıkları):**
   - Hedef dosyanın SHA-256 özetini, mimarisini (`PE32+ x86_64`, `ELF64`, `Mach-O arm64`), derleyici imzasını (MSVC, Clang, Rust, Go) ve bölüm entropisini çıkar.
   - Sembol kaynaklarını (`PDB`, `DWARF`, dışa aktarım tabloları) ve oyun motoru çalışma zamanını (`MonoBleedingEdge`, `GameAssembly.dll` + `global-metadata.dat`, Unreal `.pak`/`.utoc`) belirle.

## Adım 2: İkili Veri ve Protokol Şablonlama (`ImHex`)

1. Özel kayıt dosyası, arşiv veya yerel IPC paketlerindeki sihirli başlığı (magic), sürüm numarasını, endianness düzenini, uzunluk önekli (TLV) alanları ve bütünlük özetini (CRC32/SHA) tespit et.
2. `ImHex` desen diliyle (`.hexpat`) yapı şemasını resmileştir:
   ```cpp
   struct FrameHeader {
       u32 magic;
       u16 version;
       u16 flags;
       u32 payload_len;
   };
   ```
3. Şablonu gerçek örnek dosyalar üzerinde sıfır ayrıştırma hatasıyla doğrula; ardından üretim kodunda ham işaretçi dönüşümü (`transmute`) yerine sınır kontrollü (bounds-checked) ayrıştırıcıya çevir.

## Adım 3: Statik Dekompilasyon ve ABI Geri Kazanımı (`Ghidra` / `PyGhidra` / `GhidraMCP`)

1. İkiliyi `Ghidra` projesine aktar; mevcut `PDB`/`DWARF` sembollerini veya motor başlık tiplerini yükle.
2. `ghidra_bridge` (`GhidraMCP`) veya başsız `PyGhidra` betikleriyle dize çapraz referansları (xref), C++ RTTI tanımlayıcıları ve `vtable` fonksiyon dizileri üzerinden hedef alt sistemi haritala.
3. **Çağrı Kuralı ve Yapı Hizalama Sözleşmesi:**
   - **Windows MS x64:** Tam sayı argümanları `RCX, RDX, R8, R9`, kayan nokta `XMM0-XMM3`, 32 bayt gölge alan (shadow space).
   - **Linux/macOS SysV AMD64:** Tam sayı argümanları `RDI, RSI, RDX, RCX, R8, R9`, kayan nokta `XMM0-XMM7`, 128 bayt red-zone.
   - **ARM64 AAPCS64:** Argümanlar `X0-X7`, dolaylı büyük yapı dönüş işaretçisi `X8`.
   - C++ üye fonksiyonlarında `this` işaretçisinin ilk yazmaçta taşındığını ve 8 bayttan büyük / non-trivial yapı dönüşlerinde gizli `sret` işaretçisinin tüm argümanları bir sıra kaydırdığını mutlaka doğrula.
4. Geri kazanılan her `#[repr(C)]` yapısının boyutunu ve kritik alan ofsetlerini derleme zamanı `offset_of!` / `static_assert` testleriyle kilitle.

## Adım 4: İzole Dinamik Hata Ayıklama ve Enstrümantasyon

1. Yalnızca ağdan izole test ortamında `x64dbg` (Windows) veya `GDB`/`LLDB` (Linux/macOS) donanım okuma/yazma kesme noktalarıyla statik analizden türetilen ofsetleri ve bellek yaşam döngüsünü doğrula.
2. Kodu değiştirmeden hızlı protokol ve durum gözlemi için `Frida` (`Interceptor.attach`) kullanarak argümanları, dönüş değerlerini ve çağrının yapıldığı iş parçacığı kimliğini (`tid`) kaydet.

## Adım 5: Sürüm-Dirençli Oyun ve Sistem Köprüleri (`BepInEx` / `UE4SS`)

1. **Unity Köprüsü (`BepInEx`):**
   - Mono oyunlarda C# Reflection ve Harmony (`Prefix`/`Postfix`) yamalarını tercih et.
   - AOT `IL2CPP` oyunlarda `BepInEx` IL2CPPinterop sarmalayıcılarını kullan; yönetilen-yerel (managed-native) işaretçi geçişlerinde GC ömrüne dikkat et.
2. **Unreal Engine 4/5 Köprüsü (`UE4SS`):**
   - Kırılgan bellek ofsetleri yerine `UE4SS` UObject yansıma sistemini (`FindFirstOf`, `RegisterHook`) kullanarak aktör ve oyun durumu olaylarını yakala.
3. **İnce Kanca ve Çökme-Yalıtımlı IPC Mimarisi:**
   - Hedef süreç içindeki kancayı `< 0.20 ms/kare` bütçesinde tut; ana tik iş parçacığında asla bloklayıcı soket/disk G/Ç veya ağır kilit kullanma.
   - Durum verisini kilit-ücretsiz halka tampon veya Named Pipe üzerinden dış yerel yardımcı sürece aktar.
   - Yansıma sembolü veya joker maskeli AOB imzası tekil eşleşme (`match == 1`) sağlamazsa hedef uygulamayı çökertme; köprüyü güvenli biçimde devre dışı bırakıp tanı günlüğü yaz.

## Uygulama Kontrol Listesi

- [ ] Yasal kapsam doğrulandı; hedef dizin ve süreçte anti-cheat veya DRM bulunmadığı kanıtlandı.
- [ ] Geri kazanılan dosya/paket şeması `ImHex` şablonu ve sınır kontrollü birim testleriyle doğrulandı.
- [ ] Çağrı kuralı, yazmaç uçuculuğu, `sret` davranışı ve tüm `struct` alan ofsetleri `offset_of!` ile kilitlendi.
- [ ] Kanca katmanı yalnızca motorun ana tik iş parçacığında güvenli okuma/yazma yapıyor (`< 0.20 ms/kare`).
- [ ] Sabit RVA adresi yerine yansıma (`UObject`/Mono/IL2CPP) veya maskeli AOB imzası + zarif devre dışı kalma kullanıldı.

## Zorunlu Doğrulama Komutları

```bash
cargo fmt --all -- --check
cargo clippy --workspace -- -D warnings
cargo test --workspace
pytest -q
```
