# GOV-80 Mühendislik Yol Haritası: Teknoloji Şirketi İşletimi, Ürün Planlama ve FinOps

Bu belge, `80-product-finops-gov` modülünün stratejik işletim el kitabı ve `L2` yönetişim referansıdır. Ham bir mühendislik fikrinden küresel ölçekte çalışan, hukuki ve düzenleyici açıdan zırhlı, yüksek brüt marjlı bir teknoloji şirketine geçişin tüm ürün planlama, lisans uyumluluğu, sertifikasyon ve FinOps kurallarını tanımlar.

---

## 1. Fikirden Küresel Teknoloji Şirketine Yaşam Döngüsü Aşamaları

### Faz 1: `0 -> 1` Keşif, MVP ve Fikri Mülkiyet (IP) Çekirdeği
- **Ürün ve Mimari Odak:** Doğrulanmış tek bir kritik müşteri problemini uçtan uca çözen en yalın dikey ürün (MVP). Dağıtık mikroservis karmaşası yerine tek doğruluk kaynaklı, hızlı konuşlandırılan modüler monolit tercih edilir.
- **IP ve Hukuki Temizlik:** İlk satırdan itibaren temiz oda (clean-room) kod mülkiyeti, katkıcı/danışman fikri mülkiyet devir disiplini ve CI üzerinde otomatik bulaşıcı lisans (`AGPLv3`/`GPLv3`) blokajı kurulur.

### Faz 2: Ürün-Pazar Uyumu (PMF), RFC Kültürü ve Atomik Üretim Motoru
- **RFC ve Ajan-Optimize ADR Kültürü:** Ürün-pazar uyumu yakalandığında sözlü kararlar yerini 1-2 sayfalık, sayısal kısıt ve reddedilen alternatifleri içeren yazılı **RFC / ADR** belgelerine bırakır.
- **Atomik Dikey Dilimleme (WBS & DAG):** Tüm geliştirme işleri İş Kırılım Yapısı (WBS) ve çevrimsiz bağımlılık grafiği (DAG) ile modellenir. Her iş paketi **`<= 5 dosya`**, **`<= 350 satır`** net değişiklik, açık **`Kapsam Dışı:`** sınırı, giriş ön koşulu (**DoR**) ve deterministik doğrulama komutlu bitiş kriteriyle (**DoD**) paralel ajanlara dağıtılır.
- **Birim Ekonomisi Doğrulaması:** Müşteri veya işlem başına bulut, AI token ve destek maliyetinin gelirle pozitif ölçeklendiği matematiksel olarak kanıtlanır.

### Faz 3: `1 -> N` Küresel Ölçeklenme, IDP, SRE ve Squad Organizasyonu
- **İç Geliştirici Platformu (IDP):** Dağıtım, gözlemlenebilirlik, sır yönetimi, SBOM ve uyumluluk kanıtlarını tek komutluk "altın yol" (golden path) şablonlarına gömerek bilişsel yükü düşürür.
- **Hata Bütçeli SRE İşletimi:** Hizmet düzeyi hedefleri (SLO, ör. `%99.95` erişilebilirlik) ve hata bütçesi (error budget) sürüm hızını yönetir; hata bütçesi tükendiğinde yeni özellik akışı durup kararlılık mühendisliğine geçilir.
- **Otonom Squad Topolojisi:** Ekipler "ön yüz ekibi / veritabanı ekibi" gibi yatay silolara değil, bir iş alanının ürün, kod, veri ve operasyon sorumluluğunu uçtan uca taşıyan gevşek bağlı **Squad** birimlerine ayrılır.

### Aşama 4: Sürekli FinOps, Donanım BOM ve Küresel Sertifikasyon Yönetişimi
- **Bulut ve AI FinOps:** Rezervasyon/spot kapasite dengesi, sıfır-egress depolama seçimi ve 5 katmanlı AI model/kota şelalesiyle marj erimesinin önlenmesi.
- **Donanım BOM ve Tedarik Dayanıklılığı:** DFM (Üretilebilirlik İçin Tasarım), çoklu onaylı tedarikçi listesi (AVL), ömür sonu (EOL) çip takibi ve kademeli MOQ maliyet optimizasyonu.
- **Sertifikasyon Mühendisliği (Compliance-as-Code):** Donanımda `CE` ve `FCC` EMC/RF uyumluluğu; kurumsal yazılımda `ISO 27001` ve `SOC2 Type II` kontrollerinin son dakika evrak işi yerine mimariye gömülü otomatik kanıtlarla yürütülmesi.

---

## 2. Şirket İşletimi, Atomik Planlama ve FinOps Akış Diyagramı

