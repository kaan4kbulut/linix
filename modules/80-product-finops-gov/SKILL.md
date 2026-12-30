---
name: linix-80-product-finops-gov
description: "Şirket olgunluk fazı planlama, atomik WBS/DAG görev bölme, açık kaynak/ticari lisans denetimi, bulut/BOM birim ekonomisi, sertifikasyon ve AI FinOps şelalesi becerisi."
---

# Operasyonel Beceri: Teknoloji Şirketi İşletimi, Ürün Planlama ve FinOps (GOV-80)

Bu kılavuz; ürün fikrini atomik mühendislik planına, yasal açıdan temiz lisans mimarisine, sertifikasyon uyumlu süreçlere ve pozitif birim ekonomisine dönüştürmek için uygulanacak deterministik adımları tanımlar.

## Adım 1: Şirket Olgunluk Fazı Teşhisi (`0->1` / `PMF` / `1->N`)

Planlama derinliğini ve altyapı karmaşıklığını şirketin gerçek fazına göre kilitle:

1. **Faz 1 (`0 -> 1` Keşif, MVP ve IP Temizliği):**
   - Tek doğruluk kaynaklı modüler monolit; mikroservis bölünmesi ve aşırı soyutlama yasaktır.
   - İlk günden temiz IP sahipliği, sır hijyeni ve bulaşıcı lisans (`AGPL`/`GPL`) engeli uygulanır.
2. **Faz 2 (PMF ve RFC Mühendislik Kültürü):**
   - Birim ekonomik başabaş noktası ve müşteri tutundurma metrikleri izlenir.
   - Geri dönüşü maliyetli her şema, protokol ve mimari değişiklik kod öncesi yazılı **RFC / ADR** ile onaylanır.
3. **Faz 3 (`1 -> N` IDP, SRE ve Squad Organizasyonu):**
   - Standart servis şablonları sunan İç Geliştirici Platformu (IDP), `%99.9+` SLO ve hata bütçeli SRE işletimi devreye alınır.
   - Ekipler yatay teknoloji katmanına göre değil, uçtan uca müşteri değer alanına sahip otonom **Squad** sınırlarına göre yapılandırılır.

## Adım 2: WBS, Bağımlılık DAG'ı ve Atomik Dikey Dilimleme

Büyük hedefleri paralel ajanların çakışmadan yürütebileceği dikey dilimlere ayır:

1. **Dalga 0 — Sözleşme Kilidi:** Paylaşılan veri yapılarını, API/IPC şemalarını ve veritabanı migrasyon sözleşmesini ilk bağımsız düğüm olarak tanımla.
2. **Atomik Görev Kartı Zorunlu Şablonu (`<= 5 dosya`, `<= 350 satır`):**
   ```markdown
   ### Görev [ID]: <Dikey Dilim Başlığı>
   - **Bağımlılıklar (DAG):** [Önceki Görev ID'leri veya Yok]
   - **Dokunulacak Dosyalar (Maks 5):** `yol/dosya1.rs`, `yol/dosya2.rs`
   - **Bütçe:** <= 5 dosya, <= 350 net satır
   - **Kapsam Dışı:** <Bu görevde KESİNLİKLE dokunulmayacak komşu modüller>
   - **DoR (Başlama Kriteri):** <Gerekli sözleşme ve test verisi hazır>
   - **DoD (Bitiş Kanıtı):** <Çalıştırılacak doğrulama komutu ve beklenen çıktı>
   ```
3. **Paralellik Kuralı:** Aynı DAG dalgasındaki iki görev aynı dosyayı düzenleyemez.

## Adım 3: Açık Kaynak ve Ticari Lisans Uyumluluk Matrisi Denetimi

Bağımlılık ağacındaki (doğrudan ve geçişli) tüm paketleri ürünün dağıtım modeline göre sınıflandır:

1. **Yeşil Sınıf (`MIT`, `Apache-2.0`, `BSD-2/3`, `ISC`):** Ticari kapalı kaynak ve SaaS dağıtımına uygundur; telif metni ve `Apache-2.0` `NOTICE` / patent hükümleri korunur.
2. **Koşullu Sarı Sınıf (`MPL-2.0`, `LGPL-2.1/3.0`):**
   - `MPL-2.0`: Kütüphane dosyaları değiştirilmeden ayrı tutulduğunda güvenlidir; değiştirilen MPL dosyaları açık kalmalıdır.
   - `LGPL`: Yalnızca dinamik bağlama (`.dll`/`.so`/`.dylib`) ile kullanılabilir; statik derlenen gömülü/mobil ürünlerde bloklanır.
3. **Bloklu Kırmızı Sınıf (`GPLv2/v3`, `AGPLv3`, `BSL 1.1`, `SSPL`):**
   - `GPLv3` kapalı kaynak ikiliye bağlanamaz; `AGPLv3` ağ/SaaS üzerinden dahi tüm servis kaynağının açılmasını zorlar; `BSL` ticari sözleşme olmadan üretimde kullanılamaz.

## Adım 4: Birim Ekonomisi, Donanım BOM ve 5 Katmanlı AI FinOps Şelalesi

1. **Bulut Birim Ekonomisi:**
   - `Birim_Maliyet = (Hesaplama + Depolama + Ağ_Çıkışı + Gözlemlenebilirlik) / Aktif_İşlem_Sayısı` formülünü izle.
   - Yazılım ürünlerinde hedef brüt marj `>= %75` olmalı; yüksek ağ çıkışı (egress) ve boşta GPU kapasitesi tasarımda kesilmelidir.
2. **Donanım BOM Optimizasyonu:**
   - Kritik her aktif bileşen (MCU, PMIC, sensör, konnektör) için en az **2 onaylı tedarikçi (AVL)** tanımla.
   - MOQ `100 / 1.000 / 10.000` adet kırılımlarında COGS toplamının hedef satış fiyatının `<= %35` bandında kaldığını doğrula.
3. **5 Katmanlı AI Model ve Kota FinOps Şelalesi:**
   - **Katman 0:** Tam eşleşme ve anlamsal yanıt önbelleği (`0` token maliyeti).
   - **Katman 1:** Deterministik kural motoru, SQL, derleyici veya AST dönüşümü.
   - **Katman 2:** Yerel küçük model veya `fast` katman (sınıflandırma, yönlendirme, yapısal çıkarma).
   - **Katman 3:** `workhorse` katman (standart uygulama kodlaması ve test üretimi).
   - **Katman 4:** `frontier` katman (yalnızca mimari sentez, karmaşık kök neden analizi ve `[P0]` güvenlik/yönetişim kapısı).

## Adım 5: Sertifikasyon Hazırlığı (`CE` / `FCC` / `ISO 27001` / `SOC2`)

1. **Donanım (`CE` / `FCC`):** Ön-sertifikalı RF modül seçimi, erken EMC/EMI topraklama/filtreleme kontrolü ve RoHS/REACH malzeme uyumluluk dosyasını prototip aşamasında başlat.
2. **Yazılım ve Bulut (`ISO 27001` / `SOC2 Type II`):** Değiştirilemez denetim günlüğü (`audit trail`), RBAC en az yetki, şifreli yedekleme geri dönüş testi ve CI/PR onay kanıtlarını ilk sürümden itibaren otomatik topla.

## Yönetişim Kontrol Listesi

- [ ] Şirket fazı (`0->1`, `PMF`, `1->N`) belirlendi ve aşırı mühendislik elendi.
- [ ] Tüm WBS görevleri çevrimsiz DAG üzerinde `<= 5 dosya`, `<= 350 satır` ve `Kapsam Dışı:` sınırıyla yazıldı.
- [ ] Geçişli bağımlılıklar dahil lisans matrisinde onaylanmamış `GPL`/`AGPL`/`BSL` çakışması sıfırlandı.
- [ ] Bulut brüt marjı, çok kaynaklı donanım BOM tablosu ve 5 katmanlı AI FinOps şelalesi sayısallaştırıldı.
- [ ] Hedef pazarın `CE`/`FCC` veya `ISO 27001`/`SOC2` kanıt gereksinimleri WBS paketlerine bağlandı.

## Referans Doğrulama Komutları (CI / Uygulayıcı Tarafından Koşulur)

```bash
cargo deny check licenses
cargo deny check bans
```
