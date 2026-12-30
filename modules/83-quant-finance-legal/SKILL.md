---
name: linix-83-quant-finance-legal
description: "Beancount düz-metin çift taraflı muhasebe, sızıntısız kantitatif backtesting, Stripe idempotent mutabakat, kriptografi/ZKP, PostHog ve KVKK/GDPR uygulama kılavuzu."
---

# Operasyonel Beceri: Kantitatif Finans, Düz-Metin Muhasebe, Kriptografi ve Uyumluluk (FIN-83)

## Deterministik Uygulama Adımları

### Adım 1: Düz-Metin Çift Taraflı Muhasebe (`Beancount` / `Ledger` + `Fava`)
1. Hesap planını beş temel kökte sabitle: `Assets`, `Liabilities`, `Equity`, `Income`, `Expenses`;
   tüm tutarları `Decimal` (veya kuruş tam sayısı) ile işle, kod tabanında parasal `float` tipini yasakla.
2. Banka ve ödeme sağlayıcı ekstrelerini deterministik ithalatçılarla `.beancount` fişlerine çevir;
   her dönem sonuna `balance` mutabakat iddiası ekle ve `bean-check` ile sıfır bakiye sapmasını doğrula.
3. Hatalı geçmiş işlemleri silme veya üzerine yazma; denetim izini korumak için ters kayıt (*reversal
   posting*) ve açıklamalı düzeltme fişi ekle.

### Adım 2: Önyargısız Kantitatif Zaman Serisi, Risk ve Backtesting
1. Fiyat ve temel veri tablolarını `available_at` (*yayınlanma anı*) sütunuyla `asof join` kullanarak
   birleştir; $t$ anındaki sinyalin $t+1$ veya kapanış sonrası veriyi görmediğini kaydırma testiyle kanıtla.
2. Varlık evrenine işlem görmeyi bırakmış (*delisted*) enstrümanları dahil et; komisyon, alış-satış
   makası ve hacim etkili kayma (*slippage*) olmadan brüt getiriyi tek başına raporlama.
3. Rastgele K-Fold yerine *Purged & Embargoed Walk-Forward* doğrulama uygula; Sharpe, Sortino,
   Maksimum Düşüş ve `%95`/`%99` CVaR (*Expected Shortfall*) metriklerini güven aralığıyla üret.

### Adım 3: `Stripe` İdempotent Ödeme, Abonelik ve Defter Mutabakatı
1. Ödeme ve iade çağrılarında işleme özgü deterministik `Idempotency-Key` gönder; API anahtarlarını
   yalnızca ortam değişkenlerinden (`${STRIPE_WEBHOOK_SECRET}`) oku.
2. Webhook uç noktasında JSON ayrıştırmadan önceki **ham bayt gövdesi** üzerinden `Stripe-Signature`
   (`HMAC-SHA256`) ve zaman penceresini doğrula; `event_id` değerini veritabanında `UNIQUE` kilitli
   tabloya yazarak aynı olayın ikinci kez işlenmesini atomik olarak engelle.
3. Her başarılı tahsilat, komisyon kesintisi, iade ve ters ibrazı (*chargeback*) çift taraflı deftere
   otomatik yansıt; günlük `T+1` mutabakat betiğiyle `Stripe` bakiye raporu ile defteri karşılaştır.

### Adım 4: Uygulamalı Kriptografi, Dijital İmza ve `ZKP` Temelleri
1. Yalnızca denetlenmiş kütüphaneleri kullan: imzada `Ed25519`, anahtar anlaşmasında `X25519`,
   şifrelemede benzersiz nonce ile `ChaCha20-Poly1305` / `AES-256-GCM`, parolada `Argon2id`.
2. Değiştirilemez finansal/uyumluluk günlüklerini `SHA-256` / `BLAKE3` hash zinciri ve Merkle kök
   imzasıyla mühürle.
3. `ZKP` (`Noir` / `Circom` / `Halo2`) devrelerinde tüm genel ve özel girdilerin aralık kısıtlarını
   (*range checks*) açıkça yaz; bozuk tanık (*malicious witness*) üreterek devrenin reddettiğini test et.

### Adım 5: `PostHog` Gizlilik-Öncelikli Analitik ve KVKK / GDPR Yaşam Döngüsü
1. `PostHog` izlemesini açık kullanıcı rızası (*opt-in consent*) alınana dek çerezsiz/anonim kipte tut;
   olay yüklerinden e-posta, telefon, TCKN, kart/IBAN ve ham IP alanlarını şema doğrulayıcıyla kazı.
2. Her kişisel veri tablosu için işleme amacı, hukuki sebep, saklama süresi (`TTL`) ve `DSAR`
   (Veri Sahibi Erişim ve Silme Talebi) kaskad temizleme fonksiyonunu kod ve test olarak tanımla.

## Finans, Kriptografi ve Uyumluluk Hata Triyajı Tablosu

| Arıza Belirtisi | Tipik Kök Neden | Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| Dönem sonu `0.01` kuruş mutabakat farkı | İkili `float` aritmetiği veya tutarsız yuvarlama | Tüm parasal alanları `Decimal` / kuruş `i64` tipine ve `ROUND_HALF_EVEN` kuralına taşı. |
| Backtest Sharpe `> 4.0`, canlıda zarar | Gelecek verisi sızıntısı (*look-ahead*) veya sıfır kayma | Gecikmeli `shift(1)` + `asof join` zorla; gerçekçi makas/komisyon ekle. |
| Mükerrer abonelik/fatura kaydı | Webhook ağ tekrarında eksik `event_id` kilidi | İşlemi `event_id` benzersiz kısıtlı tek bir DB hareketi (*transaction*) içine al. |
| ZKP doğrulayıcı geçersiz kanıtı kabul etti | Eksik kısıtlı (*under-constrained*) devre sinyali | Atama (`<--`) ile kısıt (`===`) ayrımını denetle; aralık ve negatif tanık testi ekle. |

## Uygulama Kontrol Listesi

- [ ] Parasal hesap ve defter katmanında `float` kullanımı `0`; `bean-check` ve `balance` iddiaları temiz.
- [ ] Backtest boru hattında *point-in-time* veri, borsadan çıkan varlıklar ve işlem maliyetleri aktif.
- [ ] `Stripe` entegrasyonunda ham gövde `HMAC-SHA256`, `Idempotency-Key`, `event_id` kilidi ve `T+1` mutabakat var.
- [ ] Kriptografik ilkeller standart, AEAD nonce tekrarı `0` ve ZKP negatif tanık testleri başarılı.
- [ ] `PostHog` PII sızıntı filtresi, rıza kapısı ve KVKK/GDPR `TTL` + `DSAR` silme akışı doğrulandı.

## Deterministik Doğrulama Komutları

```powershell
# 1. Beancount çift taraflı defter denkliği ve bakiye mutabakat denetimi
uv run bean-check ledger/main.beancount

# 2. Parasal float yasağı, sızıntısız backtest, Stripe webhook ve KVKK/DSAR test paketi
uv run ruff check .
uv run pytest -q tests/
```
