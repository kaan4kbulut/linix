---
name: linix-30-dist-software-data
description: "Modüler monolitten dağıtık mimariye geçiş, sözleşme öncelikli API, local-first SQLite/CRDT/iroh, çok katmanlı veri motorları ve TLA+/DST doğrulama kılavuzu."
---

# Operasyonel Beceri: Yüksek Ölçekli Dağıtık Yazılım ve Veri Mimarisi (SW-30)

## Deterministik Uygulama Adımları

### Adım 1: Kapasite Hesabı, DDD Modül Sınırı ve Sözleşme Kilidi
1. Eşzamanlı kullanıcı, okuma/yazma oranı, ortalama mesaj boyutu ve p99 gecikme hedefinden
   saniyelik sorgu (QPS), ağ bant genişliği ve yıllık depolama büyümesini hesapla.
2. Alanı ayrık *Bounded Context* modüllerine ayır; her modül yalnızca kendi şema ad alanındaki
   tablolara erişsin, modüller arası çapraz SQL `JOIN` kullanımını mimari testle yasakla.
3. API sınırını koddan önce `proto/*.proto` veya `openapi.yaml` içinde tanımla:
   - Tüm koleksiyon uçlarında `OFFSET` yerine imleç (*keyset/cursor*) sayfalaması ve `LIMIT <= 100`.
   - `buf lint` ve `buf breaking` ile geriye dönük tel uyumluluğunu otomatik doğrula.

### Adım 2: Local-First İstemci, CRDT ve `iroh` P2P Senkronizasyonu
1. İstemci tarafı `SQLite` bağlantısını her açılışta deterministik pragmalarla başlat:
   `PRAGMA journal_mode = WAL; PRAGMA synchronous = NORMAL; PRAGMA foreign_keys = ON; PRAGMA busy_timeout = 5000;`.
2. Yerel tam metin aramasını `FTS5` sanal tablolarıyla, çevrimdışı çok kullanıcılı ortak belge
   durumunu ise çakışmasız yakınsayan `Automerge` veya `Yjs` CRDT günlükleriyle kur.
3. CGNAT arkasındaki cihazları eşlemek için `iroh` (Ed25519 uç kimliği, doğrudan `QUIC` delik
   açma + aktarıcı yedeği ve BLAKE3 doğrulanmış veri akışı) senkronizasyon kanalını bağla.

### Adım 3: Çok Katmanlı Veri Motoru Seçimi ve Sıfır Kesintili Migrasyon
1. İş yükü profiline göre veri katmanını eşle:
   - ACID işlemsel çekirdek: `PostgreSQL` (yatay şardlamada `Citus`, çok bölgeli Raft için `CockroachDB`).
   - Düşük kuyruk gecikmeli yoğun yazma: `ScyllaDB`; sıcak önbellek: *singleflight* korumalı `Valkey`.
   - Olay akışı: `Redpanda` / Kafka; OLAP analitik: `ClickHouse` ve gömülü `DuckDB` + `Polars`.
2. Şema değişikliklerini 3 aşamalı *expand-and-contract* deseniyle uygula:
   - Faz 1 (Genişlet): Boş bırakılabilir sütunu veya `CREATE INDEX CONCURRENTLY` indeksini ekle.
   - Faz 2 (Taşı): Çift yazmayı etkinleştir ve geçmiş satırları küçük partilerle (*batch*) doldur.
   - Faz 3 (Daralt): Tüm okuyucular yeni sütuna geçtikten sonra eski sütunu kaldır.
3. Veritabanı ve olay akışı arasında ikili yazma (*dual-write*) yapma; aynı ACID işlem içinde
   `outbox` tablosuna yazıp CDC/okuyucu işçisiyle `Redpanda` konusuna aktar.

### Adım 4: Geri-Basınç, İdempotensi ve Kilit Disiplini
1. Tüm yazma uçlarında `Idempotency-Key` başlığını istek özetiyle birlikte benzersiz anahtarda
   sakla; ağ tekrarlarında işlemi yeniden koşturmadan kaydedilmiş deterministik sonucu dön.
2. Her kuyruk, bağlantı havuzu ve işçi kanalına sabit üst kapasite koy; doluluk eşiğinde
   erken yük atma (`HTTP 429` / `gRPC RESOURCE_EXHAUSTED`) ve *jitter*'lı geri çekilme uygula.
3. Veritabanı işlemi veya `Mutex` açıkken harici ağ çağrısı beklemeyi kod inceleme kapısıyla engelle.

### Adım 5: `TLA+` Protokol Modelleme ve Deterministik Simülasyon Testi (DST)
1. Mutabakat, replikasyon, *outbox* ve bakiye/envanter durum makinelerinin güvenlik
   değişmezlerini (`TypeOK`, `NoLostUpdate`, `IdempotentApply`) `.tla` modelinde doğrula.
2. Saat, ağ ve disk arayüzlerini sanal simülatör arkasına soyutla; tek bir `u64` PRNG tohumuyla
   paket kaybı, ağ bölünmesi, saat sıçraması ve disk hatası enjekte eden DST testlerini koştur.

## Dağıtık Sistem Arıza Triyajı Tablosu

| Üretim / Test Belirtisi | Kök Neden | Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| Bağlantı Havuzu Tükenmesi | İşlem (`BEGIN`) içinde yavaş harici API beklemesi | Ağ çağrısını işlem dışına çıkar ve *Transactional Outbox* desenine geç. |
| Önbellek Çöküşü (*Stampede*) | Popüler anahtarın TTL süresi dolunca binlerce eşzamanlı DB sorgusu | *Singleflight* istek birleştirme ve `%15` rastgele TTL *jitter* ekle. |
| Nadir Veri Tutarsızlığı | Ağ bölünmesi + yeniden sıralanan mesaj yarışı | Durum geçişini DST içinde başarısız `SEED` ile yeniden üretip monoton sürüm kontrolü koy. |

## Uygulama Kontrol Listesi

- [ ] API sözleşmesi (`OpenAPI 3.1` / `Protobuf`) kilitlendi ve `buf breaking` kontrolünden geçti.
- [ ] Tüm liste sorgularında imleç (*cursor*) sayfalaması ve sert `LIMIT` sınırı tanımlı.
- [ ] Yerel `SQLite` motorunda `WAL`, `busy_timeout = 5000` ve `foreign_keys = ON` etkin.
- [ ] Migrasyonlar genişlet-daralt uyumlu, kilitsiz ve `up -> down -> up` döngüsünden geçti.
- [ ] Açık veritabanı işlemi veya kilit içinde hiçbir harici ağ çağrısı bulunmuyor.
- [ ] Tüm yazma uçları `Idempotency-Key` korumalı ve tüm kuyruklar sınırlı geri-basınca sahip.
- [ ] Kritik dağıtık protokol `TLA+` modelinden ve çok tohumlu DST kaos testinden geçti.

## Deterministik Doğrulama Komutları

```powershell
# 1. Protobuf / API sözleşme lint ve geriye uyumluluk kapısı
buf lint
buf breaking --against .git#branch=main

# 2. Şema migrasyon doğrulaması ve çalışma alanı birim/entegrasyon testleri
sqlx migrate info
cargo test --workspace

# 3. Çok tohumlu Deterministik Simülasyon Testi (DST) kaos koşumu
cargo test --package dist-sim --release -- --nocapture
```
