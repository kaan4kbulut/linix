# HW-13: Fiziksel Dünya, Akıllı Ev IoT ve Donanım Laboratuvarı — Mühendislik Yol Haritası

Bu belge; yerel-öncelikli akıllı ev ve bina otomasyonundan (`Home Assistant`, `MQTT`, `Matter`/`Thread`/`Zigbee2MQTT`, `ESPHome`) kenar kamera analitiğine (`Frigate`), endüstriyel saha hatlarından (`CAN-Bus`, `Modbus`, `RS-485`) laboratuvar enstrümantasyonu (`Sigrok`, `SCPI`, `SDR`) ve bağımsız fiziksel bekçi (*watchdog*) düğümlerine uzanan `L2` mühendislik yol haritasıdır.

---

## 1. Uçtan Uca Fiziksel Kenar ve Laboratuvar Yaşam Döngüsü Aşamaları

1. **Faz 1 — Fiziksel Güvenlik Zarfı, Güç ve RF/Kablo Topolojisi:**
   - Sensör ve aktüatörlerin arıza-güvenli (*fail-safe*) varsayılan durumları (ör. enerji kesildiğinde vana kapalı, kilit güvenli, ısıtıcı devre dışı) kilitlenir.
   - Kablolu saha hatları (`RS-485`, `CAN-Bus`, PoE Ethernet) ile kablosuz ağların (`Wi-Fi`, `Thread`, `Zigbee`, `Sub-GHz`) kanal ve güç bütçeleri planlanır.
2. **Faz 2 — Ağ İzolasyonu ve En Az Yetkili `MQTT` Omurgası:**
   - IoT düğümleri ve IP kameralar internete çıkışı güvenlik duvarında bloklanmış ayrık VLAN segmentlerine yerleştirilir.
   - mTLS sertifikalı, düğüm bazlı `ACL` kurallı ve `LWT` çevrimdışı izlemeli `MQTT` mesaj omurgası devreye alınır.
3. **Faz 3 — Bildirimsel Kenar Düğümleri ve Saha Veri Yolu Köprüleri:**
   - `ESPHome` veya `#![no_std]` saha düğümleri yerel koruma eşikleri ve imzalı OTA güncelleme desteğiyle derlenir.
   - `SocketCAN` ve `Modbus RTU/TCP` geçitleri deterministik sorgu periyotları, CRC denetimi ve zaman aşımı sayaçlarıyla bağlanır.
4. **Faz 4 — Yerel Kenar NVR (`Frigate`) ve Olay Korelasyonu:**
   - PoE kameralardan gelen RTSP akışları `go2rtc` ve donanım hızlandırıcılı `Frigate` boru hattından geçirilerek buluta tek kare göndermeden yerel nesne tespiti yapılır.
   - Kamera olayları kapı kontağı, PIR ve saha telemetrisiyle `Home Assistant` üzerinde birleştirilerek yanlış pozitif alarmlar elenir.
5. **Faz 5 — Donanım Laboratuvar Otomasyonu (`Sigrok`, `SCPI`, `SDR`):**
   - Osiloskop, lojik analizör, programlanabilir PSU ve elektronik yük cihazları `SCPI` / `sigrok-cli` betikleriyle otomatik test dizilerine bağlanır; RF girişim sorunları `SDR` ile spektrumda teşhis edilir.
6. **Faz 6 — Kaos/Kesinti Tatbikatı ve Bağımsız Fiziksel Watchdog:**
   - Şebeke elektriği, WAN interneti ve ana otomasyon sunucusu sırayla devre dışı bırakılarak batarya destekli telefon/sensör `watchdog` düğümünün bağımsız yerel koruma ve uyarı davranışı doğrulanır.

---

## 2. Fiziksel Kenar, Saha Veri Yolu ve Laboratuvar Mimari Diyagramı

```mermaid
flowchart LR
    FIELD["Saha Hatları (CAN-Bus / Modbus RS-485 / Sensörler)"] --> EDGE["Kenar Düğümleri (ESPHome / SocketCAN Geçidi)"]
    RF["Kablosuz Ağ (Matter / Thread / Zigbee2MQTT)"] --> MQTT["Sıkılaştırılmış MQTT Broker (mTLS + Konu ACL + LWT)"]
    EDGE --> MQTT
    CAM["PoE Kameralar (İzole No-WAN VLAN)"] --> NVR["Frigate Yerel NVR (go2rtc + EdgeTPU / OpenVINO)"]
    NVR --> MQTT
    MQTT --> HA["Home Assistant Yerel Otomasyon Çekirdeği"]
    LAB["Lab Cihazları (Sigrok Lojik Analizör + SCPI PSU/Osiloskop + SDR)"] --> HIL["Otomatik HIL ve Spektrum Doğrulama"]
    WDOG["Bağımsız Fiziksel Watchdog (Bataryalı Sensör / Telefon Düğümü)"] --> SAFE["Doğrudan Yerel Kesici Röle ve Bant Dışı Alarm"]
    HA --> WDOG
```

