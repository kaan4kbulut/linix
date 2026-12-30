# Çekirdek Yasası 45 — Canlı Model İstihbaratı, Efor Yönlendirme, Kota Şelalesi ve Swarm Orkestrasyonu

> **Amaç:** `linix-computer` üzerindeki hiçbir ajan körlemesine tek bir model veya sabit maksimum düşünme bütçesiyle çalışmaz. Her görev; bilişsel zorluğuna, gecikme gereksinimine ve kullanıcının aktif abonelik/API kota durumuna göre **doğru model sınıfı (`tier`) + doğru akıl yürütme eforu (`effort`) + doğru sürü topolojisi (`swarm`)** ile yürütülür.

---

## 1. Dinamik Test-Zamanı Hesaplama ve 5 Kademeli Efor Seçimi (*Effort Routing*)

Ajanlar alt-ajan başlatırken veya `./linix models recommend` (`linix_recommend_model` MCP) üzerinden karar verirken [`/etc/models/registry.toml`](../etc/models/registry.toml), [`/etc/models/domain-routing.toml`](../etc/models/domain-routing.toml) ve [`/usr/share/models/MODEL_VE_EFOR_MATRISI.md`](../usr/share/models/MODEL_VE_EFOR_MATRISI.md) içindeki 5 efor kademesini uygular:

1. **`minimal` (`fast` sınıfı):** Basit dosya listeleme, biçim/şema kontrolü, başlık üretimi, log ayıklama. *Aşırı düşünme (*overthinking*) cezasını ve gecikmeyi sıfırlar.*
2. **`low` (`fast` / `workhorse`):** Paralel doküman/kod ön-keşfi, rutin CRUD ve şablon dosya üretimi, deterministik test koşumu.
3. **`medium` (`workhorse` — Varsayılan Üretim Kademesi):** Standart modül kodlama, yüksek zanaatlı UI/UX bileşenleri, API/veritabanı entegrasyonu ve birim test yazımı.
4. **`high` (`workhorse` / `frontier`):** Çok modüllü mimari tasarım, sözleşme kilitleme, karmaşık hata ayıklama, `[P0]` güvenlik incelemesi ve çok-kaynaklı derin araştırma sentezi.
5. **`xhigh` (`frontier` — Yalnızca Yüksek Kaldıraçlı Sorunlar):** Çekirdek/RTL/eşzamanlılık formal kanıtları, 2-hata salınım kesici eskalasyonu, kriptografik/finansal doğrulama ve 27-modül kör nokta kırmızı takım denetimi. *Basit görevlerde `xhigh` kullanmak kota israfı ve aşırı-düşünme sapması yarattığı için yasaktır.*

---

## 2. Canlı Model Takibi (`models.dev` Senkronu)

- Model yetenekleri, bağlam pencereleri ve birim maliyetler ezberden tahmin edilmez.
- `./linix models sync` komutu [`https://models.dev/api.json`](https://models.dev/api.json) açık model veritabanından güncel modelleri anahtarsız çeker ve yerel önbelleği günceller.
- Her ajan çalışmaya başlarken aktif model ve alan eşlemesini [`/etc/models/registry.toml`](../etc/models/registry.toml) ile [`/usr/share/models/BENCHMARK_OZETI.md`](../usr/share/models/BENCHMARK_OZETI.md) üzerinden okur.

---

## 3. Sıfır-Sır Hesap Yönetimi ve Kota Devre Kesici Şelalesi (*Quota Waterfall*)

1. **Sıfır-Sır Kimlik Doğrulama:** Hiçbir hesap jetonu veya API anahtarı sistem dosyalarına yazılmaz; `./linix accounts` yalnızca hangi CLI oturumlarının ve ortam değişkenlerinin hazır olduğunu (`HAZIR / YOK` boolean) denetler, `./linix login <saglayici>` resmi OAuth akışını başlatır.
2. **Kota ve 5-Saatlik Pencere Koruması:**
   - Arka plan otomasyonları ve toplu dosya taramaları kullanıcının etkileşimli `frontier` abonelik kotasını yakamaz; önce `fast#low` veya yerel GPU (`Ollama`) katmanına yönlendirilir.
   - Bir sağlayıcı `429 Rate Limit` veya kota sınırına ulaştığında `./linix quota hit <saglayici>` ile soğuma (*cooldown*) işaretlenir ve trafik [`/etc/accounts/quota-policy.toml`](../etc/accounts/quota-policy.toml) şelalesindeki sıradaki aktif sağlayıcıya devredilir; korunan etkileşimli sınır modeller (`neon`, `carbon`, `helium`, `hydrogen`) arka plan otomasyonlarında kullanılmaz.

---

## 4. Karatahta (*Blackboard*) + Git Worktree Sürü (*Swarm*) Disiplini

- 2'den fazla bağımsız dosya alanında paralel üretim gerektiren görevlerde tek bağlam penceresi şişirilmez; [`/etc/swarms/topologies.toml`](../etc/swarms/topologies.toml) topolojileri (`./linix swarm`) kullanılır.
- Yazma yetkili her paralel sürü işçisi `var/worktrees/<swarm-id>/<rol>` altında ayrı bir `git worktree` dalında (`wt/<swarm-id>/<rol>`) çalışır ve ortak durumu `var/run/swarm/<swarm-id>/BOARD.md` karatahtasına yazar. Ana çalışma ağacında iki ajanın aynı anda dosya düzenlemesi kesinlikle yasaktır.
