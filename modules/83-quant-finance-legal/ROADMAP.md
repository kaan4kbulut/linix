# FIN-83 Mühendislik Yol Haritası: Kantitatif Finans, Düz-Metin Muhasebe, Kriptografi ve Uyumluluk

Bu doküman; kuruş düzeyinde hatasız çift taraflı muhasebe defterleri, istatistiksel sızıntılardan
arındırılmış kantitatif finans motorları, idempotent ödeme sistemleri, uygulamalı kriptografi / `ZKP`
devreleri ve KVKK/GDPR uyumlu ürün analitiği inşa etmek için hazırlanan L2 başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Git-Tabanlı Düz-Metin Çift Taraflı Muhasebe (`Beancount` / `Ledger` + `Fava`)
Finansal doğruluk kaynağının temel kuralı değiştirilemezlik (*immutability*) ve çift taraflı denkliktir:
- Her işlem toplamı sıfıra eşit borç/alacak bacaklarıyla sabit ölçekli `Decimal` (veya en küçük birim
  `i64` kuruş) olarak kaydedilir; `IEEE 754` ikili kayan nokta tipleri kesin olarak yasaktır.
- Düz-metin `.beancount` / `.journal` dosyaları Git altında PR incelemesi, `bean-check` otomatik CI
  doğrulaması, FIFO/LIFO döviz/varlık lot maliyet bazı ve `Fava` web denetim arayüzüyle yönetilir.

### Aşama 2: Kantitatif Zaman Serisi, Risk Matematiği ve Sızıntısız Backtesting
Kantitatif araştırmada en büyük tehlike geçmişe aşırı uyum (*overfitting*) ve veri sızıntısıdır:
- **Önyargı Kalkanı**: Sinyal motoru yalnızca karar anında kamuya ulaşmış (*point-in-time / asof*)
  kayıtları görür (*zero look-ahead bias*) ve tarihsel evren borsadan çıkarılmış/iflas etmiş varlıkları
  kapsar (*zero survivorship bias*).
- **Piyasa Sürtünmesi ve Risk**: Komisyon, alış-satış makası, borçlanma maliyeti ve hacme bağlı kayma
  (*slippage*) düşüldükten sonra *Purged & Embargoed Walk-Forward* pencerelerinde Sharpe, Sortino,
  Maksimum Düşüş ve kuyruk riski (`CVaR` / *Expected Shortfall*) raporlanır.

### Aşama 3: Ödeme, Abonelik Mühendisliği ve `T+1` Mutabakat (`Stripe`)
Ödeme ağ geçidi ile iç muhasebe defteri arasındaki dağıtık durum senkronizasyonu hatasız kurulur:
- Giden tüm tahsilat/iade istekleri deterministik `Idempotency-Key` taşır.
- Gelen `Stripe` webhook olayları ham bayt gövdesi üzerinde `HMAC-SHA256` imzası, zaman penceresi ve
  veritabanı `event_id UNIQUE` kısıtıyla tekilleştirilir; abonelik geçişleri deterministik durum
  makinesiyle sürülür ve her gün `T+1` otomatik bakiye-defter mutabakatı koşturulur.

### Aşama 4: Uygulamalı Kriptografi, Dijital İmza ve Sıfır-Bilgi Kanıtları (`ZKP`)
- **Denetlenmiş Kriptografik Omurga**: Dijital imzada `Ed25519`, anahtar değişiminde `X25519`,
  şifrelemede `ChaCha20-Poly1305` / `AES-256-GCM`, parola türetmede `Argon2id` ve değiştirilemez
  denetim günlüklerinde `BLAKE3` / `SHA-256` Merkle ağaçları kullanılır.
- **Gizlilik Koruyan Kanıtlar (`ZKP`)**: Ham bakiyeyi veya kimliği ifşa etmeden rezerv yeterliliği
  (*Proof of Reserves*), eşik/yetki doğrulaması ve kural uyumluluğu kanıtlamak için `Noir`, `Circom`
  veya `Halo2` devreleri kurulur; tüm sinyaller eksik kısıt (*under-constrained*) riskine karşı sınanır.

