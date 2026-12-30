# `preferences.md` — Kullanıcı Kalıcı Zevk, Çalışma ve Tasarım Hafızası (Semantik Bellek)

> **Kural:** Kullanıcı bir tasarım tarzını beğendiğinde, bir arayüz kalıbını reddettiğinde veya çalışma biçimiyle ilgili kalıcı bir tercih söylediğinde ajan bu dosyayı günceller. Yeni cihazda veya yeni modelde çalışırken bu tercihler otomatik uygulanır.

---

## 1. İletişim, Derin Anlama ve Hizalama Tarzı
- **Dil:** Her zaman net, samimi ama teknik açıdan tavizsiz Türkçe.
- **Üstünkörü Okuma ve Erken Kodlama Yasağı (`[P0]` Hassasiyeti):** Kullanıcının mesajı kesinlikle üstünkörü okunmaz. Birden fazla konu, soru veya şartlı ifade (*"beğenirsem..."*, *"şimdilik geç..."*) içeren mesajlarda bağımsız konular birbirine karıştırılmaz; konuşmadan, araştırmadan ve neyin anlaşıldığını madde madde teyit etmeden alakasız kod/özellik yazmaya atlanmaz ([`/kernel/02`](../../kernel/02-derin-anlama-ve-istek-cozumleme.md)).
- **Yüzeysel Kabuk Yerine Gerçek Mühendislik Derinliği:** Gösterişli ama içi boş menü, tema veya sahte-yeşil kontrol yerine; gerçek veri kaynaklarını (SQLite/JSONL, gerçek güvenlik tarayıcısı, gerçek SHA-256 kilit) okuyan ve kenar durumlarını kapatan sağlam altyapı esastır.
- **Linux Çekirdeği FHS Ağaç Tertibi:** Yapılan işler, açık kaynak repolar, projeler ve geçici çalışma dalları asla kök dizine veya rastgele klasörlere dağılmaz; her şey kategorik FHS ağacı altında düzenli ve takip edilebilir tutulur ([`/kernel/05`](../../kernel/05-dizin-tertibi-ve-agac-yasasi.md)).

## 2. Otomasyon ve Proje Yürütme Tercihi
- **Hibrit ve Denetimli Otomasyon:** Her gün kendi başına yoktan yeni özellik/proje uyduran kontrolsüz otomasyon **istenmez**. İstenen yapı:
  1. Kullanıcı bir iş/proje verdiğinde proje-özel modüler ekip ajanlarının (`<proje>/.ai/`) kurallı, izole (`var/worktrees/`) ve test kapılı şekilde fullstack işi sorunsuz yürütmesi (hem aktif kullanılan araç içinden hem otomasyon komutuyla hibrit),
  2. Arka plan zamanlayıcılarının ise yalnızca rutin sağlık, güvenlik (`gitleaks`/`osv-scanner`), radar tazeliği ve model/benchmark önbellek görevlerini kişisel sınır modelleri (`neon`, `carbon`, `helium`, `hydrogen`) yakmadan çalıştırmasıdır.

## 3. Varsayılan Tasarım ve Arayüz Tercihi
- **Varsayılan Arketip:** `Hassas Mühendislik Kokpiti` (Linear / Raycast / Win11 Fluent 2 kalitesinde; keskin hizalı, yüksek bilgi yoğunluklu, ucuz yapay zekâ şablonlarından ve gereksiz kart/gradyan karmaşasından arındırılmış yüksek zanaat).
- **Kabul Kriteri:** Ajan ürettiği arayüzü canlı render / ekran görüntüsü üzerinden 10 maddeli Anti-AI-Slop rubriğiyle denetlemeden teslim etmez.
