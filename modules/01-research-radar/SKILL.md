---
name: linix-01-research-radar
description: "Birincil kaynaklardan sıfır halüsinasyonlu teknik doğrulama yapma, çıkış maliyeti hesaplama ve Teknoloji Radarı halkalarını güncelleme kılavuzu."
---

# Operasyonel Beceri: Derin Araştırma ve Teknoloji Radarı (CORE-01)

Bu beceri, yeni bir kütüphane, protokol, derleyici araç zinciri veya donanım IP çekirdeği seçilirken halüsinasyonu sıfırlayan birincil kaynak doğrulama akışını ve `/usr/share/radar/` değerlendirme prosedürünü tanımlar.

## Adım 1: Kaynak Otorite Hiyerarşisi

Her teknik iddiayı aşağıdaki sırayla en üst otoriteden doğrula; üst katman varken alt katmana güvenme:

1. **Seviye 1 (Mutlak Doğruluk):** Resmi standart spesifikasyonları (IETF RFC, IEEE Std, RISC-V Unprivileged/Privileged ISA, JEDEC, USB-IF, PCI-SIG, UEFI/ACPI) ve doğrudan etiketlenmiş kaynak kod ağacı.
2. **Seviye 2 (Resmi Dokümantasyon):** `context7` üzerinden çekilen sürüm sabitli resmi SDK/API referansları, resmi sürüm notları (`CHANGELOG`, `SECURITY.md`) ve NVD / OSV güvenlik veritabanları.
3. **Seviye 3 (Hakemli Bilimsel Kanıt):** USENIX, OSDI, SOSP, ISCA, MICRO, ASPLOS, SIGCOMM, VLDB makaleleri ve tekrarlanabilir açık benchmark paketleri.
4. **Seviye 4 (Reddedilen Kaynaklar):** Sürüm belirtmeyen blog yazıları, doğrulanmamış forum yanıtları ve tedarikçi reklam sunumları (yalnızca ipucu olarak kullanılır, kanıt sayılmaz).

## Adım 2: Bağımlılık Sağlığı ve Çıkış Maliyeti (Lock-in) Matrisi

Her aday bileşeni beş teknik boyutta denetle:

- **CVE ve Bellek Güvenliği:** Son 24 aydaki kritik bellek hatası / yetki yükseltme CVE sayısı, yamalanma hızı ve `unsafe` blok yoğunluğu.
- **Bakım Dayanıklılığı:** Tek geliştirici bağımlılığı (bus factor), kurumsal/vakıf desteği ve son kararlı sürüm tarihi.
- **Şişkinlik (Bloat) Maliyeti:** Geçişli bağımlılık sayısı, derleme süresi etkisi ve ikili boyut artışı.
- **Lisans Uyumluluğu:** `MIT`, `Apache-2.0`, `BSD-3-Clause`, `CERN-OHL-W` gibi izin verici lisanslar ile `GPL`/`AGPL`/ticari EULA sınırlarının hedef modülle uyumu.
- **Çıkış Maliyeti Hesabı:**
  - *Düşük (`<= 2 gün`):* Açık standart arayüz arkasında kapsüllenebilir (ör. standart SQL, POSIX soket, AXI4-Lite).
  - *Orta (`1 - 2 hafta`):* Veri şeması açık ancak çağrı modeli çerçeveye özgü; adaptör katmanı gerektirir.
  - *Yüksek (`> 1 ay`):* Özel ikili format, kapalı derleyici uzantısı veya tüm iş mantığına sızan makro/DSL bağımlılığı.

## Adım 3: Thoughtworks Tarzı Radar Halkası Atama Kuralları

| Radar Halkası | Atama Koşulu | Mühendislik Politikası |
| :--- | :--- | :--- |
| **Adopt** | Üretimde kanıtlanmış, açık standart uyumlu, düşük çıkış maliyetli, temiz CVE geçmişli | Yeni modüllerde ek onay gerektirmeyen varsayılan tercih. |
| **Trial** | Mimari avantajı net, pilot ortamda doğrulanmış ancak uç durumları izlenen | `CORE-00` ADR kaydıyla sınırlı ve geri alınabilir kapsamda kullanılabilir. |
| **Assess** | Yüksek potansiyelli yeni nesil teknoloji, olgunlaşmamış API veya araç zinciri | Üretim yolunda yasak; yalnızca izole prototip ve benchmark dalında incelenir. |
| **Hold** | Bakımsız, yüksek güvenlik riskli, aşırı şişkin veya kırıcı lisans/kilitlenme sorunlu | Yeni kullanımda kesinlikle yasak; mevcut kullanımlar için göç planı açılır. |

## Adım 4: `/usr/share/radar/` Güncelleme Şeması ve Prosedürü

Radar kayıtları dört çeyreğe (`techniques`, `platforms`, `tools`, `languages-and-frameworks`) ayrılarak `/usr/share/radar/<ceyrek>/<id>.toml` altında şu deterministik yapıda tanımlanır:

