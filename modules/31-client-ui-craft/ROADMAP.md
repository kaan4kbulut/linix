# `SW-31` — Arayüz Zanaatı, Masaüstü ve Web İstemci Mühendisliği Yol Haritası (`L2`)

Bu kılavuz; yüksek yoğunluklu yerel masaüstü çalışma alanlarından (`GPUI`, `Slint`, `Tauri v2`, `Ratatui`) küresel ölçekli modern web istemcilerine (`React 19`, `Next.js`, `SvelteKit`, TypeScript) kadar istemci mühendisliğinin uçtan uca derin referans el kitabıdır. Temel mühendislik aksiyomu açıktır: **arayüz dekoratif bir kabuk değil, sistemin durum makinesinin insan algısına ve motor belleğine uyarlanmış deterministik, sıfır-sürtünmeli projeksiyonudur.**

---

## 1. Uçtan Uca İstemci Mühendisliği Yaşam Döngüsü

### 1.1 Bilgi Mimarisi ve `DESIGN.md` Tasarım Sözleşmesi
- **Girdi:** Ürün gereksinimleri, kullanıcı görev sıklığı ve hedef donanım/ekran kısıtları.
- **Mekanizma:** Sık yapılan eylemleri en az bilişsel yük ve sıfır mod sıçramasıyla modelleme; kodlamadan önce `DESIGN.md` içinde OKLCH renk uzayı jetonlarını, tipografik ölçeği, `4px/8px` uzamsal ızgarayı ve yoğunluk kurallarını dondurma.
- **Çıktı:** Onaylanmış `DESIGN.md` sözleşmesi ve **Anti-AI-Slop** görsel denetim kriterleri.

### 1.2 Çalışma Zamanı ve Render Boru Hattı Seçimi
- **Girdi:** Bellek bütçesi, çevrimdışı çalışma gereksinimi, dağıtım kanalı ve grafik yoğunluğu.
- **Mekanizma:** Doğrudan GPU sahne grafiği çizen `GPUI`, derlenmiş hafif yerel `Slint 1.x`, işletim sistemi WebView köprülü `Tauri v2` (Windows 11 Fluent 2 `Mica`/`Acrylic`), terminal hücre diferansiyelli `Ratatui` veya akışkan SSR/RSC destekli `React 19` / `SvelteKit` arasında deterministik seçim.
- **Çıktı:** Boş Electron şişkinliğinden arındırılmış istemci iskeleti.

### 1.3 Şema-Güdümlü Durum ve İyimser Senkronizasyon
- **Girdi:** `30-dist-software-data` katmanında kilitlenmiş `OpenAPI`, `Protobuf` veya Rust IPC tipleri.
- **Mekanizma:** İstemci-sunucu tiplerinin tek doğruluk kaynağından otomatik üretimi (`specta`, `ts-rs`, `openapi-typescript`); uzak önbellek, URL yönlendirme durumu ve yerel geçici etkileşim durumunun kesin ayrımı; ağ gecikmesini gizleyen iyimser mutasyon (*optimistic UI*) ve hata geri alma.
- **Çıktı:** Sıfır `any` içeren, çevrimdışı ve yüksek gecikmede dahi anında yanıt veren durum katmanı.

### 1.4 Semantik Bileşen Sistematiği ve Klavye Ergonomisi
- **Girdi:** Tasarım jetonları ve erişilebilirlik gereksinimleri (`WCAG 2.2 AA`).
- **Mekanizma:** Başsız (*headless*) erişilebilirlik ilkelleri üzerinde atomik bileşen inşası; `Cmd/Ctrl+K` komut paleti, görünür odak halkaları, mantıksal sekme sırası, ekran okuyucu `aria-live` bölgeleri ve 5 uç durumun (`boş`, `iskelet`, `taşma`, `çevrimdışı`, `hata`) eksiksiz kapsanması.
- **Çıktı:** Fare bağımlılığı olmayan, klavye-öncelikli bileşen kütüphanesi.

### 1.5 Kare Bütçesi (60/120 FPS) ve Bellek Mühendisliği
- **Girdi:** Büyük veri kümeleri, gerçek zamanlı olay akışları ve animasyon geçişleri.
- **Mekanizma:** Görünüm penceresi sanallaştırması (*windowing*), ana iş parçacığından Web Worker / arka plan Rust görevlerine iş boşaltma, yalnızca GPU birleştirici (`transform`, `opacity`) animasyonları ve DOM/abonelik sızıntısı temizliği.
- **Çıktı:** `8.33 ms` (120 Hz) / `16.67 ms` (60 Hz) kare bütçesine sadık akıcı istemci.