### Fiziksel Saha ve Kablosuz Protokol Seçim Matrisi

| Protokol / Katman | Fiziksel Ortam | Tipik Menzil / Hız | Determinizm ve Güvenlik Özelliği | Birincil Kullanım Senaryosu |
| :--- | :--- | :--- | :--- | :--- |
| **`CAN-Bus` / `CAN-FD`** | Bükümlü çift + `120 Ohm` uç | `40 m @ 1 Mbps` (`500 m @ 125 kbps`) | Tahribatsız öncelik arbitrasyonu, donanım CRC ve hata izolasyonu | Robotik aktüatörler, batarya BMS, araç/makine saha içi kontrol |
| **`Modbus RTU` (`RS-485`)** | Diferansiyel çift + ortak referans | `1200 m @ 9.6-115.2 kbps` | Tek-master sorgu döngüsü, galvanik izolasyonla yüksek EMI bağışıklığı | Enerji analizörü, VFD sürücü, HVAC, endüstriyel sıcaklık/basınç PLC |
| **`Matter` over `Thread`** | `802.15.4` IPv6 düşük güç mesh | Oda ölçeği kendi kendini onaran ağ | Uçtan uca IPv6 şifreleme, yerel çoklu yönetici (*Multi-Admin*) | Kilit, termostat, priz ve pille çalışan modern akıllı ev sensörleri |
| **`Zigbee2MQTT`** | `802.15.4` (`2.4 GHz`) koordinatör | Bina ölçeği yönlendiricili mesh | Doğrudan yerel MQTT köprüsü, geniş COTS sensör uyumluluğu | Sıcaklık/nem, su kaçağı, kapı manyetiği ve aydınlatma düğümleri |
| **PoE Ethernet + `ESPHome`** | `802.3af` kablolu bakır | `100 m @ 100 Mbps` (tek kabloda güç+veri) | Sıfır RF sıkışması, kesintisiz UPS beslemesi ve mTLS/API şifreleme | Kameralar, kritik röle panoları, laboratuvar güvenlik bekçileri |

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Mühendislik Alanı | Açık Kaynak Şampiyonları | Ticari Endüstri Standardı | Linix Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| **Bina ve Akıllı Ev Çekirdeği** | `Home Assistant`, `ESPHome`, `Zigbee2MQTT` | KNX Kurumsal, Crestron, Loxone, Kapalı Bulut Hub'ları | Bulutsuz `%100` yerel çalışma, YAML sürümlendirme ve geniş protokol köprüsüyle `Home Assistant` + `ESPHome` birincildir. |
| **Mesaj Omurgası (IoT Broker)** | `Eclipse Mosquitto`, `EMQX Open Source` | HiveMQ Enterprise, AWS IoT Core | Düşük ayak izli yerel kurulumlarda `Mosquitto` (mTLS+ACL), yüksek düğüm yoğunluğunda `EMQX` seçilir. |
| **Kenar Video ve NVR Analitiği** | `Frigate NVR` + `go2rtc` (`OpenVINO`/`EdgeTPU`) | Milestone XProtect, Ubiquiti UniFi Protect, Verkada | Sıfır bulut sızıntısı ve MQTT tabanlı milisaniye olay entegrasyonu için `Frigate` standarttır. |
| **Lojik Analiz ve Protokol Çözümleme** | `Sigrok` (`sigrok-cli`, `PulseView`, `fx2lafw`) | Saleae Logic Pro, Keysight / Rohde & Schwarz MSO | CI/HIL betiklerinde başsız (`sigrok-cli`) protokol doğrulaması için `Sigrok`; `>100 MHz` karma sinyalde donanım MSO kullanılır. |
| **Enstrüman Otomasyonu ve RF** | `PyVISA-py` (`SCPI`/LXI), `GNU Radio`, `rtl_433`, `Inspectrum` | NI LabVIEW, Keysight PathWave BenchVue, R&S Spektrum Analizörü | Metin tabanlı `git` içinde sürümlenebilen `Python + SCPI` betikleri ve ISM teşhisinde `rtl_433`/`Inspectrum` tercih edilir. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

### Sayısal Saha, Gecikme ve Enstrümantasyon Kısıtları
- **Yerel Aktüatör Tepki Gecikmesi:** Sensör tetiğinden yerel röle/ışık/alarm eylemine kadar uçtan uca yerel döngü gecikmesi `P99 < 150 ms` olmalıdır (dış internet kesikken de değişmez).
- **Kenar NVR Çıkarım ve CPU Bütçesi:** `Frigate` nesne tespiti çıkarım süresi kare başına `< 25 ms` olmalı; video kod çözme/hızlandırma GPU/NPU üzerinde kalarak ana bilgisayar CPU yükünü `< %30` sınırında tutmalıdır.
- **Saha Hattı Hata ve Zaman Aşımı Bütçesi:** `CAN-Bus` düğümleri `ERROR-ACTIVE` (`TEC/REC < 96`) durumunda kalmalı; `Modbus RTU/TCP` sorgularında CRC/zaman aşımı hata oranı `< %0.01` olmalıdır.
- **Lojik Örnekleme ve Pil Bütçesi:** Dijital protokol yakalamalarında örnekleme hızı hedef sinyalin en az `5x` katı olmalı; pille çalışan kritik saha sensörleri `>= 12 ay` çalışma ömrü ve düşük pil erken uyarısı (`<%20`) sunmalıdır.