```toml
[entry]
id = "embassy-rs"
title = "Embassy Async Embedded Rust"
quadrant = "languages-and-frameworks"
ring = "Adopt"
verified_version = "0.7.0"
spdx_license = "MIT OR Apache-2.0"
exit_cost = "Low"
review_due_date = "2027-06-30"
rationale = "Sifir dinamik tahsisli derleme zamani async gorev zamanlayicisi ve resmi HAL olgunlugu."
primary_sources = [
  "https://embassy.dev/book/",
  "https://github.com/embassy-rs/embassy",
]
```

1. Mevcut `/usr/share/radar/index.toml` ve ilgili çeyrek kaydını oku; geçmiş halka geçişlerini (`Trial -> Adopt` veya `Adopt -> Hold`) gerekçesiyle koru.
2. Dokümantasyon ile kaynak kod arasında çelişki varsa etiketli kaynak kod ağacını ve entegrasyon testlerini doğru kabul et; doküman sapmasını rapora not düş.
3. Yetkili bakım görevinde şema doğrulamasından geçirerek `/usr/share/radar/` dizinini atomik biçimde güncelle.

## Adım 5: Açık Uçlu Derin Araştırma, Kapsam Genişletme ve Kör Nokta Keşfi

Kullanıcı yalnızca tek bir kütüphaneyi değil; geniş bir konuyu araştırmayı, sistemin kapsamını büyütmeyi veya **"gözden kaçan kör noktaları ve eksikleri bulmayı"** istediğinde [`workflows/deep-research-and-blindspot-pipeline.md`](../../workflows/deep-research-and-blindspot-pipeline.md) akışını uygula:

1. **5 Eksenli Sorgu Ağacı (Query-Tree DAG):** Tek sorgu yasaktır. Konuyu eşzamanlı olarak şu 5 eksende tara:
   - *Akademik & Standart:* `arxiv` MCP (`arxiv-mcp-server`) + `fetch` MCP ile RFC/IEEE/ISA şartnameleri.
   - *Açık Kaynak & Gerçek Kod:* `exa` MCP + `context7` + `gh search repos/code` ile üretimdeki referans depolar.
   - *Üretim Bütçesi:* Bellek (RSS), $p99$ gecikme, termal/pil etkisi ve FinOps birim maliyeti.
   - *Karşıt-Kanıt (Disconfirmation Search):* *"Why X fails in production"*, göç/post-mortem yazıları ve `osv-scanner` CVE geçmişi.
   - *24-Modül Çapraz Kör Nokta Taraması (Scope Expansion):* [`modules/INDEX.md`](../INDEX.md) listesindeki 24 disiplini kontrol ederek soruda hiç bahsedilmeyen ama canlı sistemde zorunlu olacak komşu katmanları (güvenlik, yerel-öncelikli senkron, gözlemlenebilirlik, a11y, lisans/KVKK, yedekleme/DR) rapora ekle.
2. **Atomik İddia-Kanıt Etiketlemesi:** Rapordaki her kritik iddiayı `[DOĞRULANDI — Seviye 1/2/3]`, `[ÇELİŞKİLİ KANIT]` veya `[HİPOTEZ -> Ar-Ge Deneyi Gerekli]` olarak işaretle.
3. **Negatif Bilgi ve Ar-Ge Devri:** Daha önce denenip elenmiş yaklaşımlar için [`var/memory/experiments.md`](../../var/memory/experiments.md) kaydını oku; yeni deney gerektiren hipotezleri [`workflows/autonomous-rd-and-self-evolution.md`](../../workflows/autonomous-rd-and-self-evolution.md) protokolüne devret.

## Deterministik Kontrol Listesi

- [ ] İncelenen kütüphane/standart sürümü tam semantik versiyon veya spesifikasyon revizyonuyla sabitlendi.
- [ ] `context7`, `exa`, `arxiv` veya `fetch` üzerinden çok-kaynaklı birincil doğrulama ve karşıt-kanıt (post-mortem) araması tamamlandı.
- [ ] 24-Modül çapraz kör nokta taraması yapılarak kullanıcının sormadığı ama eksik kalan komşu disiplinler tespit edildi.
- [ ] CVE geçmişi, SPDX lisansı, geçişli bağımlılık sayısı ve çıkış maliyeti (`Low` / `Medium` / `High`) belirlendi.
- [ ] `Adopt / Trial / Assess / Hold` kararı `/usr/share/radar/` TOML şemasında üretildi ve `./linix radar-audit` sıfır bayat kayıtla geçti.

## Doğrulama Komutları

Uygulayıcı ortamda radar kayıtlarını, bayatlama vadelerini ve bağımlılık sağlığını doğrulamak için kullanılan standart komutlar:

```bash
./linix radar-audit
osv-scanner scan --recursive .
git diff --check
```
