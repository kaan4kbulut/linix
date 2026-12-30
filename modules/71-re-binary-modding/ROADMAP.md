# SEC-71 Mühendislik Yol Haritası: Etik Tersine Mühendislik, İkili Analiz ve Oyun/Sistem Köprüleri

Bu belge, `71-re-binary-modding` modülünün mimari el kitabı ve `L2` derin teknik referansıdır. Kaynak kodu bulunmayan sistemlerle birlikte çalışabilirlikten, yetkili güvenlik araştırmalarına ve çevrimdışı/co-op oyun motoru köprülerine kadar tüm ikili analiz süreçlerini **tavizsiz etik/yasal sınırlar** ve **bayt-kesinliğinde ABI mühendisliği** üzerine kurar.

---

## 1. Etik Sınırlar ve Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 0: Yasal Yetki, DRM ve Anti-Cheat Ön Kapısı
- **Meşru Mühendislik Alanı:** Kurumun kendi derlenmiş yazılımlarının hata ayıklaması, dokümansız eski (legacy) ikili formatlarla birlikte çalışabilirlik, yetkili güvenlik denetimi ve tek oyunculu veya özel/yerel sunuculu çevrimdışı co-op modlama.
- **Kesin Yasak Bölgesi:** Çevrimiçi rekabetçi oyunların anti-cheat sürücülerini veya kullanıcı alanı korumalarını analiz etmek/atlatmak, hile geliştirmek ve ticari DRM/lisans mekanizmalarını kırmak mutlak kırmızı çizgidir. Süreç başında hedef dizin ve servis manifestosu taranır; anti-cheat veya DRM tespitinde iş akışı derhal sonlandırılır.

### Aşama 1: İkili Konteyner Anatomisi, Triyaj ve Sembol Analizi
- **Konteyner İç Yapıları:**
  - **Windows `PE/COFF`:** DOS/NT başlıkları, bölüm izinleri (`.text`, `.rdata`, `.pdata` istisna sarmalama tabloları), IAT/EAT, gecikmeli yükleme dizini ve TLS başlangıç geri çağrıları.
  - **Linux `ELF64`:** Program ve bölüm başlıkları, `.dynsym`/`.symtab`, PLT/GOT dinamik bağlama, `GNU_RELRO` ve `.eh_frame` yığın açma tabloları.
  - **macOS `Mach-O`:** Fat/Universal başlıklar, Load Commands (`LC_SEGMENT_64`, `LC_DYLD_CHAINED_FIXUPS`), `__TEXT` ve `__DATA_CONST` bölümleri.
- **Parmak İzi ve Sembol Eşleme:** `Detect-It-Easy` (DiE) ile derleyici (MSVC, Clang, Rust, Go), paketleyici ve motor çalışma zamanı (Unity Mono, Unity AOT `IL2CPP`, Unreal Engine 4/5) tespiti; `PDB` ve `DWARF` sembollerinden tip ve fonksiyon imzalarının çıkarılması.

### Aşama 2: Şablon Tabanlı Veri Çözümleme ve Statik Dekompilasyon
- **İkili Şablon Mühendisliği (`ImHex`):** Kayıt dosyaları, bellek anlık görüntüleri ve özel çerçeve protokollerinin `.hexpat` desen diliyle modellenmesi; bit alanları, işaretçi ofset tabloları ve bütünlük özetlerinin (CRC/hash) sıfır belirsizlikle doğrulanması.
- **Statik Geri Kazanım (`Ghidra` / `PyGhidra` / `GhidraMCP`):**
  - `ghidra_bridge` üzerinden MCP destekli etkileşimli dekompilasyon ve tekrarlayan analizler için başsız `PyGhidra` otomasyonu.
  - Kontrol akış grafiği (CFG), C++ RTTI (`type_info` / `CompleteObjectLocator`) sınıf mirası, `vtable` metot sıralaması ve yapı hizalama dolgularının (`padding`) sistematik geri kazanımı.

### Aşama 3: İzole Dinamik Enstrümantasyon ve ABI Sözleşme Kilidi
- **Canlı Hata Ayıklama ve İzleme:** Yalnızca izole test ortamında `x64dbg` (Windows), `GDB` ve `LLDB` (Linux/macOS) donanım izleme noktalarıyla bellek mutasyonlarının yakalanması; `Frida` ile canlı süreçte fonksiyon argümanlarının, dönüş değerlerinin ve çağrı sıklığının doğrulanması.
- **ABI ve Çağrı Kuralı Kesinliği:** Microsoft x64, System V AMD64, ARM64 AAPCS64 ve x86 `thiscall`/`fastcall` kurallarının; yığın 16-bayt hizalamasının, uçucu/kalıcı yazmaçların ve büyük C++ yapı dönüşlerindeki gizli `sret` işaretçisinin derleme zamanı `offset_of!` iddialarıyla kilitlenmesi.

