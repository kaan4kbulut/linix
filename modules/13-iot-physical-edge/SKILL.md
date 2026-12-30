---
name: linix-13-iot-physical-edge
description: "Home Assistant, MQTT ACL, Matter/Thread/Zigbee2MQTT, ESPHome, Frigate NVR, CAN/Modbus/RS-485 saha hatları ve Sigrok/SCPI/SDR laboratuvar uygulama kılavuzu."
---

# Operasyonel Beceri: Fiziksel Dünya, Akıllı Ev IoT ve Donanım Laboratuvarı (HW-13)

Bu beceri; yerel-öncelikli IoT ağlarının, kenar kamera analitiğinin (`Frigate`), endüstriyel saha veri yollarının (`CAN-Bus`, `Modbus`, `RS-485`), laboratuvar enstrümantasyonunun (`Sigrok`, `SCPI`, `SDR`) ve bağımsız fiziksel bekçi (*watchdog*) düğümlerinin deterministik kurulum adımlarını tanımlar.

## Adım 1: İzole Ağ, RF Kanal Planı ve En Az Yetkili `MQTT` Sözleşmesi

1. **VLAN ve RF Ayrımı:** Kameraları ve saha sensörlerini internete çıkışı kapalı `No-WAN IoT VLAN` segmentine al. `2.4 GHz` bandında Wi-Fi kanallarını (`1`, `6`) sabitleyip `Zigbee2MQTT` ve `Thread` ağlarını uzak `802.15.4` kanallarına (`20` veya `25`) kilitle.
2. **Konu Ağacı ve `LWT`:** Tüm düğümler `linix/<bolge>/<dugum_id>/state`, `.../cmd` ve `.../availability` (`online`/`offline` `LWT` kalıcı mesajı) şemasına uymalıdır.
3. **Broker ACL Sıkılaştırması (`edge/mqtt/acl.conf`):** Anonim girişi kapat, her düğüme yalnızca kendi dalında yazma izni ver:

```text
# Otomasyon cekirdegi yalnizca yetkili agaclari okur ve komut yazar
user ha_core
topic read linix/+/+/state
topic read linix/+/+/availability
topic write linix/+/+/cmd

# Saha dugumu yalnizca kendi kimligi altina telemetri basabilir
pattern write linix/lab/%u/state
pattern write linix/lab/%u/availability
pattern read  linix/lab/%u/cmd
```

## Adım 2: Arıza-Güvenli `ESPHome`, `Frigate` Kenar NVR ve Fiziksel Watchdog

1. **Yerel Korumalı `ESPHome` Düğümü:** Ağ veya `Home Assistant` kopsa bile donanım bekçisini ve aşırı sıcaklık/su kesme rölesini çip üzerinde yerel çalıştır:

```yaml
esphome:
  name: lab-power-watchdog
  on_boot:
    priority: 600
    then:
      - switch.turn_off: heater_relay

api:
  reboot_timeout: 15min

sensor:
  - platform: sht4x
    temperature:
      name: "Kabin Sicakligi"
      on_value_range:
        above: 55.0
        then:
          - switch.turn_off: heater_relay
```

2. **`Frigate` Yerel NVR:** Kamera alt akışını (`sub-stream`, `720p`, `5 fps`) donanım dedektörüne (`edgetpu` veya `openvino`) ver; ana akışı (`main-stream`) yeniden kodlamadan (`copy`) `go2rtc` üzerinden kaydet ve hareket maskeleriyle sahte tetikleri sıfırla.
3. **Telefon / Sensör Bekçi Düğümü:** Bataryalı ikincil bir düğüm (Android/Termux veya LiFePO4 destekli ESP32) üzerinden şebeke enerjisini, kabin sıcaklığını ve ana sunucu kalp atışını izle; eşik aşıldığında doğrudan yerel siren/kesici rölesini ve bant dışı uyarı kanalını tetikle.

## Adım 3: Endüstriyel Saha Hatları (`CAN-Bus`, `Modbus RTU/TCP`, `RS-485`)

1. **Fiziksel Hat Bütünlüğü:** `RS-485` (`A/B` bükümlü çift + ortak `GND` referansı) ve `CAN-Bus` (`CAN_H`/`CAN_L`) hatlarının yalnızca iki fiziksel ucuna `120 Ohm` sonlandırma direnci tak; yıldız (*star*) dallanmadan kaçın ve galvanik izolatör + TVS diyot kullan.
2. **Deterministik Sorgulama:** `Modbus RTU` hattında tek aktif master kullan, çerçeveler arası `3.5` karakter sessizlik süresine uy ve her register için ölçek çarpanı, birim, endianness ve zaman aşımı (`<= 250 ms`) tablosunu sabitle.
3. **SocketCAN Denetimi:** Linux kenar geçidinde `ip -details link show can0` ile `ERROR-ACTIVE` durumunu ve bit hızını (`500 kbps` / `1 Mbps`) doğrula; hata sayaçları yükselen düğümü veri yolundan izole et.

## Adım 4: Laboratuvar Enstrümantasyonu (`Sigrok`, `SCPI`, `SDR`)

1. **Protokol Çözümleme (`sigrok-cli`):** Hatalı saha/kart haberleşmesinde tahmin yürütme; hedef saat frekansının en az `4x–10x` örnekleme hızıyla yakalama alıp protokol çözücüsünden geçir.
2. **Programlanabilir Ölçüm (`SCPI`):** Güç kaynağı akım sınırını ve osiloskop tetikleme eşiklerini tekrarlanabilir `SCPI` komut dizileriyle (`*IDN?`, `MEAS:VPP?`, `SYST:ERR?`) sürümlendir; her otomatik ölçüm sonunda cihaz hata kuyruğunun `0,"No error"` döndüğünü doğrula.
3. **SDR Spektrum Analizi:** Kablosuz paket kaybında ISM bandı (`433.92 MHz`, `868 MHz`, `2.4 GHz`) taban gürültüsünü (`noise floor`) ve görev döngüsü (*duty cycle*) ihlallerini `rtl_433` / `Inspectrum` ile yakala.

## Deterministik Kontrol Listesi

- [ ] `Mosquitto` anonim erişime kapalı, mTLS aktif ve her düğüm kendi `ACL` dalıyla sınırlı.
- [ ] WAN kesildiğinde tüm anahtarlar, röleler, `Zigbee`/`Matter` cihazları ve yerel alarmlar kesintisiz çalışıyor.
- [ ] `Frigate` dedektör çıkarım gecikmesi `< 25 ms` ve kamera VLAN'ının dış internet çıkışı kapalı.
- [ ] `CAN-Bus` ve `RS-485` hatlarında iki uçta `120 Ohm` sonlandırma doğrulandı; CRC hatası yok.
- [ ] Fiziksel `watchdog` düğümü ana sunucu kapandığında veya şebeke kesildiğinde bağımsız alarm üretti.

## Doğrulama Komutları

```bash
mosquitto -c edge/mqtt/mosquitto.conf -t
esphome config edge/nodes/lab_power_watchdog.yaml
sigrok-cli -i captures/bus_trace.sr -P i2c:scl=SCL:sda=SDA -A i2c=address-read:address-write:data-read:data-write
ip -details -statistics link show can0
```
