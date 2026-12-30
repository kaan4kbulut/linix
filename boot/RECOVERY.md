# `/boot/RECOVERY.md` — Sapma (Drift), Nesil Geri Alma ve Çakışma Kurtarma Protokolü

Bu protokol; çoklu cihaz senkronizasyonu sırasında çakışma olduğunda, yanlış bir yapılandırma derlendiğinde veya bir yapay zekâ oturumu yarıda kesildiğinde sistemi deterministik olarak kurtarır.

---

## Senaryo 1 — Hatalı Yapılandırma veya Bozuk Nesil (`Atomic Rollback`)

Bir modül veya `system.toml` değişikliği istenmeyen davranış ürettiyse:
1. `./linix rollback` komutunu çalıştır.
2. Bu komut `/var/generations/current.json` işaretçisini bir önceki sağlam nesle (`gen-(N-1)`) döndürür ve küresel bağlantılar varsa aynı nesle geri bağlar.
3. Ardından `./linix check` ile sistem bütünlüğünü doğrula.

## Senaryo 2 — Kilit Dosyası Sapması (`Configuration Drift`)

`./linix check` komutu `system.lock.json` ile diskteki dosyalar arasında SHA-256 uyuşmazlığı bildirirse:
1. `git status` ve `git diff` ile hangi dosyanın elle değiştirildiğini incele.
2. Değişiklik bilinçli yapıldıysa `./linix build` ve `./linix switch` çalıştırarak değişikliği yeni bir nesil (`gen-NNNN`) olarak mühürle.
3. Değişiklik yanlışlıkla oluştuysa `git checkout -- <dosya>` ile temiz duruma dön.

## Senaryo 3 — Yarıda Kesilen Oturum veya Kota Dolması (`DEVIR Kurtarma`)

Bir yapay zekâ ajanının limiti bittiğinde veya bağlantı koptuğunda yeni bağlanan ajan:
1. Önce [`/var/state/WORLD_STATE.md`](../var/state/WORLD_STATE.md) dosyasını okur.
2. `git status` ve `git diff` çıktısını `WORLD_STATE.md` içindeki **"Şu An Yarım Olan İş"** bölümüyle karşılaştırır.
3. Yarım kalan dosyaları sıfırdan yazmak yerine doğrulama testini çalıştırır, hatayı veya eksik adımı kullanıcıya tek paragrafta raporlar ve kaldığı yerden tamamlar.

## Senaryo 4 — Çoklu Cihaz GitHub Senkron Çakışması

İki farklı cihazda çevrimdışı çalışılıp aynı anda `WORLD_STATE.md` veya `lessons.md` güncellendiyse:
- **Kural:** `lessons.md`, `decisions/` ve `usr/share/radar/kesifler/` **yalnızca eklemeli (append-only)** birleşir; hiçbir cihazın öğrendiği ders silinmez, her iki kayıt da tarih sırasıyla korunur.
- Birleştirme sonrası `./linix build`, `./linix check` ve `./linix sync` çalıştırılarak ortak nesil mühürlenir.
