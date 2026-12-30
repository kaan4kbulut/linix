# `GM-40` — AAA Oyun Motoru, Grafik ve Çok Oyunculu Netcode Yol Haritası (`L2`)

Bu belge; bir oyunun kağıt üzerindeki çekirdek döngü ve ekonomi matematiğinden başlayarak, CPU önbellek hatlarını doyuran veri odaklı `ECS` motor mimarisine, `Vulkan`/`DirectX 12`/`Metal` PBR grafik boru hattına, deterministik fizik çözücüsüne ve yüksek gecikmeli ağlarda dahi anında tepki hissi veren otoriter netcode ve LiveOps altyapısına kadar uçtan uca mühendislik el kitabıdır.

---

## 1. Uçtan Uca Oyun Motoru ve Çok Oyunculu Sistem Yaşam Döngüsü

### 1.1 GDD Çekirdek Döngü ve Oyun Ekonomisi Matematiği
- **Girdi:** Oyun Tasarım Dokümanı (GDD), hedef oyuncu oturum süresi, rekabetçi denge ve ilerleme hedefleri.
- **Mekanizma:** Mikro döngü (`anlık girdi -> geri bildirim`), taktik döngü (`çatışma / bulmaca`) ve meta döngünün (`kaynak muslukları / giderleri`) kapalı form denklemler ve hızlı Monte Carlo bot simülasyonlarıyla dengelenmesi; tek baskın strateji ve hiper-enflasyonun elenmesi.
- **Çıktı:** Sayısal parametreleri doğrulanmış oynanış ve eşleştirme (MMR / Glicko-2) sözleşmesi.

### 1.2 Veri Odaklı `ECS` ve Sıfır-Tahsis Bellek Mimarisi
- **Girdi:** Sahnedeki binlerce dinamik varlık, yapay zekâ ajanı, mermi ve ağ durumu.
- **Mekanizma:** Derin OOP kalıtım ağaçları yerine önbellek satırı (`64 B`) hizalı bitişik diziler (`SoA` / *Archetype* veya *Sparse-Set* `ECS`); sıcak ve soğuk bileşen ayrımı (*hot/cold splitting*); kare başına sıfırlanan doğrusal arena (*bump allocator*) ve sabit kapasiteli nesne havuzlarıyla sıcak döngüde `%0` dinamik heap/GC tahsisi.
- **Çıktı:** Çok çekirdekli iş sistemlerinde (*job system*) kilitlenmeden paralel koşan motor çekirdeği.

### 1.3 Sabit-Tik Simülasyon ve Deterministik Fizik (`Jolt`)
- **Girdi:** Oyuncu girdi çerçeveleri (`InputFrame`) ve çarpışma geometrisi.
- **Mekanizma:** Değişken ekran yenileme hızından yalıtılmış sabit zaman adımı (`60 Hz` = `16.67 ms`, `120 Hz` = `8.33 ms`) biriktiricisi; `Jolt Physics` / `PhysX` katman maskeleri, hızlı mermiler için sürekli çarpışma tespiti (`CCD`), çapraz platform deterministik matematik ve görsel çizim için `alpha` durum interpolasyonu.
- **Çıktı:** 30 FPS ile 240 FPS istemcilerde bit-özdeş veya fiziksel olarak tutarlı dünya durumu.

### 1.4 Modern GPU Çerçeve Grafiği ve PBR Shader Boru Hattı
- **Girdi:** 3B sahne ağları, PBR materyaller, ışık kaynakları ve `WGSL` / `HLSL` / `GLSL` shader kodları.
- **Mekanizma:** `Vulkan`, `DirectX 12` ve `Metal` (`wgpu`) üzerinde kaynak geçiş bariyerlerini otomatik çizen *Frame Graph*; GPU/Frustum/Occlusion kırpma, kümelenmiş ileri/ertelenmiş (*Clustered Forward+ / Deferred*) PBR aydınlatma, derleme zamanı shader doğrulaması ve çalışma anı takılmasını (*PSO stutter*) sıfırlayan boru hattı önbellek ısıtması.
- **Çıktı:** `16.67 ms` / `8.33 ms` kare bütçesini aşmayan kararlı grafik boru hattı.

### 1.5 Otoriter Netcode, Tahminleme, Rollback ve Gecikme Telafisi
- **Girdi:** Sıralı istemci girdileri, değişken RTT (`20–200 ms`), paket kaybı ve jitter.
- **Mekanizma:** `MTU <= 1400 B` UDP/QUIC datagramları üzerinde `32-bit ack bitmask`, yedekli girdi çerçeveleri, İstemci Tahminleme (*Client-Side Prediction*), Sunucu Uzlaştırması (*Server Reconciliation*), dövüş/hassas oyunlarda Deterministik *Rollback*, nişancılarda sınırlı pencereli (`<= 200 ms`) Hitbox Geri Sarma ve `AOI` + bit-paketlenmiş snapshot-delta sıkıştırma.
- **Çıktı:** Kauçuklanma (*rubber-banding*) ve IP parçalanması yapmayan otoriter çok oyunculu protokol.