```mermaid
flowchart TD
    A["Ürün Fikri & Şirket Fazı (Faz 1: 0->1 / Faz 2: PMF / Faz 3: 1->N)"] --> B["RFC / ADR Sözleşme Kilidi & IP Temizliği"]
    B --> C["Lisans Kapısı (MIT/Apache-2.0 Onay, GPL/AGPL/BSL Denetimi)"]
    C --> D["WBS & Çevrimsiz DAG (Atomik Görev <= 5 Dosya / <= 350 Satır)"]
    D --> E["5 Katmanlı AI FinOps Şelalesi (K0 Önbellek -> K1 Kural -> K2 Fast -> K3 Workhorse -> K4 Frontier)"]
    E --> F["Birim Ekonomisi & Donanım BOM Kapısı (Brüt Marj >= %75 / Çoklu AVL)"]
    F --> G["Sertifikasyon Otomasyonu (ISO 27001 / SOC2 / CE / FCC Kanıtları)"]
    G --> H["Küresel Teslimat (IDP Altın Yol + SRE Hata Bütçesi + Squad İşletimi)"]
```

---

## 3. Açık Kaynak ve Ticari Lisans Uyumluluk Matrisi

| Lisans Sınıfı | Kapalı İkili Dağıtım | Ticari SaaS / Ağ Sunumu | Patent & Kaynak Yükümlülüğü | Yönetişim Politikası (`GOV-80`) |
|---|---|---|---|---|
| `MIT` / `BSD-2/3` / `ISC` | Tam Serbest | Tam Serbest | Telif ve lisans metnini koruma | **Yeşil:** Varsayılan onaylı lisans ailesi. |
| `Apache-2.0` | Tam Serbest | Tam Serbest | Açık patent lisansı + `NOTICE` koruması | **Yeşil:** Kurumsal patent güvencesi yüksek standart (`GPLv2` uyumsuz). |
| `MPL-2.0` | Serbest (Dosya sınırı) | Tam Serbest | Yalnızca değişen MPL dosyalarını açma | **Koşullu Yeşil:** Kütüphane kendi dosyalarında izole tutulduğunda onaylı. |
| `LGPL-2.1` / `LGPL-3.0` | Yalnızca Dinamik Bağlama | Serbest | Statik bağlamada yeniden bağlama nesnesi şart | **Sarı:** Masaüstü DLL/`.so` ile koşullu; statik gömülü/mobil hedefte bloklu. |
| `GPLv2` / `GPLv3` | **Kesin Yasak** | Serbest (İkili dağıtım yoksa) | Bağlanan tüm türev eserin kaynağını açma | **Kırmızı (İkili):** Dağıtılan ticari yazılım, cihaz ve SDK'larda bloklu. |
| `AGPLv3` | **Kesin Yasak** | **Kesin Yasak** | Ağ etkileşiminde tüm servis kaynağını açma | **Mutlak Blok:** Ticari SaaS ve arka uç sistemlerinde sıfır tolerans. |
| `BSL 1.1` / `SSPL` | Kısıtlı / Ticari Sözleşme | **Yasak / Kısıtlı** | Üretim veya yönetimli hizmet yasağı içerir | **Kırmızı:** Yazılı ticari lisans anlaşması olmadan üretime alınmaz. |

---

## 4. Açık Kaynak Şampiyonları ve Ticari Endüstri Standartları

| İşletim ve Yönetişim Katmanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Seçim Kriteri ve Mimari Denge |
|---|---|---|---|
| Yol Haritası, WBS ve ADR | Depo-içi Markdown ADR/DAG, `Plane` | Linear, Jira Enterprise | Ajanların doğrudan okuyabildiği Git-içi ADR/DAG + hızlı ekip takibinde Linear. |
| Lisans ve Bağımlılık Yönetişimi | `cargo-deny`, `ORT`, `ScanCode Toolkit` | FOSSA, Black Duck | Her PR'da saniyeler içinde deterministik lisans blokajı için `cargo-deny` + `ORT`. |
| Bulut Birim Maliyet (FinOps) | `OpenCost`, Prometheus maliyet metrikleri | Vantage, CloudHealth, Kubecost | Servis ve kiracı başına gerçek zamanlı birim maliyet görünürlüğü için `OpenCost`. |
| AI Kota ve Model Yönlendirme | `LiteLLM` Proxy, OTel `gen_ai` muhasebesi | Cloudflare AI Gateway, Portkey | 5 katmanlı FinOps şelalesi, bütçe kesici ve sağlayıcı yedekliliği için merkezi ağ geçidi. |
| İç Geliştirici Platformu (IDP) | `Backstage`, GitOps (`ArgoCD` / `Flux`) | Cortex, Port, Humanitec | Faz 3 (`1->N`) Squad ölçeğinde servis standartlarını korumak için GitOps + `Backstage`. |
| Sertifikasyon & Uyumluluk | `OpenSCAP`, Compliance-as-Code betikleri | Vanta, Drata | `ISO 27001`/`SOC2` kanıt toplama otomasyonunda kodlanmış kontroller temeldir. |

