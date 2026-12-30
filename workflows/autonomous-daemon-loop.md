# Çok-Ajanlı İş Akışı 3 — 7/24 Otonom Görev Kuyruğu ve Nöbet Otomasyonu

Bu protokol; kullanıcı başında değilken (gece nöbeti veya uzun soluklu görevlerde) onaylanmış bir [`04-DAG-GOREV-PLANI.toml`](../projects/_blueprint/04-DAG-GOREV-PLANI.toml) kuyruğunun güvenli, kota-dostu ve kendi kendini iyileştiren biçimde nasıl yürütüleceğini tanımlar.

## Güvenli Otonom Döngü Kuralları

1. **Ön-Kontrol (`Telemetry & Quota Check`):**
   - Döngü başlamadan önce `./linix telemetry` ile boş disk, boş RAM ve cihaz sıcaklığı kontrol edilir.
   - Kişisel etkileşimli model kotasını tüketmemek için [`etc/accounts/quota-policy.toml`](../etc/accounts/quota-policy.toml) ve [`etc/models/registry.toml`](../etc/models/registry.toml) içindeki otomasyon şelalesi (veya yerel GPU `Ollama` modelleri) kullanılır.
2. **Tek Görev + İzole Worktree:**
   - Kuyruktan bağımlılıkları `done` olan sıradaki tek bir atomik görev (`<= 5 dosya`) çekilir ve `wt/<gorev-id>` dalında izole açılır.
   - Ana dala (`main`) doğrudan yazılmaz ve kullanıcı onayı olmadan dış üretime `push`/deploy yapılmaz.
3. **Deterministik Sensör + Salınım Kesici:**
   - Görevin `verify_cmd` doğrulama komutu çalıştırılır.
   - Aynı hata imzası 2 kez tekrarlanırsa veya izin/ortam engeli çıkarsa kota yakmayı durdurur, görevi `blocked` olarak işaretler ve kök nedeni [`var/state/WORLD_STATE.md`](../var/state/WORLD_STATE.md) içine sabah raporu olarak yazar.
4. **Hafıza Konsolidasyonu:**
   - Geçen her görevden sonra `WORLD_STATE.md` güncellenir; yeni bir teknik ders keşfedildiyse `./linix learn` ile kaydedilir.