### 1.6 LiveOps Filo Orkestrasyonu, Anti-Cheat ve Telemetri
- **Girdi:** Eşzamanlı oyuncu (CCU) dalgaları, eşleştirme kuyrukları ve hile girişimleri.
- **Mekanizma:** Başsız (*headless*) Linux oyun sunucularının `Agones` üzerinde aktif maçı kesmeden ölçeklenmesi, `Open Match` / `Nakama` ile lobi ve oturum yönetimi, sunucu tarafı kinematik/görüş hattı doğrulaması + istatistiksel anomali tespiti, `Tracy` ve `RenderDoc` ile sürekli performans profilleme.
- **Çıktı:** Düşük maliyetli, hileye dayanıklı küresel canlı oyun operasyonu.

---

## 2. Sabit-Tik Simülasyon, Otoriter Netcode ve Render Mimarisi

```mermaid
flowchart LR
    INPUT["İstemci Girdisi (InputFrame + Sıra No)"] --> PRED["İstemci Tahminleme ve Sabit-Tik ECS (60/120 Hz)"]
    INPUT -->|"UDP / QUIC (MTU <= 1400 B, Son 3 Tik Yedekli)"| AUTH["Otoriter Başsız Sunucu (ECS + Jolt Fizik + AOI)"]
    AUTH --> GUARD["Kinematik Anti-Cheat, Görüş Hattı ve Hitbox Rewind (<=200 ms)"]
    GUARD --> DELTA["Bit-Nicemlenmiş Snapshot-Delta Sıkıştırıcı"]
    DELTA -->|"UDP / QUIC Durum Paketi + 32-Bit Ack Mask"| RECON["Sunucu Uzlaştırması ve Yeniden Simülasyon (Rollback)"]
    RECON --> PRED
    PRED --> INTERP["Görsel İnterpolasyon (alpha = biriktirici / FIXED_DT)"]
    INTERP --> GPU["Vulkan / DX12 / Metal PBR Çerçeve Grafiği (16.67 / 8.33 ms)"]
    LIVEOPS["Open Match + Nakama + Agones Filo Orkestratörü"] -.->|"Oda Tahsisi ve Otomatik Ölçekleme"| AUTH
```

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Alt Disiplin | Açık Kaynak Şampiyonu (`ADOPT`) | Ticari / Endüstri Standardı | Mühendislik Takas ve Seçim Kuralı |
| :--- | :--- | :--- | :--- |
| **Oyun Motoru Çekirdeği** | `Godot 4`, Rust `Bevy` ECS, `O3DE` | `Unreal Engine 5`, `Unity` | Hızlı sahne/2B-3B üretimde `Godot 4`; ultra hafif başsız sunucu ve veri odaklı özel motorda `Bevy`; AAA konsol görselliğinde `UE5`. |
| **Fizik ve Çarpışma** | `Jolt Physics`, `Rapier` (Rust) | NVIDIA `PhysX`, `Havok Physics` | `Jolt` çok çekirdekli ölçeklenme ve çapraz platform deterministik simülasyonda modern açık kaynak şampiyonudur. |
| **Grafik API ve Shader** | `Vulkan`, `wgpu` (`WGSL` / `SPIR-V`), `naga` | `DirectX 12 Ultimate` (`HLSL`), `Metal`, Konsol SDK | Maksimum donanım kontrolü için `Vulkan`/`DX12`; tek kodla masaüstü + WebGPU taşınabilirliği için `wgpu`. |
| **Ağ ve Rollback Katmanı** | Özel UDP / `Quinn` (QUIC), `GGRS`, `GameNetworkingSockets` | Photon Quantum/Fusion, Epic Online Services | Rekabetçi oyunda kendi bit-paketlenmiş Rust/C++ otoriter UDP protokolün sıfır CCU vergisi ve tam determinizm sağlar. |
| **Sunucu Filosu ve LiveOps** | `Agones` (K8s) + `Open Match` + `Nakama` | AWS GameLift, Azure PlayFab, Unity Multiplay | `Agones` durum bilgili aktif maç podlarını korur; çıplak metal + bulut taşma (*cloud-burst*) hibrit maliyetini minimize eder. |
| **CPU ve GPU Profilleme** | `Tracy Profiler` (nanosaniye izi), `RenderDoc` | RAD Telemetry, Microsoft `PIX`, NVIDIA `Nsight` | `Tracy` hem istemci karelerini hem başsız sunucu tiklerini gerçek zamanlı yakalar; `RenderDoc` kare içi GPU durumunu açar. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları (Gate)

