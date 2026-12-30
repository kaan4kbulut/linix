# Çekirdek Yasası 30 — Kalite Kapıları, Sözleşme Kilitleme ve Yakınsama

1. **Önce Sözleşme Kilitleme (*Contract-First*):**
   - Çok modüllü veya çok ajanlı her işte uygulama kodundan önce modüller arası arayüz sözleşmesi (API şeması, ABI/veri tipleri, RTL portları, ağ paket yapısı) tek doğruluk kaynağında yazılıp kilitlenir.
2. **Doğrulama ve Salt-Okunur Test Disiplini (*Red → Green TDD*):**
   - Her yeni davranış, protokol akışı veya hata düzeltmesi için önce başarısız olan test yazılır, ardından testi geçiren en yalın uygulama yazılır.
   - **Test Hilesi (*Reward Hacking*) Yasağı:** Kodu düzeltmek yerine testi silmek, gevşetmek veya sahte sabit değer döndürmek kesinlikle yasaktır.
   - Çalıştırılmayan veya ortam kısıtı nedeniyle doğrulanamayan hiçbir adım *"bitti / geçti"* diye raporlanmaz; neyin doğrulandığı ve neyin çalıştırılamadığı kanıtıyla söylenir.
3. **Önem Dereceli İnceleme Kapısı (*Severity Gating*):**
   - İnceleme bulguları `[P0]` (Kritik hata, güvenlik açığı, veri kaybı, derleme/test kırılması), `[P1]` (Önemli mimari/performans iyileştirmesi) ve `[P2]` (Stil/okunabilirlik önerisi) olarak etiketlenir.
   - Deterministik testler geçtiyse yalnızca somut `dosya:satır` kanıtlı **`[P0]`** bulgusu işi durdurur; `[P1]` ve `[P2]` sonsuz döngü yaratmamak için not düşülüp ilerlenir.
4. **Salınım Kesici (*Oscillation Breaker*) ve İzolasyon:**
   - Aynı hata imzası 2 farklı denemede çözülemezse aynı yöntemle deneme döngüsü kesilir; kök neden yeniden analiz edilir, üst akıl yürütme katmanına (`frontier`) çıkılır veya kullanıcıya net seçenek sunulur.
   - Paralel çalışan ajanlar aynı çalışma ağacına aynı anda yazmaz; görev başına ayrı dosya sınırı veya `git worktree` izolasyonu zorunludur.
5. **Minimal Kod, Teslim Öncesi Budama (*Diff-Trim*) ve Önce Açık Kaynak (*Build vs. Reuse*):**
   - **Üçler Kuralı (*Rule of Three*):** Aynı mantık 3 farklı yerde tekrar etmedikçe `Factory`, `Manager`, `Helper` veya soyut taban sınıf açma; en yalın doğrudan çözümü yaz.
   - **Sadece Sınırda Doğrulama:** Girdi kontrolü yalnızca sistem sınırında (kullanıcı girdisi, ağ, dosya, FFI) yapılır; iç çağrılarda imkânsız durumlar için tekrarlı `try/catch` ve sahte fallback yazılmaz.
   - **Minimal Diff & Sıfır Spekülatif Özellik:** İstenmeyen bayrak, kullanılmayan parametre, geleceğe yönelik boş kanca, kodu tekrar eden gürültülü yorum ve görev dışı satır değişikliği yasaktır.
   - **Teslim Öncesi Budama (*Diff-Trim*):** Teslimden önce kendi `git diff` çıktını tara; davranışı, güvenliği ve okunabilirliği bozmadan kısaltabileceğin her gereksiz satırı sil.
   - **Önce Açık Kaynak (*Build vs. Reuse*):** Sıfırdan karmaşık altyapı veya araç yazmadan önce olgun, aktif ve izinli lisanslı (`MIT`/`Apache-2.0`) açık kaynak kütüphane/araç (`context7` / `exa` / `gh`) araştır; arşivli veya copyleft (`AGPL`) uyumsuz paketlerden kaçın.