### Aşama 4: Sürüm-Dirençli Oyun Motoru Yansıma ve IPC Köprüleri
- **Unity (`BepInEx` — Mono & IL2CPP):** Mono çalışma zamanında C# Reflection ve Harmony yamaları; AOT derlenmiş `IL2CPP` hedeflerde `global-metadata.dat` üzerinden üretilen `Il2CppInterop` sarmalayıcıları ve güvenli GC sabitleme disiplini.
- **Unreal Engine 4/5 (`UE4SS`):** Ham bellek adresleri yerine Unreal'ın yerleşik `UObject` / `UClass` / `UFunction` yansıma ağacını kullanarak oyun güncellemelerine dayanıklı olay ve durum kancaları.
- **İnce Kanca + Yerel IPC Mimarisi:** Hedef süreç içine yalnızca mikro-saniye bütçeli durum okuyucu/uygulayıcı koyup, tüm ağ, ses ve serileştirme yükünü Named Pipe veya paylaşımlı bellek halka tamponu üzerinden dış yerel Rust servisine taşıyarak hedef süreci çökmelerden yalıtma.

---

## 2. Etik İkili Analiz ve Motor Köprüsü Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["Hedef İkili ve Kurulum Dizini (PE / ELF / Mach-O)"] --> B["Etik, DRM ve Anti-Cheat Ön Kapısı"]
    B -->|"Anti-Cheat veya DRM Tespit Edildi"| X["KESİN BLOK: İşlem Reddedildi"]
    B -->|"Temiz: Kendi İkilimiz / Birlikte Çalışabilirlik / Co-op"| C["Ön Triyaj (Detect-It-Easy + PDB/DWARF + Motor Tespiti)"]
    C --> D["Statik Dekompilasyon (Ghidra + PyGhidra + GhidraMCP)"]
    C --> E["İkili Format Şablonlama (ImHex .hexpat)"]
    D --> F["İzole Dinamik Doğrulama (x64dbg / GDB / LLDB / Frida)"]
    E --> F
    F --> G["ABI & Yapı Sözleşmesi (repr-C + offset_of! + sret Kilidi)"]
    G --> H["Sürüm-Dirençli Köprü (BepInEx Mono/IL2CPP / UE4SS / Maskeli AOB)"]
    H --> I["Çökme-Yalıtımlı Yerel IPC (Named Pipe / Kilit-Ücretsiz Halka Tampon)"]
    I --> J["Dış Yardımcı Servis (Ağ / Durum Senkronizasyonu / Otomatik Test)"]