### 4.1 Sayısal Simülasyon, Grafik ve Netcode Bütçeleri

| Metrik / Kısıt | Hedef Bütçe | Kırmızı Çizgi (`[P0]` Bloklayıcı) | Ölçüm Yöntemi |
| :--- | :--- | :--- | :--- |
| **İstemci Kare Süresi (CPU + GPU)** | `<= 16.67 ms` (60 FPS) / `<= 8.33 ms` (120 FPS) | `%1 Low > 25.0 ms` veya PSO derleme donması | `Tracy` + `RenderDoc` / GPU zamanlayıcı |
| **Sıcak Döngü Heap/GC Tahsisi** | `0 B / tik` (arena ve sabit havuz) | Sıcak sistemde dinamik tahsis veya GC duraklaması | Özel bellek ayırıcı sayacı |
| **Başsız Sunucu Tik İşlem Süresi** | `<= 4.0 ms` (`60 Hz` sunucuda geniş güvenlik payı) | `p99 > 12.0 ms` tik kayması (*tick drift*) | Çoklu bot yük stres simülasyonu |
| **Tekil UDP/QUIC Paket Boyutu** | `<= 1200 B` (güvenli yük tavanı) | `> 1400 B` (IP parçalanması ve paket kaybı çarpanı) | Protokol serileştirici sınır birim testi |
| **Oyuncu Başına Ağ Bant Genişliği** | `<= 25 KB/sn` (`AOI` + bit-delta sıkıştırma) | `> 100 KB/sn` filtresiz tüm dünya yayını | Ağ trafik telemetrisi |
| **Hitbox Geri Sarma (Lag Comp)** | `<= 180 ms` adil geri sarma penceresi | `> 250 ms` (siper arkasında vurulma / istismar) | Sunucu atış doğrulayıcı sınır testi |

### 4.2 Zorunlu Geçiş Kapıları (Gate Matrisi)

| Kapı Kodu | Tetikleyici Aşama | Zorunlu Kanıt / Doğrulama Komutu | Bloklama Kriteri (`[P0]`) |
| :--- | :--- | :--- | :--- |
| **`G1-Determinism`** | Fizik ve simülasyon | Aynı `InputFrame` dizisiyle çift koşum durum özeti testi | İki koşum arasında tek bitlik durum özeti (*hash*) farkı |
| **`G2-ZeroAllocTick`** | Motor sıcak döngüsü | `cargo test` + tahsis sayacı ve `Tracy` profili | Kare/tik içinde heap tahsisi veya kilitli blokaj |
| **`G3-NetChaos`** | Netcode entegrasyonu | `150 ms` RTT + `±25 ms` jitter + `%5` kayıp simülasyonu | Bağlantı kopması, MTU aşımı veya kalıcı konum sapması |
| **`G4-ServerAuthority`** | Güvenlik / Anti-cheat | Hız hilesi, ışınlanma ve duvar arkası atış enjeksiyon testi | İstemciden gelen geçersiz durum veya hasarın kabul edilmesi |

---

## 5. Sabit-Tik İnterpolasyon ve Ağ Bant Genişliği Matematiği

Fizik kararlılığı ile yüksek yenileme hızlı ekran akıcılığını aynı anda sağlamak için simülasyon biriktiricisi ve bant genişliği denklemi birlikte işletilir:

$$\alpha = \frac{t_{\text{biriktirici}}}{\Delta t_{\text{sabit}}}, \qquad \mathbf{x}_{\text{ekran}} = (1 - \alpha)\,\mathbf{x}_{k-1} + \alpha\,\mathbf{x}_{k}$$

$$B_{\text{istemci}} = f_{\text{gönderim}} \times \left( H_{\text{paket}} + N_{\text{AOI}} \times b_{\text{delta}} \right) \le 25\text{ KB/sn}$$

- Ham `3 x f32` konum + `4 x f32` kuaterniyon (`28 B`) yerine sabit-nokta konum nicemlemesi ve en-küçük-üç (`smallest-three`) `32-bit` kuaterniyon paketlemesi + değişmeyen alan bit maskesi ($b_{\text{delta}}$) kullanılarak varlık başına güncelleme maliyeti `4–9 B` seviyesine indirilir.

---

## 6. Kaçınılması Gereken Anti-Desenler

