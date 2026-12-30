# `EVRENSEL_MIMARI_ATLASI.md` — Silikondan Buluta ve Yapay Zekâya Uçtan Uca Mühendislik Sentezi

Bu atlas, `linix-computer` içindeki 16 bağımsız çekirdek modülünün gerçek bir teknoloji ürününde veya şirkette birbirine **hangi arayüz sözleşmeleriyle** bağlandığını gösterir.

```mermaid
flowchart TD
    M80["80 · Ürün, Şirket & FinOps\n(Vizyon, Lisans, Birim Ekonomi, WBS/DAG)"]
    M00["00 · Baş Mimar & Orkestratör\n(Sözleşme Kilitleme & ADR)"]
    M01["01 · Araştırma & Teknoloji Radarı\n(Birincil Kaynak & SOTA Seçimi)"]

    M10["10 · Silikon & RTL\n(ISA, SystemVerilog/Chisel, GDSII)"]
    M11["11 · PCB & Gömülü\n(KiCad 9, SI/PI, Firmware/UEFI)"]
    M12["12 · MCAD, FEA & Robotik\n(Build123d, STEP, Termal/Yapısal FEA)"]

    M20["20 · İşletim Sistemi Çekirdeği\n(Boot, Bellek, Zamanlayıcı, VFS, eBPF)"]
    M21["21 · Sistem & Platform\n(Rust/C++, Win11/Linux Yerel Kabuk & IPC)"]

    M30["30 · Dağıtık Yazılım & Veri\n(Monolit->Mikroservis, SQL/NoSQL/CRDT)"]
    M31["31 · İstemci & UI Zanaatı\n(DESIGN.md, Masaüstü/Web/Mobil UX)"]
    M32["32 · Mobil & Medya\n(Android/ADB, WebRTC/LiveKit, DSP)"]
    M40["40 · Oyun Motoru & Netcode\n(ECS, Vulkan/WGSL, Fizik, Rollback UDP)"]

    M50["50 · Bulut, Ağ & SRE\n(BGP, K8s/Cilium, IaC, OTel, 3-2-1 Yedek)"]
    M60["60 · AI, ML & Ajan Koşumu\n(MoE/RLVR, vLLM, RAG, 6 Katmanlı Harness)"]
    M70["70 · Güvenlik & Formal Doğrulama\n([P0] Denetim, TLA+/Kani, SBOM, Mor Takım)"]
    M71["71 · Tersine Müh. & Modlama\n(PE/ELF/ABI Analizi, Enstrümantasyon)"]

    M80 --> M00
    M01 --> M00
    M00 --> M10 & M20 & M30 & M40 & M50 & M60
    M10 -->|"ISA + Bellek Haritası + Zamanlama"| M11
    M11 <-->|"STEP / IDF / Termal Bütçe"| M12
    M11 -->|"ACPI / DeviceTree / UEFI"| M20
    M20 -->|"Syscall ABI / io_uring / eBPF / WinNT"| M21
    M21 --> M30 & M31 & M40 & M60
    M30 <-->|"OpenAPI / gRPC / CRDT"| M31 & M32 & M40
    M50 -->|"Ağ, Konteyner, Gözlemlenebilirlik"| M30 & M40 & M60
    M70 -.->|"Zorunlu Kalite & Güvenlik Kapısı"| M10 & M20 & M30 & M40 & M50 & M60
    M71 -.->|"İkili Uyumluluk & Köprü Analizi"| M21 & M40 & M70
```

## Katmanlar Arası Değişmez Sözleşme Noktaları

1. **Silikon ↔ Firmware (`10` ↔ `11`):** Komut seti uzantıları (ISA), bellek-eşlemeli yazmaç haritası (MMIO Register Map) ve kesme numaraları makinece okunabilir tek bir tanımdan (SystemRDL / SVD / DeviceTree `.dts`) üretilir.
2. **Donanım ↔ Mekanik (`11` ↔ `12`):** Kart dış hatları, montaj delikleri, konektör açıklıkları ve ısı yayıcı yüksekliği iki yönlü `STEP AP242` ile doğrulanır; termal güç bütçesi (TDP Watt) FEA/CFD sınır koşulunu belirler.
3. **Firmware ↔ Çekirdek (`11` ↔ `20`):** UEFI bellek haritası, ACPI tabloları veya DeviceTree çekirdeğe donanımı soyutlar; çekirdek kullanıcı alanına kararlı `syscall` ABI'si sunar.
4. **Backend ↔ İstemci / Oyun / Mobil (`30` ↔ `31`/`32`/`40`):** Ağ üzerinden geçen her bayt uygulama kodundan önce Protobuf, OpenAPI 3.1 veya sıfır-kopya ikili paket şemasında (`MTU <= 1400 B` UDP bütçesiyle) kilitlenir.
5. **Uygulama ↔ Altyapı & Güvenlik (`30`/`40`/`60` ↔ `50`/`70`):** Her servis `OpenTelemetry` izlerini standart biçimde dışa vurur, `CycloneDX` SBOM üretir ve `70-sec-verification-redblue` modülünün `[P0]` kapısından geçmeden yayına çıkmaz.