### Aşama 5: Gizlilik-Öncelikli Ürün Analitiği (`PostHog`) ve KVKK / GDPR Yaşam Döngüsü
`PostHog` analitik ve özellik bayrağı (*feature flag*) altyapısı açık rıza kapısı, AB/yerel veri
yerleşimi ve otomatik PII maskeleme ile çalıştırılır. Kod tabanında Veri İşleme Envanteri (*RoPA*),
saklama süresi (`TTL`) imha işleri ve Veri Sahibi Başvurusu (`DSAR` dışa aktarım + silme kanıtı)
yerleşik mühendislik kontrolü olarak sunulur.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["Finansal Olaylar, Piyasa Verisi ve Kullanıcı Rıza Bağlamı"] --> B{"Alt Sistem Yönlendirmesi"}
    B -->|"Ödeme ve Abonelik"| C["Stripe İdempotent API + Ham Gövde HMAC Webhook + event_id Kilidi"]
    B -->|"Kantitatif Araştırma"| D["Point-in-Time Asof Veri + Purged Walk-Forward + CVaR / Maliyet Modeli"]
    B -->|"Kriptografi ve ZKP"| E["Ed25519 / AEAD / Merkle Günlüğü + Noir-Circom-Halo2 Kısıt Devresi"]
    B -->|"Ürün Analitiği ve KVKK"| F["PostHog Rıza Kapısı + PII Süzgeci + TTL ve DSAR Yaşam Döngüsü"]
    C --> G["Beancount / Ledger Düz-Metin Çift Taraflı Defter (Kesin Decimal)"]
    D --> H["Frontier Doğrulama Kapısı (bean-check + T+1 Mutabakat + Sızıntı ve Kısıt Testi)"]
    E --> H
    F --> H
    G --> H
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Finans ve Uyumluluk Alanı | Açık Kaynak Şampiyonu | Ticari / Platform Endüstri Standardı | Mühendislik Tercih Gerekçesi |
| :--- | :--- | :--- | :--- |
| Çift Taraflı Muhasebe Defteri | `Beancount`, `Ledger` / `hledger`, `Fava` | NetSuite, QuickBooks, SAP FI | Tam Git sürümlemesi, PR tabanlı mali denetim, programlanabilir ithalat ve sıfır satıcı kilidi. |
| Kantitatif Analiz ve Backtest | `Polars`/`DuckDB` `asof`, `SciPy`, `cvxpy` | Bloomberg PORT, QuantConnect Cloud, Barra | Nokta-zamanlı veri üzerinde tam şeffaf maliyet/kayma modellemesi ve sıfır kara-kutu varsayım. |
| Ödeme ve Kriptografi / ZKP | `RustCrypto` / `ring`, `Noir`, `Circom`, `Halo2` | `Stripe` Billing, AWS KMS / CloudHSM | Ödeme ağında `Stripe` küresel uyumluluğu; doğrulama ve gizlilik kanıtında açık kaynak ZKP devreleri. |
| Ürün Analitiği ve Gizlilik | `PostHog` (Açık Kaynak / Self-Host) | Amplitude, Mixpanel, OneTrust | Veri egemenliği, olay şeması üzerinde tam PII kontrolü ve özellik bayrağı + analitik birleşimi. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Muhasebe ve Ödeme Mutabakat Bütçesi**:
  - Parasal veri tiplerinde `float`/`double` kullanım sayısı `0`.
  - Çift taraflı defter denkliği ve `T+1` `Stripe`-Defter mutabakat toleransı tam `0.00` birim.
  - Mükerrer işlenen webhook olayı veya çift tahsilat oranı `%0`.
