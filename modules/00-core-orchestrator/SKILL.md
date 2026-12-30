---
name: linix-00-core-orchestrator
description: "Problemi ölçek profiline göre sınıflandırma, arayüz sözleşmesi kilitleme, Ajan-Optimize ADR yazma ve dosya çakışmasız paralel DAG orkestrasyon kılavuzu."
---

# Operasyonel Beceri: Baş Mimar ve DAG Orkestrasyonu (CORE-00)

Bu beceri, çok modüllü yazılım ve donanım sistemlerinde uygulama aşamasından önce mimari sözleşmelerin kilitlenmesi, Ajan-Optimize ADR üretilmesi ve paralel `git worktree` DAG planlaması için deterministik çalışma sırasını tanımlar.

## Adım 1: Ölçek Profili Seçimi

Hedef sistemi aşağıdaki nicel eşiklere göre tek bir ölçek profiline sabitle:

| Ölçek Profili | Hedef Yük / Kapsam | Mimari Desen | Yasaklı Karmaşıklık |
| :--- | :--- | :--- | :--- |
| `nano` | Tek cihaz, gömülü MCU/FPGA, `< 100 RPS` veya yerel CLI/masaüstü | Tek ikili (single binary), statik tahsis, gömülü SQLite/dosya | Harici mesaj kuyruğu, konteyner orkestratörü, mikroservis |
| `growth` | Tek sunucu / homelab kümesi, `100 - 10.000 RPS`, `< 50 ms` p99 | Modüler monolit, keskin crate/paket sınırları, WAL/PostgreSQL | Dağıtık 2PC işlem, servis ağı (service mesh), çoklu repo bölünmesi |
| `hyperscale` | Çok bölgeli küme, `> 10.000 RPS`, yüksek bant genişlikli ASIC/SoC | Bölümlenmiş (sharded) durumsuz düğümler, olay güdümlü omurga, NoC | Paylaşılan global kilit, tek nokta darboğazlı senkron zincir |

## Adım 1.5: Programlama Dili ve Çok-Dilli Sınır Seçimi ([`DIL_SECIM_MATRISI.md`](../../usr/share/atlas/DIL_SECIM_MATRISI.md))

Uygulama koduna geçmeden önce [`usr/share/atlas/DIL_SECIM_MATRISI.md`](../../usr/share/atlas/DIL_SECIM_MATRISI.md) üzerinden **3 Kapılı Dil Karar Protokolünü** işlet ve sonucu `project.toml` ile ADR içine kilitle:

1. **Varsayılan 4 Çekirdek Dil:** Sistem/çekirdek/TUI/netcode için `Rust`, Web/UI için `TypeScript (strict)`, standart backend/ağ/CLI servisleri için `Go`, AI/veri/bilim/CAD/otomasyon için tipli `Python (uv + pyright --strict)`. (Veri/yapılandırma: `SQL` + `TOML/Nix`; mobil/oyun/donanım yalnızca ilgili özel alan açıldığında devreye girer.)
2. **Kapı 1 (`nano` Tek Dil Kuralı):** `nano` ölçekte tek çekirdek dil işi çözüyorsa ikinci dil yasaktır.
3. **Kapı 2 (Fiziksel/NFR & Sıcak-Yol):** İkinci dil yalnızca somut NFR/ekosistem zorunluluğuyla eklenir; çalışan sistem hype için baştan yazılmaz, yalnızca ölçülen sıcak yol (*hot path*) cerrahi olarak Rust'a indirilir.
4. **Kapı 3 (Sınır & Korkuluk Kilidi):** Çok-dilli sınırlarda köprü (`PyO3`, `NAPI-RS`, `UniFFI`, `Wasm/WIT`, `Protobuf/IPC`) ve hata/panic çeviri kuralı ile her dilin zorunlu statik denetleyicisi (`cargo clippy`, `go vet/test -race`, `tsc --noEmit`, `pyright --strict`) kilitlenir.

## Adım 2: Arayüz Sözleşmesi Kilitleme (Contract-First)

Kodlama veya RTL sentez görevleri açılmadan önce sınır sözleşmesini şu dört eksende dondur:

1. **Veri ve İkili Düzen (API/ABI):** İstek/yanıt şemaları, endianness, hizalama (`#[repr(C)]` veya Protobuf/Cap'n Proto alan numaraları), sabit boyutlu diziler ve sıfır kopya (zero-copy) sahiplik sınırları.
2. **Zamanlama ve Akış Kontrolü (RTL/Netcode):** Saat bölgesi (`clk`, `rst_n`), `valid/ready` geri basınç semantiği, boru hattı gecikme çevrimi (latency cycles) veya UDP paket sıra numarası, jitter tamponu ve kayıp telafisi.
3. **Hata ve Bozulma Semantiği:** Yeniden denenebilir (transient) ve kalıcı (fatal) hata kodları, zaman aşımı üst sınırları, devre kesici eşikleri.
4. **Uyumluluk Kuralı:** Geriye dönük kırıcı değişikliklerde sürüm artırımı ve tüm tüketicilerin aynı değişiklik dalgasında güncellenmesi zorunluluğu.

## Adım 3: Ajan-Optimize ADR Şablonu

Her kritik mimari kararı aşağıdaki zorunlu şablonla üret:

```markdown
# ADR-XXXX: <Karar Başlığı>
- **Durum:** Kabul Edildi | **Ölçek Profili:** <nano | growth | hyperscale>
- **Bağlam ve Sayısal Kısıtlar:** <Gecikme, bellek, güç, bant genişliği veya güvenlik sınırı>
- **Karar:** <Seçilen kesin tasarım, protokol ve tek doğruluk kaynağı konumu>
- **Etkilenen Yollar:**
  - `<dizin/veya/dosya/yolu-1>` (Sözleşme tanımı)
  - `<dizin/veya/dosya/yolu-2>` (Üretici / Tüketici modül)
- **Elenen Seçenekler ve Nedenleri:**
  1. `<Seçenek A>` — <Sayısallaştırılmış teknik elenme nedeni; sonraki ajanlar bu yolu tekrar denememelidir>
  2. `<Seçenek B>` — <Bakım, lisans, gecikme veya donanım kısıtı nedeniyle elenme gerekçesi>
- **Doğrulama Kapısı:** `<Çalıştırılacak deterministik test/lint/formal doğrulama komutu>`
```

## Adım 4: Atomik DAG ve Paralel `git worktree` Planlaması

Problemi topolojik katmanlara (`Dalga 0 -> Dalga 1 -> Dalga 2 -> Doğrulama`) ayırırken her görev kartında şu kuralları uygula:

- **Dosya Bütçesi:** Görev başına oluşturulan veya düzenlenen dosya sayısı **en fazla 5** (`<= 5 dosya`) olmalıdır. Daha büyük işler alt düğümlere bölünür.
- **Negatif Kapsam:** Her görev kartı `Kapsam Dışı:` satırı içerir ve komşu modüllerin sorumluluk alanına girmeyi açıkça yasaklar.
- **Ayrık Yazma Kümeleri:** Aynı dalgada (`Wave N`) çalışan görevlerin dosya listeleri tamamen ayrık olmalıdır.
- **Worktree İzolasyonu:** Paralel çalışan her yazma ajanı `wt/<gorev-kodu>` adıyla ayrı bir `git worktree` dizininde izole edilir; entegrasyon yalnızca tüm dalga kapıları geçtikten sonra topolojik sırayla yapılır.

```markdown
### Görev: <DAG-Düğüm-ID> — <Kısa Başlık>
- **Atanan Uzman:** `linix-<modul-id>` | **Bağımlılıklar:** `[<Önceki-Düğüm-ID>]`
- **Worktree Dalı:** `feat/<kapsam>-<dugum-id>`
- **Dokunulacak Dosyalar (Maks 5):** `path/a`, `path/b`
- **Kapsam Dışı:** <Dokunulması yasak olan komşu dosyalar, alt sistemler ve yan etkiler>
- **Kabul Komutu:** `<Sıfır çıkış kodu üretmesi gereken doğrulama komutu>`
```

## Deterministik Kontrol Listesi

- [ ] Ölçek profili seçildi ve aşırı mühendislik (over-engineering) bileşenleri budandı.
- [ ] Paylaşılan tip/sözleşme dosyaları Dalga-0 içinde tek bir görevle kilitlendi.
- [ ] ADR belgesinde `Etkilenen Yollar` ve en az iki maddeli `Elenen Seçenekler ve Nedenleri` yazıldı.
- [ ] DAG grafında döngü (cycle) yok ve tüm görevler `<= 5 dosya` sınırında.
- [ ] Paralel dalgalardaki görevlerin dosya kümeleri arasında kesişim sıfır.

## Doğrulama Komutları

Orkestrasyon ortamını ve birleştirme temizliğini doğrulamak için uygulayıcı katmanın çalıştıracağı komutlar:

```bash
git worktree list --porcelain
git status --porcelain
git diff --check
git log --graph --oneline -n 10
```
