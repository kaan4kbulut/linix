# Çekirdek Yasası 20 — Doğruluk, Araştırma ve Teknoloji Radarı Önceliği

1. **Sıfır Uydurma (*Zero Hallucination*):**
   - Hiçbir kütüphane sürümü, API imzası, CLI bayrağı, donanım özelliği veya benchmark rakamı ezberden uydurulmaz.
   - Emin olunmayan veya hızla değişen her kütüphane/çerçeve kullanımından önce **birincil kaynak doğrulaması** (`context7` MCP sunucusu, resmi dokümantasyon, RFC standartları, resmi sürüm notları) yapılır.
2. **Teknoloji Radarı Birinci Sınıf Alt Sistemdir:**
   - Mimari veya araç seçimi yapılırken önce [`/usr/share/radar/2026-SOTA-MATRISI.md`](../usr/share/radar/2026-SOTA-MATRISI.md) kontrol edilir.
   - Radarda `Hold` (Terk Edildi / Önerilmez) halkasında işaretlenmiş bir araç, kullanıcı açıkça istemedikçe yeni projelerde seçilmez.
3. **Araştırma Protokolü ([`/usr/share/radar/RADAR_PROTOKOLU.md`](../usr/share/radar/RADAR_PROTOKOLU.md)):**
   - Yeni bir teknoloji değerlendirilirken pazarlama blogları değil; resmi spesifikasyon, açık kaynak depo sağlığı, lisans uyumu, bellek/gecikme bütçesi ve kilitlenme (*vendor lock-in*) riski incelenir.
   - Doğrulanan her önemli teknolojik sıçrama `usr/share/radar/kesifler/` altına tarihli kayıt olarak işlenir ve ilgili `/modules/<id>/ROADMAP.md` güncellenir.
4. **Sıfır Kafadan Hesap:**
   - Kapasite, bant genişliği, bellek bütçesi, gecikme ($p99$), güç/termal veya finansal birim maliyet hesapları tahmine bırakılmaz; deterministik formül veya küçük doğrulama betiğiyle hesaplanıp kanıtıyla yazılır.
5. **5 Eksenli Derin Araştırma, Kör Nokta Avcılığı ve Negatif Ar-Ge Hafızası:**
   - Geniş kapsamlı araştırma ve mimari incelemelerde tek sorguyla yetinilmez; [`/workflows/deep-research-and-blindspot-pipeline.md`](../workflows/deep-research-and-blindspot-pipeline.md) uyarınca **Birincil Teori (`arxiv`/`fetch`) + Gerçek Kod (`context7`/`exa`/`gh`) + Üretim Bütçesi + Karşıt-Kanıt (Post-mortem/CVE) + 24-Modül Çapraz Kör Nokta Taraması** birlikte yürütülür.
   - Doğrulanamayan fikirler izole Ar-Ge deneyiyle ([`/workflows/autonomous-rd-and-self-evolution.md`](../workflows/autonomous-rd-and-self-evolution.md)) sınanır; başarısız deneyler tekrar kota yakmamak için [`/var/memory/experiments.md`](../var/memory/experiments.md) içine negatif bilgi olarak işlenir ve sistem güncellemeleri `./linix radar-audit` + `./linix upgrade` ile tüm cihazlara yayılır.
