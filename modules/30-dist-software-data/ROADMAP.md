# SW-30 Mühendislik Yol Haritası: Yüksek Ölçekli Dağıtık Yazılım ve Veri Mimarisi

Bu doküman; yeni bir yazılım ürününü erken mikroservis karmaşıklığına sokmadan önce temiz bir
**Modüler Monolit** ve **Local-First** çekirdekle kurmak, ardından kanıtlanmış darboğazlarda
**10M+ MAU** ve **%99.999 SLA** kapasiteli küresel dağıtık veri mimarisine taşımak için
hazırlanan L2 mühendislik başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: DDD Modüler Monolit ve Sözleşme Öncelikli Başlangıç
Sistemler dağıtık ağ çağrılarıyla değil, tek bir dağıtılabilir ikili içinde katı Alan-Güdümlü
Tasarım (*Bounded Context*) sınırlarına sahip **Modüler Monolit** olarak başlar:
- Her iş alanı (`identity`, `billing`, `inventory`, `sync`) ayrı bir modül ve ayrı veritabanı
  şema ad alanına sahiptir; modüller arası doğrudan tablo `JOIN` işlemi yasaktır.
- İstemci-sunucu sınırında `OpenAPI 3.1` veya federasyonlu `GraphQL`, yüksek hızlı iç servis
  sınırlarında `gRPC / Protobuf` sözleşmeleri uygulama kodundan önce kilitlenir.
- Mikroservise ayrışma yalnızca bağımsız ölçekleme, izolasyon veya takım dağıtım darboğazı
  telemetriyle kanıtlandığında, zaten temiz olan modül sınırı kesilerek yapılır.

### Aşama 2: Local-First İstemci, CRDT ve CGNAT Arkası P2P (`iroh`)
Ağ kesintilerinde bile anlık (`0 ms` yerel tepki) çalışan modern uygulamalarda birincil durum
kullanıcı cihazındaki `SQLite` (`WAL` modu + `FTS5` tam metin arama) veritabanında tutulur:
- Çok kullanıcılı eşzamanlı çevrimdışı değişiklikler merkezi kilit gerektirmeyen **CRDT**
  (`Automerge`, `Yjs`) veri yapılarıyla deterministik olarak birleştirilir.
- İstemciler arası doğrudan senkronizasyon, CGNAT ve güvenlik duvarları arkasında delik açma
  (*hole-punching*) ve şifreli aktarıcı yedekliliği sunan `iroh` P2P `QUIC` katmanıyla sağlanır.

### Aşama 3: Çok Katmanlı İlişkisel, Dağıtık ve Analitik Veri Mimarisi
Tek bir veri motorunu her iş yüküne zorlamak yerine erişim desenine uygun motor seçilir:
- **OLTP Doğruluk Çekirdeği (`PostgreSQL` -> `Citus` / `CockroachDB`)**: ACID işlemleri ve
  *Transactional Outbox* için temel motor `PostgreSQL`'dir (`PgBouncer` havuzu + okuma
  kopyaları). Tek düğüm yazma tavanı aşıldığında kiracı anahtarıyla `Citus` şardlama veya
  çok bölgeli kesintisiz Raft mutabakatı gerektiğinde `CockroachDB` kullanılır.
- **Yüksek Yazma ve Düşük Gecikmeli Önbellek (`ScyllaDB` + `Valkey`)**: Saniyede milyonlarca
  telemetri/mesaj yazımında çekirdek-başına-şard mimarili `ScyllaDB`; mikrosaniye okuma
  önbelleği, hız sınırlama ve oturum durumunda *singleflight* korumalı `Valkey` konumlanır.
- **Olay Omurgası ve OLAP (`Redpanda` + `ClickHouse` + `DuckDB`/`Polars`)**: Asenkron olay
  akışını C++ tabanlı `Redpanda` taşır. Büyük ölçekli gerçek zamanlı analitik sunucuda
  `ClickHouse`, tek düğüm ve gömülü sıfır-kopya Apache Arrow boru hatlarında `DuckDB` + `Polars` ile işlenir.

### Aşama 4: Sıfır Kesintili Migrasyon, Geri-Basınç ve İdempotensi
`%99.999` erişilebilirlik (yılda `<= 5.26 dakika` toplam kesinti) hedefinde planlı duruş
penceresi yoktur. Tüm şema evrimi genişlet-taşı-daralt (*expand-and-contract*) düzeniyle
yürütülür. Aşırı yük altında yarı-kararlı çöküşleri (*metastable collapse*) önlemek için
sınırlı kuyruk geri-basıncı, uyarlanabilir eşzamanlılık sınırı, bütçeli yeniden deneme ve
zorunlu `Idempotency-Key` tekilliği uygulanır.

