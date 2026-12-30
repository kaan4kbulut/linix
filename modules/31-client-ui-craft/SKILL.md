---
name: linix-31-client-ui-craft
description: "DESIGN.md sözleşmesi kilitleme, Anti-AI-Slop görsel zanaat, GPUI/Slint/Tauri v2 masaüstü ve React 19/TypeScript web istemcisi geliştirme ve a11y/LCP doğrulama prosedürü."
---

# `SW-31` Operasyonel Beceri Kılavuzu — Arayüz Zanaatı ve İstemci Mühendisliği (`L1`)

## 1. Çalışma Zamanı ve İstemci Mimarisi Seçim Matrisi

| Hedef Ürün Sınıfı | Birincil Yığın (`ADOPT`) | Bellek / İkili Hedefi | Ne Zaman Seçilir? |
| :--- | :--- | :--- | :--- |
| **120 FPS Yerel Çalışma Alanı** | Rust + `GPUI` | `< 45 MB` RAM, `< 12 MB` | Kod editörü, telemetri konsolu, yüksek yoğunluklu masaüstü aracı |
| **Ultra Hafif Gömülü / Masaüstü** | Rust/C++ + `Slint 1.x` | `< 25 MB` RAM, `< 8 MB` | Endüstriyel kontrol paneli, düşük kaynaklı yardımcı sistem aracı |
| **Hibrit Masaüstü Uygulaması** | `Tauri v2` + Win11 `Mica` + `React 19` | `< 110 MB` RAM, `< 15 MB` | Zengin web ekosistemi + yerel Rust sistem çağrıları gerektiğinde |
| **Terminal Kullanıcı Arayüzü** | Rust + `Ratatui` + `crossterm` | `< 10 MB` RAM, `< 5 MB` | SSH üzerinden sunucu yönetimi, başsız tanı ve gözlem araçları |
| **Modern Web Uygulaması** | `React 19` (`Next.js`) / `SvelteKit` + TS | `<= 120 KB` ilk JS paketi | Tarayıcı tabanlı çok kullanıcılı SaaS, SSR/RSC ve derin bağlantı akışları |

## 2. Adım Adım Deterministik Uygulama Protokolü

### Adım 1: `DESIGN.md` Tasarım Sözleşmesini Kilitle
Bileşen veya stil koduna dokunmadan önce `DESIGN.md` dosyasını oku (yoksa oluştur) ve şu 5 ekseni sabitle:
1. **Estetik Karakter ve Bilgi Yoğunluğu:** Ürünün işlevine uygun görsel dil (ör. yüksek yoğunluklu teknik çalışma alanı, sakin editoryal okuma yüzeyi veya saha kontrol ekranı).
2. **OKLCH Semantik Renk Jetonları:** `bg-canvas`, `bg-surface`, `bg-elevated`, `border-subtle`, `text-primary`, `text-secondary`, `accent-primary`, `state-ok/warn/danger` jetonları; bileşen içine ham hex kodu gömülmez.
3. **Tipografik Ölçek ve Sayısal Hizalama:** En fazla 2 yazı tipi ailesi (arayüz sans + `tabular-nums` aktif monospace); sabit ölçek (`12 / 13 / 15 / 18 / 24 / 32 px`) ve satır yüksekliği.
4. **Uzamsal Ritim:** `4 px` mikro, `8 px` temel ızgara; rastgele ara piksel boşlukları yasaktır.
5. **Anti-AI-Slop Arındırması:** Kasıtsız mor-neon gradyanlar, aşırı bulanık cam (`backdrop-blur`) yığınları, dekoratif sahte grafikler ve düşük kontrastlı soluk metinler tasarımdan elenir.

### Adım 2: Tip Güvenli Veri Bağlaması ve Üç Katmanlı Durum Mimarisi
1. Sunucu veya Rust çekirdeğiyle paylaşılan tüm veri yapılarını `30-dist-software-data` şemasından (`openapi-typescript`, `Protobuf` veya `specta`/`ts-rs`) otomatik üret; istemcide elle DTO kopyalama.
2. Durumu birbirine karıştırmadan 3 ayrık katmanda yönet:
   - **Uzak / IPC Önbelleği:** İyimser güncelleme (*optimistic update*), otomatik hata geri alma (*rollback*) ve bayat veri yenileme destekli sorgu katmanı.
   - **URL / Pencere Yönlendirme Durumu:** Aktif sekme, arama filtresi, sıralama ve seçili kayıt kimliği URL veya pencere durumunda adreslenebilir olmalı.
   - **Geçici Etkileşim Durumu:** Açılır menü, odak ve form taslağı yerel bileşende tutulur; hesaplanabilir türetilmiş veriler `useEffect` ile `state` içine kopyalanmaz.
