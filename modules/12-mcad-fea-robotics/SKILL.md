---
name: linix-12-mcad-fea-robotics
description: "Build123d/FreeCAD/MCAD parametrik modelleme, STEP AP242/3MF doğrulama, Gmsh+CalculiX yapısal/termal FEA ve MuJoCo/ROS2 robotik simülasyon uygulama kılavuzu."
---

# Operasyonel Beceri: Parametrik 3B CAD, Mekanik FEA ve Robotik (HW-12)

## Deterministik Uygulama Adımları

### Adım 1: Parametre Sözleşmesi ve ECAD/COTS Girdilerinin Sabitlenmesi
1. Üretim yöntemini (`CNC_6061`, `SLS_PA12`, `FDM_PETG`, `SAC_METAL`) ve malzeme sabitlerini
   (`E`, `nu`, `rho`, `sigma_yield`, `k_thermal`) tekil parametre modülünde tanımla.
2. `11-hw-embedded-ecad` çıktısı PCB `.step` modelini içe aktar; montaj deliği eksenlerini,
   maksimum bileşen tavan yüksekliğini ve dış konnektör referans düzlemlerini (*datum*) kilitle.
3. COTS parçaları (ISO 4762 metrik civata, ısı çakmalı pirinç burç, sabit bilyalı rulman,
   NEMA/BLDC motor flanşı) standart ölçülerinden çağır.
4. Geçme boşluklarını prosese bağla:
   - FDM kayar geçme: radyal `+0.25 mm`, sıkı geçme: `+0.08 mm`
   - CNC mil-delik geçme: ISO 286 `H7/g6` (kayar) veya `H7/p6` (pres)

### Adım 2: B-Rep Katı Modelleme ve Fiziksel Bütünlük İnşası
1. `Build123d` veya aktif ticari MCAD çekirdeğinde ana gövdeyi oluştur; minimum et kalınlığını
   ve burkulma önleyici takviye kaburgalarını (`rib_t <= 0.6 * wall_t`) parametrik kur.
2. Kapak birleşimlerinde dudak-kanal (*lip-and-groove*), IP sızdırmazlık gerekiyorsa O-ring
   sıkıştırma kanalı (`%18-%25` kesit sıkışması) ve kablo bükülme yarıçapı koridoru ekle.
3. Vida patronlarını dış duvara gusset/kaburga ile bağla; ısı çakmalı burç yuvalarında kademeli
   eriyik taşma cebi (*relief pocket*) bırak.
4. Gerilme yığılmasını önlemek için iç köşelere radyus, montaj ağızlarına pah kır; tüm katı
   unsurları tamamladıktan sonra `STEP AP242` ve `3MF` paketini dışa aktar.

### Adım 3: Manifold, Çakışma ve Kesit Görsel Denetimi
1. Her katı gövde için `is_valid()`, kapalı kabuk (*watertight*), pozitif hacim ve beklenen
   sınırlayıcı kutu (*bounding box*) kontrolünü otomatik testte çalıştır.
2. Çok parçalı montajdaki tüm gövde çiftleri için Boole kesişim hacmini hesapla:
   - Hedef koşul: `V_intersect == 0.0 mm^3`
   - Dişli/conta sıkışma bölgeleri açık istisna listesinde değilse her kesişimi hata say.
3. `Blender bpy` veya CAD görünüm aracında X, Y ve Z düzlemlerinden iç kesit renderı üret;
   vida boyu, burç oturma derinliği ve PCB alt boşluğunu görsel olarak doğrula.

### Adım 4: Gmsh Ağ Üretimi ve CalculiX (`ccx`) FEA Doğrulaması
1. Yük taşıyan `STEP` geometrisini `Gmsh` içine aktar; delik ve iç radyus çevrelerinde yerel
   ağ sıklaştırması uygulayarak ikinci dereceden dört yüzlü (`C3D10` / `tet10`) ağ üret.