### Aşama 5: `TLA+` Formel Modelleme ve Deterministik Simülasyon Testi (DST)
Dağıtık yarış koşulları klasik birim testleriyle yakalanamaz. Kritik mutabakat, lider seçimi,
*outbox* teslimatı ve finansal defter protokolleri kodlanmadan önce **`TLA+`** (TLC / Apalache)
ile tüm durum geçişlerinde doğrulanır. Gerçek uygulama kodu ise sanal saat, sanal ağ (`turmoil`)
ve hata enjekte eden sanal disk üzerinde tek bir `SEED` ile koşan **DST** çatısında binlerce
farklı hata senaryosuna karşı deterministik olarak sınanır.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["Local-First İstemci (SQLite WAL/FTS5 + Automerge/Yjs CRDT)"] -->|"CGNAT P2P QUIC (iroh)"| A
    A -->|"OpenAPI 3.1 / gRPC + Idempotency-Key"| B["Kenar Ağ Geçidi (Hız Sınırı + Yük Atma + Geri-Basınç)"]
    B --> C["DDD Modüler Monolit veya Ayrışmış Çekirdek Servisler"]
    C -->|"Sıcak Okuma (Singleflight + Jitter)"| D["Valkey Bellek İçi Önbellek"]
    C -->|"ACID İşlem + Transactional Outbox"| E["PostgreSQL / Citus veya CockroachDB"]
    C -->|"Yoğun Geniş Sütun Yazma"| F["ScyllaDB Kümesi"]
    E -->|"CDC ve Outbox Okuyucu"| G["Redpanda Olay Akış Omurgası"]
    G --> H["ClickHouse Gerçek Zamanlı OLAP ve DuckDB/Polars Analitik"]
    C --> I["TLA+ Durum Modeli ve Tohumlu Deterministik Simülasyon Testi (DST)"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Mimari Katman | Açık Kaynak Şampiyonu | Ticari / Bulut Endüstri Standardı | Seçim ve Ölçeklenme Kriteri |
| :--- | :--- | :--- | :--- |
| İlişkisel ve Dağıtık SQL | `PostgreSQL` (+ `Citus`), `CockroachDB` | Google Cloud Spanner, AWS Aurora, Oracle RAC | Tek bölge ve şardlı OLTP'de `PostgreSQL`; küresel çok-bölgeli güçlü tutarlılıkta Spanner / `CockroachDB`. |
| Yüksek Verimli NoSQL ve Önbellek | `ScyllaDB`, `Valkey` | AWS DynamoDB, Redis Enterprise | Kuyruk gecikmesi (`p99 < 2 ms`) kritik yüksek yazmada `ScyllaDB`; düşük gecikmeli önbellekte `Valkey`. |
| Olay Akışı ve Mesajlaşma | `Redpanda`, Apache Kafka, `NATS JetStream` | Confluent Cloud, AWS Kinesis / SQS | Kafka uyumlu, sıfır JVM duraklamalı ve düşük operasyon yükü gereken akışlarda `Redpanda`. |
| Sütunsal OLAP ve Veri İşleme | `ClickHouse`, `DuckDB`, `Polars` (Apache Arrow) | Snowflake, Google BigQuery, Databricks | Düşük maliyetli gerçek zamanlı telemetri/OLAP için `ClickHouse`; tek düğüm ve gömülü ETL'de `DuckDB`+`Polars`. |
| Local-First ve Doğrulama | `SQLite`, `Automerge`/`Yjs`, `iroh`, `TLA+`, `turmoil` DST | Antithesis (hipervizör DST), Liveblocks | Çevrimdışı çalışma ve P2P eşlemede `SQLite`+CRDT+`iroh`; deterministik dağıtık testte kod içi DST. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Erişilebilirlik ve Gecikme Bütçesi**:
  - Kritik okuma uçlarında sunucu içi `p99 < 25 ms`, ACID yazma uçlarında `p99 < 75 ms`.
  - Local-First yerel `SQLite` sorgu ve CRDT uygulama gecikmesi `< 5 ms`.
- **Veritabanı ve Kuyruk Kapasite Bütçesi**:
  - Tüm liste sorgularında imleç sayfalama ve `LIMIT <= 100`; işlem başına kilit süresi `< 15 ms`.
  - Tüm bellek içi kanallarda sabit kapasite sınırı ve `%85` dolulukta geri-basınç / yük atma.
- **Önbellek ve Yeniden Deneme Bütçesi**:
  - Önbellek TTL sürelerinde `%10-%20` rastgele *jitter* zorunludur.
  - İstemci yeniden denemeleri en fazla `2` tekrar ve toplam trafiğin `%10` yeniden deneme bütçesiyle sınırlıdır.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-SW30-01` | Sözleşme ve Geriye Uyumluluk Kapısı | `buf lint`, `buf breaking` ve `OpenAPI 3.1` şema doğrulamasının sıfır kırıcı hatayla geçmesi. |
| `G-SW30-02` | Sıfır Kesintili Migrasyon Kapısı | Migrasyonun kilitsiz uygulanması ve `up -> down -> up` çevriminin veri kaybı olmadan geçmesi. |
| `G-SW30-03` | `TLA+` ve Çok Tohumlu DST Kapısı | `TLA+` modelinde `0` değişmez ihlali ve en az `500` PRNG tohumlu ağ/disk hata DST koşumunun geçmesi. |
| `G-SW30-04` | Geri-Basınç ve p99 Yük Kapısı | Hedefin `2x` aşırı yükü altında OOM/çökme yaşanmaması, yük atmanın çalışması ve p99 bütçesine dönüş. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Dağıtık Monolit (Erken Mikroservis Parçalanması)**:
   Tek bir kullanıcı isteğinin 8 ayrı servisi senkron zincirleme çağırması gecikmeyi katlar ve
   birleşik erişilebilirliği $0.999^8 \approx \%99.2$ seviyesine düşürür; önce Modüler Monolit kurun.
2. **İkili Yazma (*Dual-Write*) ile Veritabanı ve Olay Kuyruğu Güncellemek**:
   Veritabanı `COMMIT` edildikten hemen sonra süreç çökerse olay asla yayımlanmaz ve sistem
   kalıcı tutarsızlığa düşer; daima aynı işlem içinde *Transactional Outbox* veya CDC kullanın.
3. **Büyük Tablolarda `OFFSET N LIMIT M` Sayfalaması**:
   Derin sayfalarda yüz binlerce satırın taranıp atılmasına yol açarak veritabanı CPU'sunu
   kilitler; sıralı anahtar üzerinden `(created_at, id) < ($1, $2)` imleç sayfalaması kullanın.
4. **Sınırsız ve Jitter'sız Yeniden Deneme Fırtınası (*Retry Storm*)**:
   Geçici bir yavaşlamada tüm istemcilerin aynı milisaniyede tekrar yüklenmesi servisin tekrar
   ayağa kalkmasını imkansızlaştırır; devre kesici, üstel geri çekilme, *jitter* ve bütçe sınırı koyun.
5. **Duvar Saatine (`SystemTime::now`) Güvenerek Dağıtık Olay Sıralamak**:
   NTP geri sarma ve saat kaymaları nedenselliği bozar; dağıtık sıralamada Lamport / Hybrid
   Logical Clock (HLC) veya Raft/veritabanı monoton sıra numaralarını kullanın.

## 6. Ölçeklenme Evrim Eşikleri ve Modül Sözleşme Matrisi

`SW-30` erken mühendislik şişkinliğini önlemek için mimari geçişleri keyfi tercihlere değil,
ölçülebilir telemetri ve kapasite eşiklerine bağlar:

| Ölçek Aşaması | Aktif Kullanıcı / Yük Eşiği | Önerilen Uygulama ve Veri Topolojisi | Bir Sonraki Aşamaya Geçiş Tetikleyicisi |
| :--- | :--- | :--- | :--- |
| Faz 1: Çekirdek Ürün | `0 - 100K MAU` (`< 2K QPS`) | Tek ikili DDD Modüler Monolit + `PostgreSQL` + Local-First `SQLite` | Tek bir alt alanın CPU/bellek veya yazma IOPS payının `%70`'i aşması. |
| Faz 2: Yatay Okuma ve Önbellek | `100K - 1M MAU` (`2K - 25K QPS`) | Modüler Monolit kopyaları + `PgBouncer` + Okuma Replikası + `Valkey` | Asenkron analitik ve arka plan işlerinin ana OLTP gecikmesini bozması. |
| Faz 3: Olay ve Analitik Ayrımı | `1M - 10M MAU` (`25K - 150K QPS`) | Darboğaz servis ayrışması + *Outbox* -> `Redpanda` + `ClickHouse` / `DuckDB` | Tek birincil `PostgreSQL` düğümünde yazma kilidi ve disk IOPS doyumu. |
| Faz 4: Küresel Çok-Bölgeli | `10M+ MAU` (`150K+ QPS`, `%99.999` SLA) | `Citus` şardlama / `CockroachDB` + `ScyllaDB` + Çok-Bölgeli Aktif-Aktif | Bölgesel veri yerleşimi yasaları ve sıfır bölge-çöküşü kesinti hedefi. |

### Deterministik Simülasyon Testi (DST) Zorunlu Enjeksiyon Senaryoları

1. **Ağ Bölünmesi ve Asimetrik Kayıp**: Kümenin ikiye bölünmesi, tek yönlü paket düşmesi ve
   `%5-%30` rastgele gecikme/yeniden sıralama altında veri kaybı veya çift işlem oluşmamalıdır.
2. **Süreç Çökmesi ve Yarıda Kalan İşlem**: *Transactional Outbox* okuyucusu mesajı yayımladıktan
   hemen sonra işaretleyemeden çöktüğünde, yeniden kalkışta tüketici idempotensisi çift etkiyi önlemelidir.
3. **Saat Sıçraması ve Yavaş Disk**: Sanal saatin ileri/geri kayması ve disk `fsync` gecikmesinin
   `500 ms` üstüne çıkması durumunda kiralama (*lease*) ve liderlik güvenliği korunmalıdır.