3. Her veri görünümü için 5 zorunlu durumu açıkça kodla: `ilk yükleme (sabit boyutlu iskelet)`, `boş durum (eylem çağrılı)`, `dolu/taşan metin`, `kısmi/çevrimdışı veri` ve `kurtarılabilir hata`.

### Adım 3: Klavye-Öncelikli Erişilebilirlik ve 60/120 FPS Kare Bütçesi
1. Etkileşimli her kontrolü yerel semantik elemanla (`<button>`, `<input>`, `<dialog>`, `<nav>`) kur; özel bileşenlerde tam ARIA rolü, görünür `:focus-visible` halkası ve sıfır klavye tuzağı sağla.
2. Sık kullanılan eylemler için `Ctrl/Cmd+K` komut paleti ve tek tuş/kısayol erişimi tanımla.
3. `100+` satırlık tüm liste, tablo ve ağaç görünümlerinde görünüm penceresi sanallaştırması (*virtualization*) uygula.
4. Animasyonlarda yalnızca GPU birleştirici özelliklerini (`transform`, `opacity`, `120-180 ms`) kullan ve `prefers-reduced-motion` sistem tercihine uy.
5. Ana UI iş parçacığında `> 8 ms` süren JSON ayrıştırma, arama veya kriptografik işlemleri Web Worker ya da Rust arka plan iş parçacığına aktar.

### Adım 4: Canlı Görsel Eleştiri ve Enstrümantasyon Denetimi
1. Arayüzü çalıştır ve `chrome_devtools` MCP (veya Playwright) ile gerçek render çıktısını incele.
2. Masaüstü (`1440x900`), dizüstü (`1280x800`) ve dar görünüm (`390x844`) boyutlarında yatay taşma, metin kesilmesi ve hizalama kaymalarını doğrula.
3. Erişilebilirlik ağacını, kontrast oranlarını (`>= 4.5:1` metin, `>= 3.0:1` kontrol) ve LCP/INP zaman çizelgesini ölç.

## 3. Hata Ayıklama ve Sapma Kurtarma Protokolü
- **Girdi Takılması (`INP > 200 ms` / Düşük FPS):** DevTools Performance profilini aç; gereksiz yeniden çizimleri (*re-render*), sanallaştırılmamış dev listeleri ve senkron `localStorage`/IPC blokajlarını ayıkla.
- **Düzen Kayması (`CLS > 0.05`):** Boyutu belirsiz görsellere `aspect-ratio` ver, web fontlarında `font-display: optional/swap` metrik eşlemesi yap ve dinamik şeritler için önceden alan rezerve et.
- **Hidrasyon veya Tema Titremesi (FOUC):** SSR çıktısı ile istemci ilk çizimi arasında saat dilimi/rastgele kimlik farkı bırakma; tema jetonunu ilk boyamadan önce senkron uygula.

### Referans `DESIGN.md` Minimum Jeton Çekirdeği
Her yeni istemci modülünde `DESIGN.md` en az aşağıdaki semantik değişken katmanını barındırmalıdır:
```css
:root {
  --bg-canvas: oklch(0.16 0.01 255);
  --bg-surface: oklch(0.20 0.01 255);
  --border-subtle: oklch(0.30 0.01 255);
  --text-primary: oklch(0.95 0.01 255);
  --text-secondary: oklch(0.72 0.02 255);
  --accent-primary: oklch(0.68 0.14 235);
  --space-unit: 8px;
}
```

## 4. Deterministik Doğrulama Komutları
```powershell
# 1. Katı TypeScript tip kontrolü ve üretim derlemesi
npm run build ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 2. Bileşen ve durum makinesi birim testleri
npx vitest run ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 3. Playwright uçtan uca etkileşim, klavye navigasyonu ve erişilebilirlik testleri
npx playwright test ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 4. Tauri v2 / GPUI / Slint / Ratatui Rust çekirdeği varsa
if (Test-Path "Cargo.toml") {
  cargo fmt --all -- --check ; cargo clippy --workspace -- -D warnings ; cargo test --workspace
}
```

## 5. Teslim Öncesi Kalite Kontrol Listesi
- [ ] `DESIGN.md` jetonları dışında bileşenlerde sabitlenmiş rastgele renk veya boşluk değeri yok mu?
- [ ] Fareye hiç dokunmadan yalnızca klavye ile tüm birincil iş akışı tamamlanabiliyor mu?
- [ ] Canlı sayaçlarda ve veri tablolarında `tabular-nums` aktif ve sütun genişlikleri sabit mi?
- [ ] Yıkıcı işlemlerde (`Sil`, `Bağlantıyı Kes`) açık onay adımı veya geri alma (*undo*) var mı?
- [ ] Tarayıcı/uygulama konsolunda çalışma zamanı hatası, uyarı ve başarısız ağ isteği sayısı `0` mı?