### 1.6 Görsel Regresyon, A11y ve Canlı Telemetri Kapısı
- **Girdi:** Çalışan uygulama derlemesi ve E2E senaryoları.
- **Mekanizma:** `chrome_devtools` MCP ile canlı DOM/a11y/LCP/heap muayenesi, `Vitest` birim testleri, `Playwright` çoklu çözünürlük görsel doğrulaması ve gerçek kullanıcı Core Web Vitals izlemesi.
- **Çıktı:** Kanıtlanmış, regresyonsuz sürüm paketi.

---

## 2. Referans İstemci Render ve Durum Mimarisi

```mermaid
flowchart LR
    SCHEMA["Paylaşılan Şema (OpenAPI / Protobuf / Specta)"] --> TYPES["Otomatik Tip Üretimi (Sıfır Elle Kopya)"]
    DESIGN["DESIGN.md Sözleşmesi (Anti-AI-Slop)"] --> TOKENS["OKLCH Renk, Tipografi ve 8px Izgara Jetonları"]
    TYPES --> STATE["Üç Katmanlı Durum (Uzak Önbellek + URL + Yerel UI)"]
    TOKENS --> COMP["Semantik Bileşenler ve Klavye Komut Yöneticisi"]
    STATE --> COMP
    COMP --> RUNTIME{"Çalışma Zamanı Hedefi"}
    RUNTIME -->|"Yerel GPU / TUI"| NATIVE["GPUI / Slint 1.x / Ratatui (<45 MB RAM, 120 FPS)"]
    RUNTIME -->|"Hibrit Masaüstü"| TAURI["Tauri v2 + Win11 Mica/Acrylic (<110 MB RAM)"]
    RUNTIME -->|"Modern Web"| WEB["React 19 / SvelteKit + Tailwind (LCP <= 2.5 sn)"]
    NATIVE --> VERIFY["Doğrulama Kapısı: Chrome DevTools + Playwright + WCAG AA"]
    TAURI --> VERIFY
    WEB --> VERIFY
```

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Alt Disiplin | Açık Kaynak Şampiyonu (`ADOPT`) | Ticari / Platform Endüstri Standardı | Mühendislik Takas ve Seçim Kuralı |
| :--- | :--- | :--- | :--- |
| **GPU-Yerel Masaüstü** | `GPUI` (Rust, Zed mimarisi) | SwiftUI/AppKit, WinUI 3, DirectComposition | 120 FPS yüksek yoğunluklu üretkenlik ve geliştirici araçlarında çapraz platform altın standarttır. |
| **Hafif Bildirimsel UI** | `Slint 1.x` (Rust / C++) | Qt Commercial / QML | Düşük RAM/CPU bütçeli masaüstü ve gömülü dokunmatik panellerde ağır çalışma zamanı olmadan çalışır. |
| **Hibrit Masaüstü Kabuğu** | `Tauri v2` (Rust + sistem WebView2/WebKit) | Electron (Paketlenmiş Chromium + Node.js) | `Tauri v2` `< 15 MB` ikili boyutuyla Electron'un 200 MB+ şişkinliğini önler; varsayılan hibrit tercihtir. |
| **Terminal Arayüzü (TUI)** | `Ratatui` + `crossterm` | Özel ticari CLI / yönetim konsolları | Sunucu, konteyner ve saha tanı araçlarında sıfır grafik sunucusu bağımlılığıyla anında çalışır. |
| **Modern Web Çerçevesi** | `React 19` (`Next.js`), `SvelteKit`, TypeScript | Kurumsal Angular / özel mikro-frontend | Geniş ekosistem ve RSC akışı için `React 19`; minimal derlenmiş JS paketi için `SvelteKit`. |
| **Stil ve Erişilebilirlik** | `Tailwind CSS` + `Radix UI` / `React Aria` | Figma Enterprise Tokens, MUI X Pro | Jeton tabanlı Tailwind + başsız ARIA ilkelleri hem tam tasarım özgünlüğü hem tam klavye uyumu verir. |
| **Görsel Test ve Profilleme** | `Playwright`, `Vitest`, Chrome DevTools MCP | Chromatic, Percy, BrowserStack | Yerel geliştirme ve CI boru hattında deterministik erişilebilirlik, ağ, bellek ve görsel fark yakalar. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları (Gate)