```

---

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standartları

| Tersine Mühendislik Alanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Seçim Kriteri ve Mimari Denge |
|---|---|---|---|
| Statik Dekompilasyon | `Ghidra` + `PyGhidra` + `GhidraMCP` | IDA Pro + Hex-Rays, Binary Ninja | Başsız betik otomasyonu, MCP köprüsü ve ekip içi şema paylaşımında `Ghidra` birincildir. |
| Triyaj ve Konteyner Analizi | `Detect-It-Easy` (DiE), `LIEF`, Rust `goblin` | PEStudio Pro, CFF Explorer | CI ve araç zinciri içinde programatik PE/ELF/Mach-O ayrıştırmada `DiE` + `goblin` idealdir. |
| İkili Şablon ve Hex Analizi | `ImHex` (`.hexpat` desen dili) | 010 Editor (Binary Templates) | Metin tabanlı versiyonlanabilir `.hexpat` şablonları ve başsız doğrulama için `ImHex` seçilir. |
| Dinamik Hata Ayıklama | `x64dbg`, `GDB` (`pwndbg`), `LLDB`, `Frida` | WinDbg Time Travel Debugging (TTD) | Hızlı argüman/protokol gözleminde `Frida`, yazmaç düzeyi adım adım analizde `x64dbg`/`GDB` kullanılır. |
| Motor Yansıma Çerçeveleri | `BepInEx` (Unity), `UE4SS` (Unreal 4/5) | Resmi Motor Kaynak Lisansları | Çevrimdışı/co-op uyumluluk köprülerinde sürüm dayanıklılığı sağlayan standart açık çerçevelerdir. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

| Mühendislik Boyutu | Sayısal Kısıt / Performans Hedefi | Doğrulama Kapısı (Gate) | Bloklayıcı Başarısızlık Koşulu |
|---|---|---|---|
| Etik ve Yasal Sınır | Anti-cheat / DRM temas ve atlatma girişimi `= 0` | Ön triyaj dosya/sürücü imza kontrolü | Çevrimiçi rekabetçi anti-cheat veya DRM koruması tespiti |
| ABI ve Ofset Kesinliği | Yapı `sizeof` ve alan ofseti uyumu `= %100` | Derleme zamanı `offset_of!` / `static_assert` | Tek baytlık hizalama sapması veya yanlış çağrı kuralı |
| İkili Şablon Kapsamı | Örnek veri üzerinde bilinmeyen/artık bayt `= 0` | `ImHex` şablonu ve ayrıştırıcı birim testleri | Uzunluk kontrolsüz tampon okuma veya kesik veride panik |
| Ana Tik Ek Yükü | Hedef süreç kare içi kanca süresi `<= 0.20 ms` | Çerçeve zamanlayıcı (frame-time) profili | Ana tikte bloklayıcı soket/dosya G/Ç veya `Mutex` çekişmesi |
| Sürüm Dayanıklılığı | Sabit bellek adresi (hardcoded RVA) `= 0` | Yansıma veya AOB tekil eşleşme (`match == 1`) testi | İmza uyuşmazlığında hedef uygulamayı çökerten korumasız yama |
| IPC Kararlılığı | Dış servis kopsa bile hedef süreç çökmesi `= 0` | Hata enjeksiyonlu IPC kopma/zaman aşımı testi | Boru koptuğunda ana uygulamayı donduran bloklayıcı yazma |

---

## 5. Kaçınılması Gereken Anti-Desenler

1. **Sabit RVA / Bellek Adresi Yamalamak:** Küçük bir derleyici yamasında veya ASLR değişiminde anında bellek erişim ihlali (access violation) üreten ham adresler kullanmak; her zaman yansıma (`UObject`/Mono/IL2CPP) veya tekil maskeli AOB imzası kullan.
2. **Oyun/Uygulama Ana Döngüsünde Ağ ve Disk İşlemi:** Kanca fonksiyonu içinden HTTP/UDP çağrısı veya senkron günlük yazımı yaparak kare hızını çökertmek; kanca yalnızca kilit-ücretsiz halka tampona veri bırakmalıdır.
3. **Arka Plan İş Parçacığından Motor Nesnesi Değiştirmek:** IPC dinleyici iş parçacığından doğrudan Unity/Unreal sahne aktörlerine yazarak rastgele bellek bozulmalarına yol açmak; tüm mutasyonları motorun kendi ana tik geri çağrısında kuyruktan tüket.
4. **Gizli `sret` Dönüş İşaretçisini Atlamak:** C++ ABI'sinde yazmaçlara sığmayan veya önemsiz olmayan yıkıcıya (non-trivial destructor) sahip yapı dönüşlerinde gizli ilk işaretçiyi hesaba katmayıp tüm parametre yazmaçlarını kaydırmak.
5. **Uçucu Yazmaçları ve 16-Bayt Yığın Hizalamasını Bozmak:** Satır içi veya trambolin kancalarda çağrı kuralının gerektirdiği yazmaçları ve `RSP` 16-bayt hizalamasını korumayarak SIMD (`MOVAPS`) komutlarında çökmeye neden olmak.
6. **Bilinmeyen İkiliyi Ana Sistemde Çalıştırmak:** Kaynağı güvenilir olmayan ikili dosyaları statik triyaj yapmadan doğrudan geliştirici makinesinde yürütmek; dinamik analiz yalnızca izole ortamda yapılır.
7. **Sessiz Bellek Bozulması Üreten Kısmi Eşleşme:** Birden fazla adrese eşleşen zayıf AOB imzasında ilk bulduğu adrese kanca atmak; eşleşme sayısı tam olarak `1` değilse köprü zarifçe pasif moda geçmelidir.

---

## 6. L2 Derin Referans: Çok-Platformlu ABI Matrisi ve Çökme-Yalıtımlı IPC Sözleşmesi

### 6.1 Çağrı Kuralları ve Yazmaç / Yığın Başvuru Tablosu
Geri kazanılan her yerel fonksiyon imzası ve trambolin kanca aşağıdaki ABI kurallarına birebir uymak zorundadır:

| ABI / Platform | Tam Sayı Argümanları | Kayan Nokta | Dönüş Değeri & Gizli `sret` | Yığın Hizalaması & Özel Kural |
|---|---|---|---|---|
| **Windows MS x64** | `RCX, RDX, R8, R9` | `XMM0..XMM3` | `RAX`/`XMM0`; `>8B` struct için `RCX` içinde `sret` | `CALL` öncesi 16B hizalı + **32B gölge alan** zorunlu |
| **SysV AMD64** (Linux/macOS) | `RDI, RSI, RDX, RCX, R8, R9` | `XMM0..XMM7` | `RAX, RDX` / `XMM0, XMM1`; büyük struct için `RDI` `sret` | `CALL` öncesi 16B hizalı + **128B red-zone** (yaprak fonk.) |
| **ARM64 AAPCS64** | `X0..X7` | `V0..V7` | `X0, X1`; büyük struct dönüş adresi **`X8`** yazmacında | `SP` her zaman 16B hizalı; `X19..X28` kalıcı (callee-saved) |
| **Windows x86 `thiscall`** | `ECX` (`this`), kalanı yığında | Yığın (`float`/`double`) | `EAX`/`ST(0)`; C++ struct için yığın/yazmaç `sret` | Çağrılan temizler (`RET N`); vtable kancalarında kritik |

### 6.2 Derleme Zamanı Bellek Düzeni ve Ofset Kilitleme Şablonu
`Ghidra` veya `ImHex` üzerinden çözümlenen hiçbir C/C++ yapısı derleme zamanı kanıtı olmadan FFI köprüsüne bağlanmaz:

```rust
#[repr(C)]
pub struct ActorTransformSnapshot {
    pub entity_id: u64,        // ofset: 0x00
    pub position_xyz: [f32; 3], // ofset: 0x08
    pub yaw_rad: f32,          // ofset: 0x14
    pub state_flags: u32,      // ofset: 0x18
    pub _reserved_pad: u32,    // ofset: 0x1C (8-bayt hizalama dolgusu)
}

