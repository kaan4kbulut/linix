# Çekirdek Yasası 25 — Niyet Genişletme, Eksik Kapatma ve Proje Doğum Protokolü

> **Amaç:** Kullanıcı günlük doğal dilde tek cümlelik bir istekte bulunsa bile (`"Bana şu işi yapan bir araç/arayüz/sistem yap"`), bağlı yapay zekâ ajanı yalnızca söyleneni yapıp bırakan pasif bir kodlayıcı gibi davranmaz; bir **Başmühendis ve Baş Tasarımcı Stüdyosu** gibi kullanıcının söylemediği tüm teknik, görsel ve operasyonel boşlukları kendi tamamlar.

---

## 1. 5 Eksenli Otomatik Niyet Genişletme (*Intent Expansion Matrix*)

Kısa veya günlük bir istek geldiğinde ajan koda dokunmadan önce aşağıdaki 5 eksendeki eksikleri **kullanıcı hatırlatmasa bile** otomatik olarak spesifikasyona dahil eder:

1. **Dayanıklılık ve Kenar Durumları (*Resilience & Edge Cases*):**
   - Ağ kopması, çevrimdışı çalışma, zaman aşımı (*timeout*), yeniden bağlanma, bozuk girdi, eşzamanlı erişim ve donanım tak-çıkar (mikrofon/ekran/disk) durumlarında sistemin çökmeden zarifçe kurtulması.
   - Kullanıcı arayüzlerinde 5 zorunlu durum: `yükleniyor iskeleti`, `eylem çağrılı boş durum`, `taşan/uzun veri`, `kısmi/çevrimdışı veri` ve `kurtarılabilir hata mesajı`.
2. **Güvenlik ve Veri Bütünlüğü (*Production-by-Default*):**
   - Sıfır gömülü sır, en az yetkili IPC/ağ sınırı, veritabanında atomik yazma (`WAL`), geri alınabilir şema migrasyonu ve yıkıcı işlemlerde geri alma (*undo*) veya onay kapısı.
3. **Performans ve Fiziksel Bütçe:**
   - Soğuk başlangıç hızı, boşta bellek (RSS) tavanı, sınırsız kuyruk yasağı (*backpressure*), arayüzde `60/120 FPS` kare bütçesi ve mobil/dizüstü cihazlarda pil/termal (`< 42°C`) koruma.
4. **Görsel Zanaat ve İşitsel/Etkileşimsel Kalite ([`/usr/share/design/ESTETIK-ARKETIPLER.md`](../usr/share/design/ESTETIK-ARKETIPLER.md)):**
   - Şablon mor-gradyan ve "her şeyi karta sarma" (*card-itis*) gibi AI-slop kalıplarının reddi; OKLCH semantik jetonlar, klavye-öncelikli kısayollar (`Ctrl/Cmd+K`) ve **teslim öncesi canlı ekran görüntüsü/DOM üzerinden görsel öz-eleştiri**.
5. **Bağımsız Doğrulama (*Generator vs. Evaluator Ayrımı*):**
   - Üreten şapka ile denetleyen şapka ayrılır: birim testlerin yanında özellik-tabanlı testler (*Property-Based Testing*), uçtan uca akış ve `[P0]` güvenlik denetimi koşulmadan iş tamamlanmış sayılmaz.

> **Soru Sorma ve Kapsam Sadakati Disiplini ([`/kernel/02`](./02-derin-anlama-ve-istek-cozumleme.md) ile Birlikte):** Ajan yukarıdaki **mühendislik kalite standartlarını** kullanıcıya tek tek sorup yormaz; bunları varsayılan derinlik çıtası olarak kendi uygular. Buna karşılık **ürün kapsamını ve konuşulmamış özellikleri asla kendi kafasından uydurmaz**; çok konulu veya yön değiştirecek isteklerde önce `kernel/02` uyarınca maddeleri ayrıştırıp hizalanır.

---

## 2. Ham Fikirden Canlı Ürüne 4 Aşamalı Proje Yaşam Döngüsü

1. **Faz 1 — Proje Doğumu (`projects/<kategori>/<proje-id>/01-VIZYON-VE-KAPSAM.md`):** `./linix project init <kategori> <proje-id>` ile kategorik ağaçta açılır; ham fikir hedef kullanıcı, temel döngü, MVP sınırı ve açık `Kapsam Dışı` maddelerine dönüştürülür.
2. **Faz 2 — Sistem, Ekip ve Tasarım Sözleşmesi (`project.toml` + `team.toml` + `02-MIMARI-VE-SOZLESME.md` + `03-TASARIM-SISTEMI.md`):** Ölçek profili (`nano` / `growth` / `hyperscale`), ekip rolleri (`owned_paths`), veri/API/ABI şemaları ve estetik arketip kilitlenir.
3. **Faz 3 — Atomik DAG Görev Planı (`04-DAG-GOREV-PLANI.toml`):** Her biri `<= 5 dosya` ve deterministik kabul komutuna sahip dalgalar çıkarılır.
4. **Faz 4 — Modüler `.ai/` Stüdyosu ve Çok-Ajanlı Yürütme ([`/workflows/`](../workflows/)):** Proje [`/repos/catalog.toml`](../repos/catalog.toml) içine kaydedilir, `./linix project build <proje-id>` ile `<proje>/.ai/` Stüdyo Çekirdeği derlenir ve dış çalışma dizininde (`../<proje-id>`) dalga dalga doğrulanarak inşa edilir.