2. Ağ kalite kapısını denetle:
   - Minimum ölçekli Jakobiyen `> 0.20`
   - Negatif veya sıfır hacimli eleman sayısı `== 0`
3. `CalculiX` `.inp` dosyasında malzeme kartını (`*MATERIAL`, `*ELASTIC`, `*CONDUCTIVITY`),
   gerçekçi mesnetleri (`*BOUNDARY`) ve kuvvet/tork/ısı yüklerini (`*CLOAD`, `*DLOAD`, `*DFLUX`) kur.
4. Kaba ve ince ağ arasında maksimum von Mises farkının `< %5` olduğunu doğrula;
   `FoS = sigma_yield / sigma_vm_max` değerini sınır eşikle karşılaştır.

### Adım 5: MuJoCo / ROS2 Kinematik ve Eyleyici Simülasyonu
1. B-Rep katılarından hesaplanan gerçek `mass`, `com` ve kütle merkezi etrafındaki `3x3`
   eylemsizlik tensörünü doğrudan MJCF ve URDF bağlantı (*link*) düğümlerine aktar.
2. İçbükey parçaları `CoACD` ile dışbükey çarpışma kümesine ayrıştır; görsel ve çarpışma
   geometrilerini ayrı gruplarda tut.
3. `MuJoCo` içinde `dt <= 0.002 s` adımıyla en kötü durum yük yörüngesini koştur; eklem
   torku, hız doyumu, öz-çarpışma ve destek çokgeni (*ZMP*) kararlılığını doğrula.

## Hata Triyajı ve Geri Dönüş Kuralları

| Hata Sınıfı | Kök Neden Belirtisi | Zorunlu Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| Bozuk B-Rep / Açık Kabuk | `STEP` dışa aktarımında serbest kenar | Erken kırılmış radyusları model sonuna taşı, teğet çakışmaları gider. |
| FEA Tekilliği (*Singularity*) | Ağ sıklaştıkça gerilmenin sonsuza gitmesi | Keskin iç köşeye fiziksel radyus ekle veya noktasal yükü yüzeye dağıt. |
| MuJoCo Kararsız Patlama | İlk birkaç adımda `NaN` hız veya fırlama | Birim dönüşümünü (`mm` -> `m`, `g` -> `kg`) ve eylemsizlik tensörünü düzelt. |

## Uygulama Kontrol Listesi

- [ ] Tüm yapısal ölçüler ve geçme toleransları isimli parametre sözlüğünden okunuyor.
- [ ] PCB ve COTS bileşenlerle montaj girişimi `0.0 mm^3` olarak doğrulandı.
- [ ] `STEP AP242` ve `3MF` dosyaları manifoldluk ve birim (`mm`) testinden geçti.
- [ ] En az iki ortogonal iç kesit render çıktısı üretildi ve bağlantı oturumu incelendi.
- [ ] `Gmsh` ikinci dereceden (`tet10`) ağ Jakobiyen ve `%5` ağ yakınsama testi tamamlandı.
- [ ] `CalculiX` yapısal ve termal çözümünde hedef `FoS` sağlandı.
- [ ] MJCF/URDF eylemsizlik matrisi pozitif tanımlı ve `MuJoCo` yörünge testi kararlı.

## Deterministik Doğrulama Komutları

```powershell
# 1. Parametrik CAD üretimi, manifoldluk ve Boole montaj çakışma testleri
pytest tests/mcad -q

# 2. İkinci dereceden 3B sonlu elemanlar ağı üretimi ve kalite kontrolü
gmsh build/part.step -3 -order 2 -o build/mesh.msh
gmsh -3 -check build/mesh.msh

# 3. CalculiX gerçek yapısal/termal çözücü koşumu
ccx -i build/structural_job

# 4. Robotik MJCF/URDF eylemsizlik ve aktüatör yörünge kararlılık testi
pytest tests/robotics_sim -q
```