### 4.1 Sayısal Performans ve Zanaat Bütçeleri

| Metrik / Kısıt | Hedef Bütçe | Kırmızı Çizgi (`[P0]` Bloklayıcı) | Ölçüm Yöntemi |
| :--- | :--- | :--- | :--- |
| **Kare Süresi (Frame Budget)** | `<= 8.33 ms` (120 Hz) | `> 16.67 ms` (60 Hz altı takılma) | DevTools Performance / GPUI Profiler |
| **Girdi Yanıt Gecikmesi (`INP`)** | `<= 50 ms` masaüstü, `<= 100 ms` web | `> 200 ms` bloklanan etkileşim | `chrome_devtools` MCP / Playwright izi |
| **Largest Contentful Paint (`LCP`)** | `<= 1.8 sn` | `> 2.5 sn` | Chrome DevTools LCP denetimi |
| **Cumulative Layout Shift (`CLS`)** | `0.00` (sabit alan rezervasyonu) | `> 0.05` içerik sıçraması | Layout Shift izleyici |
| **Masaüstü Boşta Bellek (Idle RAM)** | `< 35 MB` (`GPUI`/`Slint`), `< 95 MB` (`Tauri`) | `> 200 MB` boş pencere belleği | Süreç çalışma kümesi (*working set*) |
| **Kritik İlk Yükleme JS (Sıkıştırılmış)** | `<= 120 KB` | `> 250 KB` bölünmemiş başlangıç paketi | `npm run build` çıktı analizi |
| **Görsel Kontrast (`WCAG 2.2 AA`)** | `>= 4.5:1` metin, `>= 3.0:1` UI kontrol | Okunaksız düşük kontrast veya odak kaybı | `axe-core` + OKLCH kontrast hesabı |

### 4.2 Zorunlu Geçiş Kapıları (Gate Matrisi)

| Kapı Kodu | Tetikleyici Aşama | Zorunlu Kanıt / Doğrulama Komutu | Bloklama Kriteri (`[P0]`) |
| :--- | :--- | :--- | :--- |
| **`G1-DesignContract`** | Kodlama öncesi | `DESIGN.md` jeton ve 5 uç durum kontrolü | `DESIGN.md` yokluğu veya şablon AI-slop estetiği |
| **`G2-SchemaSync`** | Derleme zamanı | `npm run build` / `cargo clippy -- -D warnings` | `any` kaçışı, elle kopyalanmış uyuşmaz API/IPC tipi |
| **`G3-KeyboardA11y`** | Bileşen entegrasyonu | `npx playwright test` (sekme sırası + ARIA) | Fare olmadan kullanılamayan akış veya klavye tuzağı |
| **`G4-VisualPerf`** | Teslim öncesi | `chrome_devtools` MCP canlı render & bellek izi | Konsol istisnası, taşan düzen, `INP > 200 ms` veya bellek sızıntısı |

---

## 5. Kare Zamanlama ve Algısal Yanıt Matematiği

Kullanıcı etkileşiminde algılanan anındalık, girdi olayından ekran pikseline kadar geçen toplam boru hattı bütçesiyle yönetilir:

$$T_{\text{yanıt}} = T_{\text{olay\_kuyruğu}} + T_{\text{durum\_mutasyonu}} + T_{\text{düzen\_ve\_boyama}} + T_{\text{GPU\_birleştirme}} \le 16.67\text{ ms}$$

- **`0 – 50 ms` Bandı:** Fiziksel olarak anında tepki hissi verir; yerel komut paletleri, imleç hareketi ve iyimser düğme geçişleri bu bantta kalmalıdır.
- **`50 – 150 ms` Bandı:** Akıcı kabul edilir; önbellekten sekme değişimi ve yerel filtreleme sınırıdır.
- **`> 200 ms` Bandı:** Gecikme açıkça hissedilir; bu süreyi aşabilecek her ağ/disk işleminde ilk `100 ms` dolmadan sarsıntısız ilerleme göstergesi veya iyimser durum yansıtılması zorunludur.

---

## 6. Kaçınılması Gereken Anti-Desenler

