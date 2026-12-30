---
name: linix-40-game-engine-netcode
description: "ECS oyun motoru döngüsü, sıfır-tahsisli 60/120Hz sabit-tik fizik, Vulkan/DX12/Metal shader derleme ve MTU<=1400B otoriter tahminleme/rollback netcode uygulama prosedürü."
---

# `GM-40` Operasyonel Beceri Kılavuzu — Oyun Motoru, Grafik ve Netcode (`L1`)

## 1. Motor, Fizik ve Netcode Seçim Matrisi

| Oyun Türü ve Ölçek | Önerilen Motor & Fizik | Netcode Modeli | Sunucu Tik & Kare Bütçesi |
| :--- | :--- | :--- | :--- |
| **Rekabetçi Nişancı / Aksiyon (8–128 CCU)** | `UE5` / `Bevy` + `Jolt Physics` | Otoriter Sunucu + Tahminleme + Hitbox Rewind | `60/120 Hz` sunucu, `<= 8.33 ms` istemci |
| **Dövüş / Hassas Çerçeve Rekabeti (2–8 CCU)** | Özel Rust `Bevy` / `Godot 4` | Deterministik Sabit-Tik **Rollback Netcode** (`GGRS`) | `60 Hz` kilitli simülasyon, `< 2 ms` rollback |
| **Büyük Ölçekli Açık Dünya / MMO** | `UE5` / Özel C++-Rust Sunucu | Bölgesel Otoriter Mesh + `AOI` + Snapshot-Delta | `20–30 Hz` dünya, `60 Hz` yakın çatışma |
| **2B / Orta Ölçekli 3B Co-op & Bağımsız** | `Godot 4` (GDScript / Rust GDExtension) | Ana-Konuk veya Hafif Otoriter Başsız Sunucu | `60 Hz` sabit fizik, `<= 16.67 ms` kare |
| **Yüksek Yoğunluklu Simülasyon / Strateji** | Rust `Bevy` ECS + Sabit-Nokta Matematik | Deterministik Lockstep / Komut Akışı | `10–30 Hz` komut tiki, bit-özdeş durum özeti |

## 2. Adım Adım Deterministik Uygulama Protokolü

### Adım 1: Çekirdek Döngü Matematiği ve Sabit-Tik (`Fixed Timestep`) İzolasyonu
1. GDD içindeki çekirdek oynanış döngüsünü, hasar/TTK (*Time-to-Kill*) ve ekonomi kaynak akışlarını kod öncesi matematiksel tabloyla veya hızlı Monte Carlo testiyle doğrula; sınırsız enflasyon bırakan formülleri kapat.
2. Fizik ve ağ simülasyonunu render FPS hızından tamamen ayır:
   - Sabit adım `FIXED_DT = 1.0 / 60.0` (veya `1.0 / 120.0`) biriktiricisi kullan.
   - Yavaş karelerde sarmal ölümü (*spiral of death*) engellemek için kare başına maksimum alt adımı (`MAX_SUBSTEPS = 4`) sınırla.
   - Görsel çizimde `alpha = accumulator / FIXED_DT` katsayısıyla `onceki_durum` ve `guncel_durum` arasında interpolasyon yaparak 144/240 Hz monitörlerde pürüzsüz görüntü üret.