### Zorunlu Doğrulama Kapıları (Gates)

| Kapı Kodu | Kapı Adı | Giriş Koşulu | Deterministik Kabul Kriteri |
| :--- | :--- | :--- | :--- |
| **IOT-G0** | Ağ İzolasyonu ve MQTT ACL Kapısı | VLAN kuralları + `mosquitto.conf` / `acl.conf` | Anonim bağlantı reddedildi; IoT/Kamera VLAN'ından WAN ping/DNS çıkışı bloklu. |
| **IOT-G1** | Çevrimdışı Yerel Kalıcılık Kapısı | Tamamlanmış `ESPHome` ve `Home Assistant` kurgusu | WAN fiziksel olarak kesikken tüm otomasyonlar ve yerel koruma eşikleri `< 150 ms` çalıştı. |
| **IOT-G2** | Saha Veri Yolu Fiziksel Kapısı | `CAN-Bus` / `RS-485` kablolama ve register haritası | İki uçta `120 Ohm` doğrulandı (`~60 Ohm` paralel hat direnci), 10.000 çerçevede `0` kayıp. |
| **IOT-G3** | Enstrümantasyon ve Watchdog Kapısı | `SCPI`/`Sigrok` betikleri + bağımsız bekçi düğümü | `SYST:ERR?` temiz, protokol izi çözümlendi ve ana sunucu fişi çekildiğinde watchdog alarmı tetiklendi. |

---

## 5. Kaçınılması Gereken Anti-Desenler

- **Bulut Köprüsüne Bağlı Fiziksel Güvenlik:**
  - *Fiziksel Etki:* İnternet veya üretici bulutu çöktüğünde kapıların, ısıtmanın veya su kesme vanasının işlevsiz kalması.
  - *Önlem:* Yerel API (`ESPHome`, `Matter`, `Zigbee2MQTT`, `Modbus`) olmayan bulut-zorunlu hiçbir donanımı kritik fiziksel döngüye sokma.
- **`2.4 GHz` Spektrum Çarpışması:**
  - *Fiziksel Etki:* Wi-Fi erişim noktası ile `Zigbee`/`Thread` koordinatörünü aynı frekans dilimine koymak yüksek paket düşmesine ve gecikmeli/hayalet sensör kopmalarına yol açar.
  - *Önlem:* Wi-Fi kanallarını `1` ve `6`'da tutarken `Zigbee`/`Thread` kanalını `25`'e sabitle ve koordinatörü USB 3.0 gürültüsünden uzatma kablosuyla ayır.
- **Sonlandırmasız ve Yıldız Topolojili `RS-485` / `CAN-Bus`:**
  - *Fiziksel Etki:* Uzun kablo uçlarında empedans uyumsuzluğu nedeniyle oluşan sinyal yansımaları çerçeve bozulmasına ve rastgele saha kopmalarına neden olur.
  - *Önlem:* Papatya dizilimi (*daisy-chain*) kullan, yalnızca ilk ve son düğümde `120 Ohm` sonlandırmayı kapat ve ortak sinyal referans hattını (`GND`) ihmal etme.
- **Aynı Sunucu Üzerinde Sanal Watchdog:**
  - *Sistem Etkisi:* İzlenen sunucu kilitlendiğinde veya UPS tükendiğinde aynı makinedeki konteyner bekçisi de sessizce ölür.
  - *Önlem:* Bekçi düğümünü ayrı bataryalı fiziksel donanımda (ikincil MCU veya hücresel/bataryalı saha telefonu) bağımsız çalıştır.

---

## 6. Saha ve Laboratuvar Teslim (Sign-Off) Dizin Yapısı

```text
release/iot-edge-rev1/
├── mqtt/                             # mosquitto.conf, acl.conf ve sertifika yenileme politikasi
├── esphome/                          # Yerel fail-safe korumali dugum YAML tanimlari
├── homeassistant/                    # Surumlenmis otomasyonlar, senaryolar ve LWT panolari
├── frigate/config.yml                # Donanim hizlandiricili kamera akis ve bolge maske kurallari
├── fieldbus/register_map.yaml        # Modbus RTU/TCP ve CAN-Bus DBC / register sozlesmesi
└── lab_hil/                          # Tekrarlanabilir SCPI olcum betikleri ve Sigrok referans izleri
```
