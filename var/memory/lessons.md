# `lessons.md` — Kalıcı Mühendislik Dersleri ve Deneyim Hafızası

> **Kural:** Bu dosya yalnızca eklemeli (*append-only*) büyür. Çözülen her karmaşık kök neden, platform tuzağı veya mimari ders `./linix learn "<Başlık>" "<Kural>"` ile buraya kaydedilir ve GitHub üzerinden tüm cihazlara taşınır.

---

## 2026-12-30 — Aşamalı Bağlam (Progressive Disclosure) ve Bağlam Diyeti
- Tüm uzman istemlerini, yol haritalarını ve araç şemalarını aynı anda bağlam penceresine yüklemek hem maliyeti şişirir hem de modelin dikkatini dağıtır. Önce yalnızca `modules/INDEX.md` (`L0`) okunmalı, yalnızca aktif görevin gerektirdiği modüllerin `SKILL.md` (`L1`) ve `ROADMAP.md` (`L2`) dosyaları yüklenmelidir.

## 2026-12-30 — Otonom Yakınsama ve Önem Dereceli İnceleme Kapısı (`[P0]/[P1]/[P2]`)
- Deterministik doğrulama kapıları (derleyici, biçimlendirici, linter, birim testler ve `gitleaks`) geçtikten sonra incelemeci ajan yalnızca somut `dosya:satır` kanıtı olan `[P0]` bulgularında işi durdurmalıdır. Stil ve mikro-iyileştirme (`[P1]/[P2]`) önerileri yüzünden sonsuz düzeltme döngüsüne girilmez.

## 2026-12-30 — Paralel Ajanlarda Dosya Çakışması ve Salt-Okunur Test Kilidi
- Paralel çalışan ajanlar aynı çalışma ağacına aynı anda yazarsa birbirlerinin derlemesini ezer; paralel görevlerde kesin dosya sınırı veya `git worktree` izolasyonu şarttır.
- Kodcu ajanın testi geçemediğinde testi silip gevşetmesi (*reward hacking*) kesinlikle yasaktır; arayüz sözleşmeleri ve doğrulama testleri uygulama kodundan önce kilitlenir.

## 2026-12-30 — Güvenli Yol Doğrulama ve Sıfır Sır Sızıntısı
- Dizin sınırı kontrollerinde ham metin `startswith` kullanmak kardeş klasör (`workspace` vs `workspace_evil`) *path traversal* açığı doğurur; daima tam çözümlenmiş yol sınırı ve sembolik bağ kontrolü uygulanmalıdır.
- Cihaz profillerine (`etc/hosts/*.toml`) özel IP, token veya `.env` içeriği asla yazılmaz; her GitHub senkronu öncesi `gitleaks` kapısı zorunludur.

## 2026-12-30 — PowerShell Çift Tırnak İçinde Markdown Backtick Kaçış Çakışması
- PowerShell çift tırnaklı dizgelerinde Markdown backtick hemen ardından gelen dolar işaretini kaçırır ve değişkenin açılmasını engeller; backtick karakteri [char]0x60 değişkeniyle üretilmelidir.

## 2026-12-30 — PowerShell Salt-Okunur Otomatik Değişken Çakışması ($PID)
- PowerShell büyük-küçük harf duyarsız olduğundan $pid yerel değişkeni yerleşik salt-okunur süreç kimliği ($PID) ile çakışır; sağlayıcı kimliği için $provId gibi açık isimler kullanılmalıdır.

## 2026-12-30 — Üstünkörü İstek Okuma, Konuları Topaklama ve Erken Kodlama Yasağı (Yasa 02)
- Kullanıcının çok konulu veya şartlı ifadeler ("beğenirsem ileride kullanırım") içeren mesajlarını tek bir bulamaca çevirip tartışmadan koda atlamak hem yanlış özellik üretir hem de güveni zedeler. Her mesaj cümle-cümle atomik maddelere ayrıştırılmalı (`[ARAŞTIRMA]`, `[İSTİŞARE]`, `[ŞİMDİ UYGULA]`, `[ŞARTLI / İLERİ FAZ]`), koda dokunmadan önce anlama teyidi (*Playback*) yapılmalı ve mühendislik derinliğini tamamlamak (`kernel/25`) ile kapsam uydurmak kesin çizgiyle ayrılmalıdır.