### Adım 2: Veri Odaklı `ECS` Yerleşimi ve Sıfır-Tahsis (`Zero-Allocation`) Sıcak Döngü
1. Varlık verilerini önbellek satırı (`64 B`) dostu küçük düz bileşenlere (`Transform`, `Velocity`, `Collider`, `NetState`) ayır; nadiren okunan kozmetik/envanter verilerini soğuk bileşenlere taşı (*hot/cold splitting*).
2. Sıcak oyun ve sunucu döngüsü içinde dinamik heap tahsisini (`Box`, büyüyen `Vec`, `String` formatlama, C# kutulama/LINQ) sıfırla.
3. Mermiler, patlamalar, ses olayları ve ağ datagramları için önceden tahsis edilmiş sabit kapasiteli nesne havuzları (*object pools*) ile kare-başına sıfırlanan doğrusal arena (*frame bump allocator*) kullan.

### Adım 3: PBR Çerçeve Grafiği, Shader Derleme ve `Jolt` Deterministik Fizik
1. Render geçişlerini açık Çerçeve Grafiği (*Frame Graph*) sırasıyla kur: `GPU/Frustum Kırpma -> Derinlik Ön-Geçişi -> Gölge Haritaları -> PBR Yüzey Geçişi -> ACES Ton Eşleme`.
2. Tüm `WGSL`, `HLSL` ve `GLSL` shader kaynaklarını derleme aşamasında doğrula; çalışma anında ilk efekt çiziminde takılma (*PSO hitching*) olmaması için yükleme aşamasında boru hattı durum önbelleğini ısıt.
3. `Jolt Physics` (veya motor çözücüsü) katman maskelerini, yüksek hızlı nesneler için sürekli çarpışma tespitini (`CCD`) ve çapraz platform deterministik derleme bayraklarını sabitle.

### Adım 4: Otoriter UDP/QUIC Netcode (`MTU <= 1400 B`), Tahminleme ve Anti-Cheat
1. Tekil UDP/QUIC paket boyunu IP parçalanmasını önlemek için kesinlikle `<= 1200 B` (mutlak tavan `1400 B`) altında tut; başlığa sıra numarası ve `32-bit ack bitmask` yerleştir.
2. **İstemci Tahminlemesi ve Uzlaştırma:** İstemci yalnızca sıralı `InputFrame` gönderir (paket kaybına karşı son `3` tikin girdisi aynı pakette yedekli taşınır) ve hareketi anında yerel uygular. Sunucudan otoriter `SnapshotDelta` geldiğinde onaylanan tike dönüp kalan girdileri aynı kare içinde sessizce yeniden oynatır (*reconciliation*).
3. **Gecikme Telafisi (Hitbox Rewind) ve Anti-Cheat:** Atış anında sunucu hedef hitbox geçmişini istemcinin görüş zamanına (`t_sunucu - RTT/2 - t_interp`, tavan `<= 200 ms`) geri sarar; hız zarfı, atış sıklığı, cephane ve görüş hattı (*line-of-sight*) doğrulamasından geçmeyen hiçbir vuruşu onaylamaz.
4. **İlgi Alanı (`AOI`):** Uzamsal ızgara kullanarak her oyuncuya yalnızca görüş/etkileşim yarıçapındaki varlıkların bit-nicemlenmiş (*quantized*) farklarını gönder.

## 3. Hata Ayıklama ve Sapma Kurtarma Protokolü
- **Kauçuklanma (*Rubber-Banding*) / Tahmin Sapması:** İstemci ile sunucunun hareket/çarpışma kodunun bit düzeyinde aynı sabit `FIXED_DT` ve aynı hız/sürtünme sabitlerini kullandığını tik bazlı durum özeti (*state hash*) karşılaştırmasıyla doğrula.
- **Kare Süresi Sıçraması (`%1 Low > 16.6 ms`):** `Tracy` CPU dilimlerini ve `RenderDoc` yakalamasını aç; sıcak döngüdeki gizli bellek tahsisini, senkron disk okumasını veya aşırı *draw-call* durum değişimini izole et.

### Referans Sabit-Tik (`Fixed Timestep`) ve İnterpolasyon İskeleti
```rust
const FIXED_DT: f64 = 1.0 / 60.0;
const MAX_SUBSTEPS: u32 = 4;

accumulator += frame_dt.min(0.25);
let mut steps = 0;
while accumulator >= FIXED_DT && steps < MAX_SUBSTEPS {
    prev_state = curr_state;
    step_authoritative_ecs(&mut curr_state, FIXED_DT);
    accumulator -= FIXED_DT;
    steps += 1;
}
let alpha = (accumulator / FIXED_DT) as f32;
render_interpolated(&prev_state, &curr_state, alpha);
```

## 4. Deterministik Doğrulama Komutları
```powershell
# 1. Rust motor / başsız otoriter sunucu / netcode biçim, lint ve birim-simülasyon testleri
if (Test-Path "Cargo.toml") {
  cargo fmt --all -- --check ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  cargo clippy --workspace -- -D warnings ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  cargo test --workspace ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 2. WGSL / GLSL shader derleme zamanı doğrulaması (naga / glslangValidator mevcutsa)
if (Get-Command naga -ErrorAction SilentlyContinue) {
  Get-ChildItem -Recurse -Filter *.wgsl | ForEach-Object { naga $_.FullName }
}

# 3. Godot 4 başsız proje doğrulaması (project.godot mevcutsa)
if ((Test-Path "project.godot") -and (Get-Command godot -ErrorAction SilentlyContinue)) {
  godot --headless --check-only --quit
}
```

## 5. Teslim Öncesi Kalite Kontrol Listesi
- [ ] Sıcak oyun/fizik döngüsünde kare başına dinamik heap/GC tahsisi tam olarak `0 B` mi?
- [ ] Tüm UDP ağ paketleri en kalabalık çatışma senaryosunda dahi `<= 1400 B` MTU sınırının altında mı?
- [ ] `150 ms` RTT, `±25 ms` jitter ve `%5` paket kaybı simülasyonunda durum sapması (*desync*) olmadan oyun akıyor mu?
- [ ] Hız hilesi, duvar arkası vuruş ve paket tekrarı gönderen düşmanca istemci girdileri sunucu tarafından reddediliyor mu?
- [ ] Değişken 30 FPS ve 240 FPS istemcilerde fiziksel zıplama yüksekliği ve hareket hızı özdeş mi?
