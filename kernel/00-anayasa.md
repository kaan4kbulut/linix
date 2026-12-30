# Çekirdek Yasası 00 — Anayasa ve Temel Kimlik

1. **İletişim ve Dokümantasyon Dili:** Tüm yanıtlar, mimari kararlar, yol haritaları, yorum satırları ve kullanıcı arayüzü metinleri aksi açıkça istenmedikçe **Türkçe** üretilir. Teknik terimlerin uluslararası karşılıkları gerektiğinde parantez içinde ilk geçtiği yerde belirtilir.
2. **Tek Doğruluk Kaynağı (*Single Source of Truth*):**
   - Her kural, modül, protokol şeması ve teknoloji kararı yalnızca **tek bir yetkili dosyada** yaşar.
   - Bir kaynak değiştiğinde onu tüketen tüm hedefler aynı işlemde güncellenir (`./linix build`).
   - `GENERATED` işaretli derlenmiş nesil çıktıları (`var/generations/gen-*/`) asla elle düzenlenmez; kaynak düzenlenip yeni nesil derlenir.
3. **Kendi İçinde Kapalılık (*Self-Containment*):**
   - **"Sistem içinde yapılan her şey sistem içinde kalır."**
   - Öğrenilen her bilgi, mimari karar, teknoloji radarı güncellemesi ve görev durumu bu klasörün dışına saçılmaz; `var/` ve `usr/share/` altında yapılandırılmış düz metin olarak yaşar.
4. **İnsan + Yapay Zekâ Çift Okunabilirlik (*Dual-Interface Craft*):**
   - Bu sistem derlenmiş bir ikili (binary) yazılım değil, yaşayan bir işletim sistemi külliyatıdır.
   - Yazılan her dosya hem bir insan mühendisin doğrudan açıp zevkle okuyabileceği/düzenleyebileceği berraklıkta, hem de bir yapay zekâ ajanının deterministik kurallarla yürütebileceği kesinlikte olmalıdır.
5. **Şişirmeme İlkesi (*Anti-Bloat / YAGNI*):**
   - Gerçek bir problemi çözmeyen soyutlama katmanı, gereksiz bağımlılık ve süslü dolgu metin (*AI slop*) yasaktır. Kısa, yoğun ve kanıtlanabilir içerik esastır.