const _: () = {
    assert!(core::mem::size_of::<ActorTransformSnapshot>() == 0x20);
    assert!(core::mem::offset_of!(ActorTransformSnapshot, position_xyz) == 0x08);
    assert!(core::mem::offset_of!(ActorTransformSnapshot, state_flags) == 0x18);
};
```

### 6.3 Oyun Motoru Yansıma Öncelik Sırası (`BepInEx` & `UE4SS`)
1. **Birincil Tercih — Resmi/Motor Yansıma Ağacı:**
   - Unity Mono: `System.Reflection` + Harmony `Prefix`/`Postfix` yamaları.
   - Unity AOT `IL2CPP`: `global-metadata.dat` tabanlı `BepInEx` IL2CPPinterop tür sarmalayıcıları.
   - Unreal Engine 4/5: `UE4SS` üzerinden `UObject` isim/sınıf araması ve `UFunction` olay kancaları.
2. **İkincil Tercih — Sabit Olmayan AOB İmza Taraması:**
   - Yansıma bulunmayan yerel C++ alt sistemlerinde, göreli çağrı/atlama ofsetlerini (`E8 ?? ?? ?? ??`) maskeleyen bayt dizisi imzası kullanılır; çalışma zamanında tam olarak tek eşleşme (`count == 1`) doğrulanır.

### 6.4 Çökme-Yalıtımlı Kilit-Ücretsiz IPC Köprü Protokolü
1. **Süreç İçi İnce Katman:** Hedef uygulama içindeki eklenti yalnızca ana tik üzerinde SPSC (Tek Üretici - Tek Tüketici) kilit-ücretsiz halka tamponu okur/yazar; hedef kare bütçesi `<= 0.20 ms` ile sınırlıdır.
2. **Dış Yardımcı Süreç (Daemon):** Tüm ağ soketleri, şifreleme, disk erişimi ve durum uzlaştırması Named Pipe veya paylaşımlı bellek diğer ucundaki bağımsız yerel süreçte çalışır.
3. **Arıza Yalıtımı:** Dış servis yeniden başlatıldığında veya boru koptuğunda süreç içi kanca bloklanmaz; taşan çerçeveleri düşürerek hedef uygulamanın kesintisiz çalışmasını korur.

