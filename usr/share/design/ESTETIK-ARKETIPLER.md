# `ESTETIK-ARKETIPLER.md` — Tasarım Arketipleri ve 10 Maddeli Anti-AI-Slop Görsel Eleştiri Rubriği

> **Amaç:** Yapay zekânın ürettiği arayüzlerin ucuz, şablon ve yapay (*AI Slop*) görünmesini fiziksel kısıtlarla engellemek; hem masaüstü hem web/mobil ürünlerde ilk bakışta profesyonel zanaat (*high craft*) hissi uyandırmak.

---

## 1. Dört Seçilebilir Tasarım Arketipi (Zevk Çıpaları)

Bir arayüz inşa edilirken rastgele stil üretilmez; ürünün ruhuna göre aşağıdaki 4 somut arketipten biri `DESIGN.md` içine kilitlenir:

| Arketip | İlham & Hissiyat | Yüzey & Kenarlık | Tipografi & Yoğunluk | En Uygun Ürünler |
| :--- | :--- | :--- | :--- | :--- |
| **1. Hassas Mühendislik Kokpiti** *(Varsayılan)* | Linear, Raycast, Zed, Bloomberg | Derin mat koyu tuval (`oklch(0.15 0.01 255)`), `1px` keskin kenarlık, sıfır kaba gölge, `6px` köşe yarıçapı | `13px` yoğun bilgi, `tabular-nums` hizalı sayılar, klavye kısayol rozetleri (`Ctrl+K`) | Geliştirici araçları, sistem/sunucu panelleri, veri ve ajan konsolları |
| **2. Yerel Masaüstü Fluent / Mica** | Windows 11 Fluent 2, yerel sistem araçları | İşletim sistemi Mica/Acrylic yarı saydam katman, `1px` ince yüzey ayrımı, `8px` köşe | Sistem yazı tipi (`Segoe UI Variable` / `Inter`), sakin kenar çubuğu + ana çalışma alanı | Windows/çapraz platform masaüstü uygulamaları, ayar ve kontrol merkezleri |
| **3. Sakin Editoryal Stüdyo** | Stripe Docs, Typst, Notion, Readwise | Yüksek kontrastlı sıcak açık veya yumuşak koyu kağıt yüzeyi, geniş okuma satırı (`65-75 karakter`) | Güçlü başlık/gövde hiyerarşisi, kart yerine ince yatay çizgiler ve temiz boşluk | Dokümantasyon, ikinci beyin, okuma, finans/raporlama ve kurumsal SaaS |
| **4. Yüksek Kontrastlı Saha & Oyun HUD** | Taktiksel telemetri, Godot/UE5 diegetic HUD, saha terminali | Tam kontrast, parlamayan koyu zemin, durum-odaklı tek vurgu rengi (`ok/warn/crit`) | Uzaktan/hareket halinde okunabilir büyük sayaçlar, minimum tıklama derinliği | Oyun arayüzleri, mobil saha/sensör ekranları, canlı yayın katmanları |

---

## 2. 10 Maddeli Zorunlu Anti-AI-Slop Görsel Eleştiri Rubriği

Ajan arayüzü teslim etmeden önce canlı ekran görüntüsü / DOM üzerinden bu 10 maddeyi tek tek doğrulamak zorundadır (`10/10` geçmeden teslim edilmez):

1. **Mor-Neon Gradyan Yasağı:** İşlevsel yüzeylerde rastgele mor/indigo gradyanlar ve parlayan arka plan lekeleri (*blur blobs*) **yok**.
2. **Kart Hastalığı (*Card-itis*) Yasağı:** Her veri parçası ayrı ayrı kalın çerçeveli yuvarlak kutulara hapsedilmemiş; hiyerarşi boşluk, hizalama ve `1px` ince ayırıcılarla kurulmuş.
3. **İkon Çöplüğü Yasağı:** Her tablo başlığına, menü satırına veya metin yanına süs olsun diye emoji ya da gereksiz ikon sıkıştırılmamış.
4. **Sayısal Hizalama (`tabular-nums`):** Tablo, fiyat, saat, FPS, kota ve sayaç sütunlarında rakamlar tek piksel kaymadan dikey hizalı.
5. **Gerçekçi Veri ve Taşma Dayanıklılığı:** `"Lorem ipsum"` veya `"Item 1"` yerine gerçek uzunlukta Türkçe verilerle test edilmiş; uzun metinler düzeni kırmadan zarifçe kesiliyor (`truncate` / `line-clamp`).
6. **5 Durum Tamlığı:** Boş durum, yükleniyor iskeleti (sabit boyutlu, zıplamayan), normal durum, kısmi/çevrimdışı durum ve kurtarılabilir hata durumu tasarlanmış.
7. **Tek Birincil Eylem Disiplini:** Bir ekranda aynı anda bağıran 5 renkli buton yok; yalnızca 1 birincil (*primary*) buton var, ikincil işlemler sakin (*ghost/outline*) varyantta.
8. **8px Uzamsal Ritim ve Hiza:** Rastgele `13px`, `19px`, `27px` boşluklar yok; tüm kenarlar tek bir dikey/yatay kılavuz çizgisine oturuyor.
9. **Klavye ve Odak Kusursuzluğu:** Yalnızca `Tab`, `Enter`, `Esc` ve `Ctrl+K` ile tüm akış gezilebiliyor; `:focus-visible` halkası net.
10. **Mikro-Hareket Disiplini:** Zıplayan/sallanan dikkat dağıtıcı animasyonlar yok; geçişler `120–180 ms` `transform/opacity` ile anlık ve akıcı.