- **Kantitatif Backtest Güvenilirlik Bütçesi**:
  - Gelecek verisi (*look-ahead*) sızıntısı `0` (gelecek satırları maskelendiğinde geçmiş sinyaller `%100` sabit).
  - Raporlanan her stratejide açık komisyon + makas + kayma duyarlılık matrisi zorunlu.
- **Kriptografi ve KVKK / GDPR Bütçesi**:
  - Özel/ev yapımı şifreleme algoritması `0`, AEAD nonce çakışması `0`, eksik kısıtlı ZKP sinyali `0`.
  - Analitik olay yüklerinde maskelenmemiş PII alanı `0`; `DSAR` silme/dışa aktarım SLA hedefi `< 72 saat` otomasyon hazırlığı.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-FIN83-01` | Kesin Ondalık ve Defter Denkliği Kapısı | Statik analizde parasal `float` `0`; `bean-check` ve `T+1` mutabakat testinin `0.00` farkla geçmesi. |
| `G-FIN83-02` | Sızıntısız Backtest ve Risk Kapısı | Nedensellik (gelecek maskeleme) testinin, işlem maliyeti stres testinin ve CVaR raporunun doğrulanması. |
| `G-FIN83-03` | İdempotent Webhook ve Kripto/ZKP Kapısı | `HMAC-SHA256` sahte/tekrar olay reddi, `event_id` tekilleştirme ve ZKP sahte tanık reddi testinin geçmesi. |
| `G-FIN83-04` | PostHog PII ve KVKK/GDPR DSAR Kapısı | Analitik şemada PII sızıntısının `0` olması; `TTL` temizleme ve `DSAR` silme/taşınabilirlik testinin geçmesi. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Bakiye, Fiyat veya Vergi Tutarlarını `f64` (`float`) ile Temsil Etmek**:
   `0.1 + 0.2 != 0.3` yuvarlama birikimiyle mutabakatı bozar; daima sabit ölçekli `Decimal` veya kuruş tam sayısı kullanın.
2. **Zaman Serisi Backtestinde Rastgele `train_test_split` veya Kapanış Sonrası Veri Kullanmak**:
   Geleceği geçmişe sızdırarak canlıda çökecek hayali kâr eğrileri üretir; yalnızca `asof join` ve *Purged Walk-Forward* uygulayın.
3. **JSON Ayrıştırılmış Gövde Üzerinden Webhook İmzası Doğrulamaya Çalışmak**:
   Boşluk ve anahtar sırası değiştiği için `HMAC-SHA256` doğrulaması kırılır veya atlanır; daima ham bayt gövdesini doğrulayın.
4. **ZKP Devresinde Atama ile Kısıtı Karıştırmak (*Under-Constrained Witness*)**:
   Kötü niyetli saldırganın keyfi sahte kanıt üretmesine yol açar; her ara sinyali cebirsel kısıtla kilitleyip negatif test yazın.
5. **Analitik Olaylarına Ham E-posta, İsim veya Tam IP Göndermek**:
   KVKK ve GDPR kapsamında ağır veri ihlali doğurur; istemci/vekil sınırında PII kazıma ve anonim kimlik zorunlu tutun.

## 6. Modüller Arası Sözleşme ve Entegrasyon Matrisi

1. **`00-core-orchestrator` Entegrasyonu**: Gerçek para transferi, canlı ödeme iadesi, vergi dönemi
   kapanışı ve yasal uyumluluk onayları insan incelemesi (HITL) olmadan yürütülmez.
2. **`70-sec-verification-redblue` Entegrasyonu**: Tüm kriptografik anahtar yaşam döngüsü, ZKP kısıt
   devreleri ve `Stripe` webhook uçları `SEC-70` tehdit modellemesi ve negatif güvenlik testinden geçer.
3. **`80-product-finops-gov` Entegrasyonu**: `Beancount` defter çıktıları ve `PostHog` dönüşüm/kohort
   metrikleri `GOV-80` birim ekonomisi, SaaS gelir metrikleri ve FinOps bütçe tablolarını besler.
