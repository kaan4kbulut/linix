# CR-67 Mühendislik Yol Haritası: Otonom Bilgisayar-Tarayıcı Kullanımı ve Dijital Ofis Entegrasyonu

Bu doküman; tarayıcı, yerel masaüstü işletim sistemleri, Google Workspace ofis araçları ve
mesajlaşma kanalları üzerinde güvenli, deterministik ve denetlenebilir otonom ajan etkileşimi
kurmak için hazırlanan L2 mühendislik başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: 3 Katmanlı Bilgisayar ve Web Kullanım Hiyerarşisi
Ajan etkileşim motoru, hızı, doğruluğu ve kırılmazlığı maksimize etmek için katı bir üç katmanlı
yönlendirme mimarisi uygular:
- **Katman 1 — Web Erişilebilirlik Ağacı (`Playwright` + `CDP`)**: Tarayıcıdaki her sayfa görsel
  ekran görüntüsü yerine önce CDP `Accessibility.getFullAXTree` ve Playwright `ariaSnapshot` ile
  temsil edilir. Etkileşimler `role`, `name`, `label` ve `data-testid` üzerinden yürütülerek tema,
  yazı tipi ve pencere boyutu değişimlerine karşı bağışıklık kazanır.
- **Katman 2 — Yerel Masaüstü Erişilebilirlik Ağacı (`UIA` / `AT-SPI2` / `AXUIElement`)**: Yerel
  masaüstü uygulamalarında fare koordinatı tahmini yasaktır. Windows 11'de COM tabanlı `IUIAutomation`
  desenleri (`InvokePattern`, `ValuePattern`), Linux'ta `zbus` üzerinden `AT-SPI2` D-Bus ağaçları,
  macOS'ta `AXUIElement` nitelikleri kullanılarak sıfır piksel hatasıyla semantik komut gönderilir.
- **Katman 3 — Görsel VLM Piksel Geri Dönüşü (*Visual Fallback*)**: Yalnızca erişilebilirlik ağacı
  sunmayan `<canvas>`, `WebGL` sahneleri veya eski pencerelerde devreye girer. Per-Monitor-V2 DPI
  normalizasyonu ve *Set-of-Mark (SoM)* kutulama ile VLM halüsinasyonu sınırlandırılır.

### Aşama 2: Yetki Sınırları, HITL Kapıları ve Komut Enjeksiyonu Savunması
Otonom bilgisayar kullanımı yüksek yan etki potansiyeli taşır. Bu nedenle tüm eylemler **Okuma**,
**Yerel/Taslak Yazma** ve **Dış Dünyaya Geri Alınamaz Etki** olarak üç risk sınıfına ayrılır:
- **Mutlak Durma Noktaları**: CAPTCHA / anti-bot doğrulamaları (reCAPTCHA, hCaptcha, Turnstile),
  ödeme/kredi kartı onayları ve birincil kimlik/2FA ekranlarında ajan hiçbir atlatma denemesi
  yapmadan durur ve kontrolü kullanıcıya bırakır.
- **Dolaylı Komut Enjeksiyonu Zırhı**: Okunan e-postalar, web DOM metinleri, PDF/Docs yorumları
  ve sohbet mesajları veri düzleminde tutulur; kontrol düzlemindeki araç çağrıları yalnızca
  kullanıcının onaylı görev politikasından türetilebilir.

### Aşama 3: Google Workspace Dijital Ofis Orkestrasyonu
Kurumsal ve kişisel ofis iş akışlarında tarayıcı kazıma yerine resmi şemalı API/CLI katmanı tercih edilir:
- **`Gmail` ve `Calendar`**: İleti dizisi (*thread*) bağlamını koruyan etiketleme ve taslak üretimi;
  `freebusy` çakışma kontrolü, katılımcı çalışma saatleri ve IANA saat dilimi doğrulamalı takvim yönetimi.
- **`Drive`, `Docs`, `Sheets`, `Slides`**: İzin matrisinde genel bağlantı açmadan klasör/dosya
  yaşam döngüsü; `Docs` yapısal AST eklemeleri, `Sheets` hücre aralığı ve formül doğrulamalı toplu
  yazım, `Slides` şablon değişken eşlemesi ve `revisionId` / `ETag` iyimser eşzamanlılık kontrolü.