---

## 5. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

| Yönetişim Boyutu | Sayısal Kısıt / Hedef Metrik | Doğrulama Kapısı (Gate) | Bloklayıcı Başarısızlık Koşulu |
|---|---|---|---|
| Atomik Görev Dilimi | `<= 5 dosya`, `<= 350 satır`, `%100` `Kapsam Dışı:` alanı | WBS ve PR dilim denetçisi | Tek görevde çoklu katman şişmesi veya eksik DoR/DoD komutu |
| DAG Paralellik Hijyeni | Döngüsel bağımlılık `= 0`, aynı dalgada dosya çakışması `= 0` | DAG topolojik sıralama doğrulaması | İki paralel ajanın aynı dosyaya eşzamanlı atanması |
| Lisans Temizliği | Onaysız `GPL`/`AGPL`/`BSL` bağımlılık sayısı `= 0` | `cargo deny check licenses` / `ORT` | Geçişli bağımlılıktan sızan copyleft veya kısıtlı lisans |
| Bulut Birim Ekonomisi | Yazılım brüt marjı `>= %75`, haftalık anomali eşiği `<= %10` | FinOps birim maliyet panosu | Kullanıcı/işlem artışından daha hızlı büyüyen altyapı faturası |
| Donanım BOM Sağlığı | Kritik parça başına `>= 2` AVL kaynak, COGS `<= %35` MSRP | BOM maliyet ve tedarik riski incelemesi | Tek tedarikçiye bağlı kritik entegre veya negatif donanım marjı |
| AI Kota Şelalesi Verimi | Toplam istek hacminin `>= %80`'i `K0-K3` katmanlarında | OTel model katmanı dağılım raporu | Basit ayrıştırma/sınıflandırma yükünün doğrudan `frontier` yakması |
| Sertifikasyon Hazırlığı | `%100` değişmez denetim izi (yazılım), ön-EMC kontrolü (donanım) | `SOC2`/`ISO 27001` ve `CE`/`FCC` ön kapısı | Denetim izi olmayan yönetici işlemi veya EMC filtresiz RF kartı |

---

## 6. Kaçınılması Gereken Anti-Desenler

