# `RADAR_PROTOKOLU.md` — Birincil Kaynak Araştırması ve Teknoloji Radarı Yönetimi

> **Temel İlke:** `linix-computer` statik bir bilgi deposu değildir; teknoloji eskidikçe kendi bilgisini yenileyen yaşayan bir işletim sistemidir. Hiçbir araç, dil, model veya mimari kulaktan dolma blog yazılarıyla seçilmez.

---

## 1. Dört Radar Halkası (Thoughtworks / SOTA Uyarlaması)

Her teknoloji [`2026-SOTA-MATRISI.md`](./2026-SOTA-MATRISI.md) içinde tam olarak dört halkadan birine yerleştirilir:

| Halka | Anlamı | Yeni Projede Kullanım Kuralı |
| :--- | :--- | :--- |
| **`ADOPT` (Benimse)** | Üretimde kanıtlanmış, düşük bakım yüküne sahip, açık standartlı varsayılan tercih. | Doğrudan birincil tercih olarak kullanılır. |
| **`TRIAL` (Dene)** | Ciddi avantaj sağlayan, olgunlaşmakta olan teknoloji; kontrollü modüllerde kullanılır. | İzole modül sınırı ve geri dönüş planıyla kullanılır. |
| **`ASSESS` (Araştır)** | Ufuktaki yüksek potansiyelli sıçrama; laboratuvar ve kıyaslama (*benchmark*) aşamasında. | Üretim çekirdeğine sokulmaz; PoC/lab içinde sınanır. |
| **`HOLD` (Terk Et / Kaçın)** | Daha iyi, güvenli veya hafif alternatifi çıkmış ya da teknik borç üreten yaklaşım. | Kullanıcı açıkça istemedikçe yeni projelerde **seçilmez**. |

---

## 2. Birincil Kaynak Doğrulama Sırası (Sıfır Halüsinasyon)

Bir yapay zekâ ajanı veya insan mühendis yeni bir kütüphane, protokol veya model değerlendirirken şu sırayı izler:

1. **Resmi Spesifikasyon ve Canlı Doküman:** `context7` MCP sunucusu, resmi SDK/API referansı, IETF RFC, IEEE/ISA spesifikasyonu veya resmi sürüm notları (*Release Notes / Changelog*).
2. **Kaynak Kod ve Depo Sağlığı:** Açık kaynak lisans türü (`MIT`, `Apache-2.0`, `MPL-2.0`, `GPLv3`, `BSL`), son 6 aydaki bakım etkinliği, güvenlik açıkları (`osv-scanner` / RustSec / CVE geçmişi) ve bağımlılık ağacı ağırlığı.
3. **Deterministik Ölçüm:** Bellek ayak izi (RSS), soğuk başlangıç süresi, $p99$ gecikme ve derleme süresi. Pazarlama grafiklerine değil, tekrarlanabilir test çıktısına güvenilir.
4. **Çıkış Maliyeti (*Exit Cost / Lock-in*):** Kapalı bir bulut veya ticari araca bağlanılıyorsa açık kaynak protokol eşleniği (ör. S3 API, OpenTelemetry, PostgreSQL tel protokolü, OpenAPI/gRPC, STEP AP242) var mı kontrol edilir.

---

## 3. Sistem İçinde Güncelleme Akışı

Yeni bir teknoloji doğrulandığında veya mevcut bir araç eskidiğinde:
1. `./linix radar "<Teknoloji>" "<Adopt|Trial|Assess|Hold>" "<Birincil kaynak kanıtı ve etkisi>"` komutu çalıştırılır (veya [`kesifler/`](./kesifler/) altına tarihli kayıt eklenir).
2. Karar kalıcıysa [`2026-SOTA-MATRISI.md`](./2026-SOTA-MATRISI.md) ve ilgili `/modules/<id>/ROADMAP.md` güncellenir.
3. `./linix build && ./linix check && ./linix sync` ile tüm cihazlara ve ajanlara yayılır.
