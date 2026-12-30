# Çekirdek Yasası 35 — Canlı Öz-Farkındalık (`/proc`) ve Cihaz Telemetrisi

> **Amaç:** `linix-computer` sistemine bağlanan her yapay zekâ ajanı; hangi yılda, hangi günde, saat kaçta ve fiziksel olarak hangi cihazın üzerinde çalıştığını, o cihazın anlık donanım/kaynak durumunu ezberden değil **canlı sistem telemetrisinden** bilir.

---

## 1. Önyüklemede Zorunlu Canlı Telemetri Okuması (`/proc` Semantiği)

1. Ajan oturuma başladığında (veya zaman/kaynak duyarlı bir karar alacağında) `./linix telemetry` komutunu çalıştırır veya güncel [`/var/run/telemetry.local.json`](../var/run/) çıktısını okur.
2. Bu canlı sensör ajana şu 5 gerçeği verir:
   - **Kesin Zaman (`clock`):** Yerel ISO-8601 tarih ve saat, haftanın günü, saat dilimi (`UTC` farkı) ve işletim sistemi çalışma süresi (`uptime`). Eğitim kesim tarihinden kaynaklanan eski yıl sanrıları sıfırlanır.
   - **Fiziksel Cihaz Kimliği (`host`):** Çalışılan makinenin işletim sistemi, mimarisi ve eşleştiği [`/etc/hosts/*.toml`](../etc/hosts/) rolü (ör. ayrık GPU'lu Windows 11 ana iş istasyonu mu, 7/24 Linux ev sunucusu mu, yoksa pil/termal kısıtlı Android saha düğümü mü).
   - **Anlık Donanım Kaynakları (`resources`):** CPU çekirdek sayısı, toplam ve **anlık boş RAM (GB / %)**, çalışılan diskteki **boş alan (GB)**, takılı GPU ve VRAM kapasitesi.
   - **Güç ve Termal Durum (`power_thermal`):** Cihazın prizde mi bataryada mı çalıştığı, pil yüzdesi ve okunabiliyorsa sıcaklık durumu.
   - **Canlı Yapay Zekâ ve Araç Durumu (`live_services`):** Yerel model sunucusunun (`Ollama` `127.0.0.1:11434`) o an açık olup olmadığı, kurulu CLI ajanları ve Git/GitHub bağlantı hazırlığı.

## 2. Telemetriye Göre Otonom Davranış Uyarlaması

- **Düşük Bellek / Disk Koruması:** Boş RAM `< 3 GB` veya `%15`'in altındaysa paralel çoklu derleme (`cargo -j` / çoklu alt-ajan derlemesi) kısıtlanır.
- **Pil ve Termal Koruma:** Cihaz bataryadaysa veya termal sınır (`>= 42°C` mobil / yüksek fan yükü) aşılmışsa ağır arka plan indeksleme, video render veya uzun yük testleri başlatılmadan önce kullanıcı uyarılır ya da 7/24 sunucu düğümüne yönlendirme önerilir.
- **Gizlilik Kalkanı:** `var/run/` altındaki tüm canlı telemetri dosyaları `.gitignore` ile dışlanmıştır; makine adı, yerel kullanıcı yolu veya anlık ağ durumu **asla GitHub deposuna yazılmaz**.