1. **Erken Kurumsallaşma (Faz 1'de Faz 3 Karmaşası):** Henüz ilk 10 müşterisi olmayan MVP aşamasında çok kümeli Kubernetes, mikroservis ağı ve ağır onay komiteleri kurarak mühendislik hızını sıfırlamak.
2. **Yatay Silo Görev Bölme:** Özellikleri "önce tüm arka uç, haftaya tüm ön yüz" şeklinde yatay kesip entegrasyon sonunda çalışmayan parçalar biriktirmek; her zaman sözleşme kilidi sonrası uçtan uca dikey dilim kullan.
3. **Kapsam Kayması (Scope Creep) Korumasız Görev Kartı:** `Kapsam Dışı:` sınırı yazılmadığı için bir ajanın küçük bir özellik eklerken komşu 20 dosyayı yeniden yazıp birleştirme çakışması yaratması.
4. **Geçişli (Transitive) AGPL/GPL Tuzağı:** Ana kütüphanenin `MIT` lisansına güvenip alt bağımlılık ağacından sızan `AGPLv3` bileşenini SaaS ürününe sokarak tüm şirket fikri mülkiyetini riske atmak.
5. **Şelalesiz Tek Katmanlı `Frontier` Tüketimi:** Önbellek, regex/SQL veya küçük/hızlı modelle milisaniyede çözülecek rutin işlemleri doğrudan en pahalı sınır modele gönderip brüt marjı yok etmek.
6. **Tek Kaynaklı (Single-Source) Donanım BOM:** Alternatif ayak izi veya ikinci tedarikçisi olmayan tek bir çipe tasarım bağlayıp tedarik darlığında üretimi aylarca durdurmak.
7. **Son Dakika Sertifikasyon Yaması:** Kurumsal satış veya gümrük aşamasına gelindiğinde `SOC2` denetim izlerini veya `CE`/`FCC` EMI korumasını sıfırdan eklemeye çalışarak yeniden tasarım maliyetine katlanmak.

---

## 7. L2 Derin Referans: Birim Ekonomisi Denklemleri, AI FinOps Şelalesi ve Sertifikasyon Matrisi

### 7.1 Bulut, AI ve Donanım Birim Ekonomisi Denklemleri
FinOps kararları sezgisel maliyet tahminleriyle değil, aşağıdaki birim marj denklemleriyle kilitlenir:

```text
# 1. Yazılım & AI SaaS Brüt Marj Denklemi (Hedef >= %75)
COGS_kullanici = C_hesaplama + C_depolama + C_ag_cikisi + SUM(Istek_i * Token_i * Fiyat_katman_i)
Brut_Marj      = (ARPU - COGS_kullanici) / ARPU

# 2. Donanım Ürünü Birim Maliyet ve Fiyatlandırma Zarfı (Hedef COGS <= %35 MSRP)
COGS_donanim   = BOM_parca(MOQ) + PCB_dizgi + Test_fire + Sertifikasyon_amortismani + Lojistik_gumruk
```

### 7.2 5 Katmanlı Yapay Zekâ Model ve Kota FinOps Yönlendirme Tablosu
| Şelale Katmanı | Yürütme Motoru | Tipik Görev Sınıfı | Hedef Trafik Payı | Gecikme / Maliyet Zarfı |
|---|---|---|---|---|
| **K0 — Önbellek** | Tam özet + Anlamsal önbellek | Tekrarlayan sorgular, sabit doküman yanıtları | `%20 - %35` | `< 10 ms`, sıfır token maliyeti |
| **K1 — Deterministik** | Derleyici, AST, SQL, Regex, Kural motoru | Şema doğrulama, biçimlendirme, kesin hesaplama | `%20 - %30` | `< 5 ms`, sıfır model maliyeti |
| **K2 — Yerel / `fast`** | Nicelemiş yerel model veya `fast` API | Triyaj, sınıflandırma, etiketleme, kısa özet | `%25 - %35` | `< 250 ms`, minimum birim maliyet |
| **K3 — `workhorse`** | Orta-yüksek kapasiteli üretim modeli | Atomik görev kodlaması (`<= 5 dosya`), test yazımı | `%10 - %20` | Dengeli gecikme ve üretim kotası |
| **K4 — `frontier`** | En üst akıl yürütme / sınır model | Mimari RFC/ADR, karmaşık kök neden, `[P0]` denetim | `<= %5 - %10` | Sıkı kota tavanı ve eskalasyon şartlı |

### 7.3 Küresel Sertifikasyon ve Düzenleyici Mühendislik Kontrol Matrisi
| Sertifikasyon | Hedef Ürün / Pazar | Mimariye İlk Günden Gömülecek Mühendislik Kontrolleri |
|---|---|---|
| **`ISO 27001`** | Küresel Kurumsal Bilgi Güvenliği | Varlık/sır envanteri, risk kayıt defteri, RBAC en az yetki, şifreli yedek geri yükleme tatbikatı |
| **`SOC2 Type II`** | Kuzey Amerika / Küresel B2B SaaS | Değişmez denetim günlüğü (`audit log`), 2-kişilik/bağımsız PR onayı, otomatik CI güvenlik kapısı arşivleri |
| **`CE` (AB)** | Avrupa Ekonomik Alanı Donanım | EMC direktifi ön-taraması, LVD elektriksel güvenlik izolasyonu, RoHS/REACH malzeme uyumluluk dosyası |
| **`FCC` (ABD)** | Kuzey Amerika RF / Elektronik | `FCC Part 15` kasıtlı/kasıtsız emisyon sınırı, ön-sertifikalı RF modül kullanımı, kesintisiz toprak düzlemi |

### 7.4 Olgunluk Fazına Göre Zorunlu Çıktı (Deliverable) Geçiş Kapısı
1. **Faz 1 -> Faz 2 Geçişi (`0->1` -> `PMF`):** Çalışan dikey MVP, `%100` temiz IP ve lisans taraması, temel birim maliyet ölçümü ve tekrarlanabilir tek-komut dağıtım betiği tamamlanmış olmalıdır.
2. **Faz 2 -> Faz 3 Geçişi (`PMF` -> `1->N`):** Pozitif katkı marjı, yazılı RFC/ADR arşiv disiplini, otomatik regresyon/güvenlik CI kapıları ve `ISO 27001`/`SOC2` (donanımda `CE`/`FCC`) teknik kanıt otomasyonu devrede olmalıdır.
3. **Faz 3 Sürekli İşletim (`1->N`):** IDP altın yol şablonları, hata bütçesiyle yönetilen SRE nöbet döngüsü ve dosya/servis sınırları ayrıştırılmış bağımsız Squad mimarisiyle doğrusal olmayan ekip ölçeklenmesi sağlanır.