1. **AI-Slop Görsel Şablonculuğu:** *Belirti:* Koyu lacivert zemin üstüne rastgele mor-pembe neon gradyanlar, aşırı bulanık cam kartlar ve sahte pazarlama rozetleri. *Çözüm:* `DESIGN.md` içinde işlevsel bilgi hiyerarşisi ve ölçülü OKLCH yüzey kontrastı kur.
2. **Küçük Masaüstü Aracı İçin Electron Dağıtmak:** *Belirti:* Basit bir yerel yardımcı uygulama için 200 MB+ disk ve yüzlerce MB RAM tüketen tam Chromium paketlemek. *Çözüm:* Doğrudan `GPUI`, `Slint 1.x`, `Tauri v2` veya `Ratatui` kullan.
3. **`useEffect` Zinciriyle Türetilmiş Durum Kopyalamak:** *Belirti:* Mevcut veriden hesaplanabilecek değeri `useEffect` içinde `setState` ile güncelleyip çift render ve yarış durumu üretmek. *Çözüm:* Render sırasında saf fonksiyonla türet.
4. **Erişilemez Sahte Düğmeler (`<div onClick>`):** *Belirti:* Klavye `Tab` odağı almayan, `Enter`/`Space` ile tetiklenmeyen ve ekran okuyucuya dilsiz kalan kutular. *Çözüm:* Yerel `<button>`/`<dialog>` veya başsız ARIA ilkelleri kullan.
5. **Ana UI İş Parçacığında Senkron Yük ve Sanallaştırmasız Liste:** *Belirti:* 10.000 satırlık tabloyu tek seferde DOM'a basıp kaydırmayı dondurmak. *Çözüm:* Görünüm penceresi sanallaştırması (*virtualization*) ve arka plan iş parçacığı uygula.
6. **Sayısal Sütun Titremesi ve Düzen Sıçraması:** *Belirti:* Canlı sayaçlar güncellendikçe metin genişliğinin değişip yan sütunları itmesi. *Çözüm:* Sayısal alanlarda `tabular-nums` ve görsellerde sabit `aspect-ratio` zorla.
7. **Görsel Kanıtsız Kör CSS Yaması:** *Belirti:* Çalışan arayüzü açıp bakmadan tahmini sınıf değiştirip taşmayı veya tema kontrastını bozmak. *Çözüm:* Her görsel değişikliği canlı render / DevTools üzerinde doğrula.

---

## 7. Ölçek Kademelerine Göre Mimari Evrim ve Modüller Arası Sözleşme

### 7.1 Ölçek Profilleri (`Nano` -> `Growth` -> `Hyperscale`)
| Ölçek Profili | Masaüstü / TUI Yığını | Web İstemci Yığını | Doğrulama ve Telemetri Derinliği |
| :--- | :--- | :--- | :--- |
| **`nano`** | Tek ikili `Ratatui` veya `Slint` / `Tauri v2` | Tek sayfa `React 19` / `SvelteKit` + statik dağıtım | `DESIGN.md` + `Vitest` + canlı `chrome_devtools` incelemesi |
| **`growth`** | `GPUI` / `Tauri v2` + otomatik imzalı güncelleyici | SSR/RSC + iyimser önbellek + paylaşılan tasarım paketi | `Playwright` çoklu ekran E2E + otomatik `axe-core` WCAG kapısı |
| **`hyperscale`** | Yerel GPU kanvas + çoklu iş parçacıklı CRDT motoru | Kenar (Edge) akışlı SSR + Local-First senkron motoru | Görsel fark (*visual diff*) matrisi + gerçek kullanıcı `LCP`/`INP` SLO takibi |

### 7.2 Komşu Modüllerle Arayüz Sınırları
- **`00-core-orchestrator` (`CORE-00`):** Çok modüllü özelliklerde kullanıcı akışı ve IPC/API sınır sözleşmesi önce `CORE-00` ADR kaydında dondurulur.
- **`30-dist-software-data` (`SW-30`):** Tüm DTO şemaları, hata kodları, sayfalama imleçleri ve gerçek zamanlı abonelik olayları `SW-30` kaynağından üretilir; istemci katmanı iş kuralı doğrulamasını yalnızca ergonomi için yansıtır, güvenlik otoritesi sunucudadır.
- **`21-sys-platform-native` (`SYS-21`):** Windows 11 DWM (`Mica`/`Acrylic`), yerel pencere gölgeleri, sistem tepsisi ve donanım kısayolları `SYS-21` güvenli sistem sarmalayıcıları üzerinden bağlanır.
- **`70-sec-verification-redblue` (`SEC-70`):** İçerik Güvenlik Politikası (`CSP`), XSS sıhhi temizliği, güvenli `HttpOnly/SameSite` oturum çerezleri ve `Tauri v2` yetenek izin listesi (*capability ACL*) `SEC-70` güvenlik kapısına tabidir.