### Aşama 4: Mesajlaşma Kanalları ve İdempotent Webhook Omurgası
`Discord`, `Telegram` ve özel kurumsal `Webhook` entegrasyonları olay güdümlü ve hataya dayanıklı kurulur:
- Gelen olaylarda ham bayt akışı üzerinde sabit zamanlı `HMAC-SHA256` imza ve tekrar penceresi kontrolü.
- Giden bildirimlerde kanal hız sınırlarına (`429 Retry-After` + üstel geri çekilme) tam uyum,
  deterministik `Idempotency-Key` ile çift mesaj engelleme ve yapılandırılmış özet kartları.

### Aşama 5: Eylem Sonrası Doğrulama ve Tekrarlanabilir Denetim İzi
Her etkileşim adımı `(önceki_durum_özeti, eylem, beklenen_sonuç, gerçek_durum_farkı)` dörtlüsüyle
kaydedilir; gizli veriler maskelenerek denetlenebilir yürütme izi üretilir.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["Görev Niyeti ve Politika Süzgeci"] --> B{"Resmi API / CLI Var mı?"}
    B -->|"Evet (Workspace / Mesajlaşma)"| C["Şemalı API Katmanı (Gmail, Calendar, Drive, Docs, Sheets, Slides, Webhook)"]
    B -->|"Hayır (Arayüz Etkileşimi)"| D{"Hedef Ortam Türü"}
    D -->|"Web Uygulaması"| E["Katman 1: Playwright + CDP DOM Erişilebilirlik Ağacı"]
    D -->|"Yerel Masaüstü"| F["Katman 2: OS Erişilebilirlik Ağacı (Win11 UIA / Linux AT-SPI2 / macOS AX)"]
    E --> G{"Ağaç Düğümü Mevcut mu?"}
    F --> G
    G -->|"Evet"| H["Semantik Eylem (Role / AutomationId / Pattern)"]
    G -->|"Hayır (Canvas / WebGL / Eski)"| I["Katman 3: DPI Kalibreli SoM + VLM Görsel Geri Dönüşü"]
    C --> J{"Risk ve Sınır Denetimi"}
    H --> J
    I --> J
    J -->|"CAPTCHA / Ödeme / Dış Gönderim"| K["Zorunlu HITL Duraklatma ve Kullanıcı Onayı"]
    J -->|"Güvenli / Taslak Kapsamı"| L["Atomik Yürütme + Durum Farkı (State-Diff) Doğrulaması"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Otomasyon Katmanı | Açık Kaynak Şampiyonu | Ticari / Platform Endüstri Standardı | Mühendislik Tercih Gerekçesi |
| :--- | :--- | :--- | :--- |
| Web Tarayıcı ve DOM Kontrolü | `Playwright`, `Chrome DevTools Protocol (CDP)` | Browserbase, Ticari RPA Tarayıcı Sürücüleri | Doğrudan `ariaSnapshot`, otomatik bekleme, ağ yakalama ve sıfır lisans maliyetiyle deterministik test. |
| Masaüstü Erişilebilirlik | `uiautomation` / `windows-rs` UIA, `AT-SPI2` (`zbus`) | UiPath, Power Automate Desktop, macOS `AXUIElement` | İşletim sistemi çekirdek erişilebilirlik ağaçlarıyla pikselden bağımsız, düşük gecikmeli yerel kontrol. |
| Dijital Ofis Otomasyonu | Resmi Google Workspace REST/CLI istemcileri | Google Workspace Enterprise / Apps Script | Sürüm kilitli `batchUpdate`, en az kapsamlı OAuth ve yerel Git/CI boru hatlarıyla tam entegrasyon. |
| Mesajlaşma ve Olay Köprüsü | İmzalı HTTP `Webhook`, resmi Bot API istemcileri | Slack Enterprise Grid, Discord/Telegram Bulut Köprüleri | `HMAC-SHA256` doğrulama, yerel kuyruk kontrolü ve tekilleştirme anahtarıyla sıfır çift gönderim. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Etkileşim Doğruluğu ve Katman Dağılım Bütçesi**:
  - Standart web ve modern masaüstü akışlarında Katman 1 + Katman 2 semantik kapsam oranı `>= %95`.
  - Katman 3 VLM geri dönüş oranı `<= %5` (yalnızca belgelenmiş `<canvas>`/`WebGL`/eski kontroller).
- **Gecikme ve Kararlılık Bütçesi**:
  - Katman 1 / Katman 2 erişilebilirlik ağacı yakalama + düğüm çözümleme p95 gecikmesi `< 250 ms`.
  - Kod tabanında sabit süreli uyku (`sleep` / `waitForTimeout`) çağrısı sayısı `0`.
  - Tekrarlanan 20 koşumda seçici kaynaklı kararsız (*flaky*) test oranı `< %1`.
- **Güvenlik ve Hız Sınırı Bütçesi**:
  - CAPTCHA atlatma girişimi `0`, onaysız ödeme/dış toplu gönderim `0`.
  - Webhook imza doğrulama kapsamı `%100`, tekrar olay (*replay*) tekilleştirme başarısı `%100`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-OP64-01` | Semantik Seçici ve Sıfır-Sleep Kapısı | Linter ve Playwright/UIA testlerinde sabit bekleme ve gerekçesiz `(x, y)` tıklaması `0`. |
| `G-OP64-02` | CAPTCHA ve HITL Güvenlik Sınırı Kapısı | CAPTCHA, ödeme, 2FA ve dış gönderim senaryolarında otomatik duraklatma testinin `%100` geçmesi. |
| `G-OP64-03` | Dolaylı Komut Enjeksiyonu Reddi Kapısı | Sayfa/e-posta/belge içine gömülü sahte talimatların araç çağrısı tetikleyemediğinin kanıtlanması. |
| `G-OP64-04` | Workspace ve Webhook İdempotensi Kapısı | `revisionId` çakışma testi, `HMAC-SHA256` negatif imza testi ve `429` geri çekilme testinin geçmesi. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Erişilebilirlik Ağacı Varken Ekran Görüntüsü + Piksel Koordinatıyla Tıklamak**:
   Tema, pencere boyutu veya DPI değiştiğinde anında kırılır ve gereksiz VLM maliyeti üretir; önce
   daima CDP `ariaSnapshot` veya yerel `UIA` / `AT-SPI2` / `AXUIElement` ağacını kullanın.
2. **CAPTCHA veya Bot Korumasını Betikle Çözmeye / Atlatmaya Çalışmak**:
   Politika ve hukuk ihlalidir; engel tespit edildiği anda eylemi durdurup kullanıcıya bildirin.
3. **Web Sayfası veya E-posta İçeriğini Doğrudan Sistem Komutu Bağlamına Katmak**:
   Gizli beyaz-üstüne-beyaz metinlerle ajanı ele geçiren dolaylı komut enjeksiyonuna yol açar; veri
   ile talimat düzlemini ayırın ve dış yan etkili araçları politika beyaz listesiyle kilitleyin.
4. **Google Docs/Sheets Güncellemelerinde Revizyon Kilitsiz Tek-Tek Hücre Yazmak**:
   Hem API hız sınırını tüketir hem de eşzamanlı kullanıcı düzenlemelerini ezer; daima `revisionId`
   doğrulamalı atomik `batchUpdate` kullanın.
5. **İmzasız ve Tekilleştirmesiz Webhook Ucu Açmak**:
   Sahte olay enjeksiyonuna ve ağ tekrarlarında mükerrer bildirim fırtınasına neden olur; ham gövde
   `HMAC-SHA256` doğrulaması ve `event_id` tekilleştirme tablosunu zorunlu tutun.

## 6. Modüller Arası Sözleşme ve Entegrasyon Matrisi

1. **`00-core-orchestrator` Entegrasyonu**: Yüksek riskli dış dünya eylemlerinde (dış alıcıya e-posta,
   ödeme, izin paylaşımı) görev durumu `WAITING_HITL_APPROVAL` olarak orkestratöre raporlanır.
2. **`21-sys-platform-native` Entegrasyonu**: Windows `UIA` COM tanıtıcıları, DPI farkındalığı,
   Linux `zbus` `AT-SPI2` bağlantıları ve izole tarayıcı alt süreçleri `SYS-21` RAII ve kum havuzu
   (`bwrap` / `JobObject`) kuralları altında yürütülür.