1. **İstemciye Güvenen Ağ Kodu (`Client-Authoritative`):** *Belirti:* İstemcinin gönderdiği koordinat ve hasar paketini sunucuda simüle etmeden kabul etmek. *Çözüm:* İstemciden yalnızca girdi niyeti (`InputFrame`) al; otoriter durumu sunucuda hesapla.
2. **Gerçek Zamanlı Hareketi TCP veya JSON ile Taşımak:** *Belirti:* Tek bir kayıp pakette tüm hareket akışının donması (*Head-of-Line Blocking*) ve yüksek bant genişliği. *Çözüm:* Sırasız/güvenilmez UDP veya QUIC datagramları üzerinde ikili bit paketleme kullan.
3. **Değişken `deltaTime` ile Doğrudan Fizik Entegrasyonu:** *Belirti:* Farklı FPS alan oyuncuların farklı yüksekliğe zıplaması ve sunucu tahminlemesinin sürekli kayması. *Çözüm:* Sabit `FIXED_DT` biriktiricisi ve render interpolasyonu zorla.
4. **Sıcak Döngüde GC / Heap Çöpü Üretmek:** *Belirti:* Periyodik mikro-donmalar (`%1 Low` çöküşü). *Çözüm:* Nesne havuzları, doğrusal kare arenası ve `SoA` veri yerleşimi uygula.
5. **Çalışma Anında Senkron Shader Derleme (`PSO Hitching`):** *Belirti:* İlk patlama veya yeni materyal ekrana girdiğinde `200 ms` donma. *Çözüm:* Çevrimdışı shader doğrulaması ve yükleme ekranında PSO önbellek ısıtması yap.
6. **Filtresiz Tüm Dünyayı Yayınlamak ($O(N^2)$ Yayın):** *Belirti:* Oyuncu sayısı arttıkça karesel patlayan sunucu trafiği ve istemci belleğinde duvar arkası (*wallhack*) verisi bulunması. *Çözüm:* Sunucuda uzamsal `AOI` ve görüş filtrelemesi uygula.
7. **Sınırsız Lag Compensation Penceresi:** *Belirti:* `500 ms` pingli oyuncunun çoktan duvar arkasına geçmiş rakibi vurabilmesi. *Çözüm:* Hitbox geri sarma penceresini `<= 180-200 ms` tavanıyla sınırla.

---

## 7. Ölçek Kademelerine Göre Mimari Evrim ve Modüller Arası Sözleşme

### 7.1 Ölçek Profilleri (`Nano` -> `Growth` -> `Hyperscale`)
| Ölçek Profili | Motor ve Simülasyon Katmanı | Çok Oyunculu Ağ ve Eşleştirme | Sunucu Filosu ve Gözlemlenebilirlik |
| :--- | :--- | :--- | :--- |
| **`nano`** | `Godot 4` veya tek ikili Rust `Bevy` + `Jolt` sabit-tik çekirdeği | Co-op röle / `Tailscale`-`iroh` veya tek başsız otoriter UDP sunucu | `Tracy` yerel kare/tik profilleme + deterministik bot tekrarı |
| **`growth`** | Özel/hibrit ECS + çevrimdışı doğrulanmış PBR shader + PSO önbelleği | Otoriter 60/120 Hz Snapshot-Delta veya `GGRS` Rollback + `Nakama` | Bölgesel çıplak metal + `Agones` otomatik oda tahsisi |
| **`hyperscale`** | Çok çekirdekli sıfır-tahsisli iş sistemi + GPU-güdümlü sahne kırpma | Küresel bölgesel röle ağı + `Open Match` MMR + dinamik `AOI` ağ bölmeleme | Çıplak metal + çoklu bulut `Agones` taşma filosu + istatistiksel anti-cheat |

### 7.2 Komşu Modüllerle Arayüz Sınırları
- **`00-core-orchestrator` (`CORE-00`):** İstemci-sunucu ikili ağ protokolü sürümlemesi, lobi/eşleştirme REST-gRPC şemaları ve tik determinizm sözleşmesi `CORE-00` ile kilitlenir.
- **`21-sys-platform-native` (`SYS-21`):** SIMD vektörleştirme, özel arena ayırıcılar, düşük gecikmeli UDP soket seçenekleri (`recvmmsg`/`sendmmsg`, `SO_BUSY_POLL`) ve işletim sistemi zamanlayıcı önceliği `SYS-21` standartlarına dayanır.
- **`30-dist-software-data` (`SW-30`):** Kalıcı oyuncu envanteri, MMR derecelendirme işlemleri, sezonluk liderlik tabloları ve tekrar (*replay*) nesne kayıtları `SW-30` ACID veri katmanında tutulur.
- **`50-cloud-sre-netops` (`INF-50`) & `71-re-binary-modding` (`SEC-71`):** Küresel düşük-jitter Anycast/UDP yönlendirme ve `Agones` kümeleri `INF-50` tarafından; yasal çevrimdışı/co-op motor köprüleri (`BepInEx`/`UE4SS`) ise `SEC-71` tarafından yönetilir.
