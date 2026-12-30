# HW-12 Mühendislik Yol Haritası: Parametrik 3B CAD, Mekanik FEA ve Robotik

Bu doküman; kod tabanlı ve kurumsal 3B mekanik tasarımdan sonlu elemanlar doğrulamasına
ve çok-gövdeli robotik simülasyona uzanan uçtan uca donanım mekaniği L2 başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Gereksinim, Çalışma Zarfı ve Tolerans Zinciri Tanımı
Mekanik tasarım; dış çalışma zarfı (*envelope*), statik ve darbeli yük senaryoları, çevresel
sızdırmazlık sınıfı (IP54/IP67), termal yayılım bütçesi ve hedef üretim yöntemi (FDM, SLA,
SLS, 3/5 eksen CNC, sac metal büküm, enjeksiyon kalıplama) kesinleştirilmeden başlamaz.
Kritik yataklama ve konnektör eşleşme eksenleri için en kötü durum (*worst-case*) ve RSS
(*Root Sum Squared*) 1B/3B tolerans yığılma analizi çıkarılır.

### Aşama 2: Parametrik B-Rep / CSG Modelleme ve COTS Entegrasyonu
- **Kod Tabanlı B-Rep (`Build123d` / `FreeCAD`)**: Tüm eskizler, ekstrüzyonlar, delik
  düzenleri ve montaj kısıtları sürüm kontrolünde izlenebilir Python modüllerinden üretilir.
  Yapısal boyutlar tekil parametre tablosundan okunur; sihirli sabit kullanılmaz.
- **CSG ve Kurumsal MCAD Köprüsü**: Hızlı aparat şablonlarında `OpenSCAD`, mevcut kurumsal
  PDM/PLM kasalarında ise SolidWorks, Siemens NX, PTC Creo ve CATIA yerel API'leri sürülür.
- **COTS Standart Parçalar**: ISO 4762 civatalar, DIN 934 somunlar, ısı çakmalı burçlar,
  608/625 serisi rulmanlar, GT2 kasnaklar ve step/BLDC motorlar resmi katalog ölçüsüyle bağlanır.

### Aşama 3: ECAD-MCAD Ortak Tasarım ve DFM Olgunlaştırma
`11-hw-embedded-ecad` modülünden gelen PCB `STEP AP242` veya IDF (`.emn`/`.emp`) paketiyle
mekanik muhafaza aynı montaj koordinat sisteminde birleştirilir:
- Montaj destek ayakları (*standoff*), PCB esnemesini önleyecek aralıkta (`<= 60 mm`) konumlanır.
- Yüksek güçlü yongalar ile alüminyum soğutucu gövde arasında TIM (termal ped) sıkışma payı
  (`0.5 mm - 1.5 mm` nominal, `%20` kontrollü sıkışma) bırakılır.
- 3B baskıda desteksiz köprü açıları (`>= 45 derece`), katman ayrılma yönü ve burç giriş konisi;
  CNC işlemede ise iç köşe takım yarıçapı erişimi ve bağlama referans yüzleri modele işlenir.

### Aşama 4: Yapısal ve Termal Sonlu Elemanlar Analizi (FEA)
Üretim geometrisinin basitleştirilmiş (*defeatured*, mikronluk kozmetik logoları temizlenmiş)
`STEP` kopyası `Gmsh` ağlayıcısına verilir. İkinci dereceden dört yüzlü (`C3D10` / `tet10`)
elemanlarla ağ üretilir ve en az iki farklı ağ yoğunluğunda yakınsama kanıtlanır.
`CalculiX` (`ccx`) veya ticari çözücülerde (ANSYS, Abaqus, Nastran):
- Statik yük altında von Mises eşdeğer gerilmesi ve maksimum sehim,
- İnce cidarlı dikmelerde doğrusal burkulma (*buckling*) yük çarpanı,
- Titreşimli ortamlarda rezonanstan kaçınmak için ilk 6 doğal mod frekansı,
- Elektronik kayıplardan kaynaklanan kararlı/geçici hal sıcaklık dağılımı çözülür.

### Aşama 5: Çok-Gövdeli Robotik Dinamik ve Eyleyici Doğrulaması
B-Rep katı çekirdeğinden her uzvun gerçek kütlesi, kütle merkezi ve asal eylemsizlik momentleri
çekilerek `MuJoCo` (MJCF) ve `ROS2` (URDF/SDF) tanımları otomatik üretilir. İçbükey parçalar
`CoACD` ile dışbükey çarpışma bileşenlerine bölünür. Dişli redüksiyon oranı, yansıyan rotor
eylemsizliği (*reflected inertia*), sürtünme ve tork-hız doyumu altında kontrol döngüsü sınanır.

### Aşama 6: Üretim Serbest Bırakma Paketi ve Teknik Dosya
Birim ve manifold onaylı `STEP AP242`, tabla yönü sabitlenmiş `3MF`, kritik geçme toleranslarını
gösteren `DXF`/`PDF` teknik kesit resimleri, BOM bağlantı listesi ve `Blender bpy` ile üretilen
kesit/patlatılmış montaj görselleri sürüm etiketiyle paketlenir.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart TD
    A["Gereksinim Zarfı ve Üretim Yöntemi (DFM)"] --> B["Parametre Sözleşmesi ve ECAD PCB STEP Girdisi"]
    B --> C["Parametrik B-Rep Katı Modelleme (Build123d / Pro MCAD)"]
    C --> D["Manifold Denetimi ve Boole Çakışma Testi"]
    D -->|"Çakışma > 0"| C
    D -->|"Sıfır Çakışma"| E["Blender bpy ve CAD İç Kesit Görsel Denetimi"]
    E --> F["Gmsh 2. Derece (tet10) Ağlama ve Yakınsama Kontrolü"]
    F --> G["CalculiX veya Ticari Çözücü Yapısal ve Termal FEA"]
    G -->|"FoS veya Sehim İhlali"| C
    G -->|"FoS Onaylı"| H["Kütle-Eylemsizlik Aktarımı ve CoACD Çarpışma Ağı"]
    H --> I["MuJoCo ve ROS2 Aktüatör-Kinematik Simülasyonu"]
    I -->|"Tork Doyumu veya Kararsızlık"| C
    I -->|"Dinamik Onaylı"| J["Üretim Paketi (STEP AP242 + 3MF + Teknik Dosya)"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Mühendislik Katmanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Seçim ve Geçiş Kriteri |
| :--- | :--- | :--- | :--- |
| Parametrik Katı CAD | `Build123d` (OCP), `FreeCAD`, `OpenSCAD` | SolidWorks, Siemens NX, PTC Creo, CATIA | Kod-tabanlı Git otomasyonunda `Build123d`; A-sınıfı yüzey, büyük PDM kasası ve GD&T resimde ticari MCAD. |
| Sonlu Elemanlar Ağlama | `Gmsh` (Netgen / HXT çekirdeği) | ANSYS Meshing, Altair HyperMesh | Betiklenebilir otomatik `tet10` ağlarda `Gmsh`; karmaşık kabuk-katı hibrit otomotiv ağlarında HyperMesh. |
| Yapısal ve Termal FEA | `CalculiX` (`ccx`, Abaqus uyumlu girdi) | ANSYS Mechanical, Abaqus, Simcenter Nastran | Statik, temaslı, modal ve iletim termalde `CalculiX`; ileri hiperelastik malzeme ve sertifikasyonda Abaqus/Nastran. |
| Robotik Fizik ve Kontrol | `MuJoCo`, `ROS2` (Gazebo Harmonic / MoveIt2) | NVIDIA Isaac Sim, MATLAB Simscape Multibody | Hızlı temas dinamiği ve kontrol doğrulamada `MuJoCo`; fotogerçekçi sensör sentetik verisinde Isaac Sim. |
| Görselleştirme ve Kesit | `Blender` (`bpy` Cycles / EEVEE) | KeyShot, Autodesk VRED | Başsız (*headless*) Python otomasyonlu teknik kesit ve montaj renderlarında `Blender bpy`. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Minimum Et Kalınlığı Bütçesi**:
  - FDM polimer baskıda `>= 1.6 mm` (en az 4 çevre duvarı), taşıyıcı gövdede `>= 2.4 mm`.
  - SLS PA12 naylon baskıda `>= 1.0 mm`, 6061-T6 CNC alüminyum işlemelerde `>= 1.2 mm`.
- **Geçme ve Baskı Boşluğu (*Clearance*) Bütçesi**:
  - FDM kayar geçmede radyal `0.20 mm - 0.30 mm`, pres/sıkı geçmede `0.05 mm - 0.10 mm`.
  - Hassas CNC yataklamalarda ISO 286 `H7/g6` veya rulman üreticisi mil/yuva toleransları.
- **Emniyet Katsayısı ($\text{FoS}$) Bütçesi**:
  - Bilinen izotropik metallerde statik yükte `FoS >= 1.5`, darbeli robotik uzuvlarda `FoS >= 2.5`.
  - Anizotropik FDM baskı parçalarında katman ayrılmasına (*delamination*) karşı `FoS >= 3.0`.
- **FEA Ağ Kalitesi ve Yakınsama Bütçesi**:
  - Ardışık iki ağ sıklığı arasında maksimum eşdeğer gerilme farkı `< %5`.
  - Minimum ölçekli Jakobiyen `> 0.20`, en-boy oranı (*aspect ratio*) kritik bölgede `< 10`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-HW12-01` | Manifold ve Birim Kapısı | `STEP AP242` ve `3MF` çıktılarında `0` açık kenar, pozitif hacim ve doğrulanmış `mm` birimi. |
| `G-HW12-02` | ECAD-MCAD Girişim Kapısı | Tüm montaj çiftlerinde Boole kesişim hacmi `= 0.0 mm^3` ve en az 2 ortogonal kesit render onayı. |
| `G-HW12-03` | Gerçek FEA Yakınsama Kapısı | `Gmsh` `tet10` kalite kontrolü temiz, `CalculiX` yakınsamış, `FoS` eşik üstünde ve sehim bütçe içinde. |
| `G-HW12-04` | Robotik Dinamik Kapısı | Pozitif tanımlı eylemsizlik tensörü ($I_{xx} + I_{yy} > I_{zz}$), `MuJoCo` koşumunda `0` tork doyumu aşımı. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **Birinci Dereceden (`tet4`) Ağ ile Eğilme Çözmek**:
   Kayma kilitlenmesi (*shear locking*) nedeniyle yapıyı yapay biçimde rijit gösterir ve sehimi
   hatalı biçimde düşük raporlar; bükülme gören her parçada ikinci dereceden `tet10` kullanın.
2. **Keskin İç Köşede Gerilme Tekilliği (*Singularity*) Kovalamak**:
   Radyus kırılmamış `90 derece` iç köşede ağ inceldikçe gerilme teorik olarak sonsuza gider;
   modele gerçek imalat radyusunu işleyin ve değerlendirmeyi radyus teğetinde yapın.
3. **FDM Parçayı İzotropik Metal Varsaymak**:
   Z-ekseni katmanlar arası çekme dayanımı XY düzleminin `%40-%60` seviyesine düşer; çekme
   ve eğilme yüklerini katman çizgilerine paralel hizalayın ve `FoS >= 3.0` uygulayın.
4. **Görsel STL Ağını Doğrudan Robotik Fizik Motoruna Beslemek**:
   Milimetre-metre birim kayması kütleyi $10^9$ kat saptırır, içbükey ağlar ise temas çözücüyü
   kararsızlaştırır; eylemsizliği B-Rep katısından, çarpışmayı `CoACD` ayrıştırmasından üretin.
5. **Model Ağacının Başında Pah ve Radyus Kırmak**:
   Erken radyuslar sonraki Boole çıkarma ve kabuk (*shell*) adımlarında OpenCASCADE çekirdeğini
   hataya düşürür; pah ve radyusları daima topoloji sabitlendikten sonra en son adımda uygulayın.

## 6. Modüller Arası Sözleşme ve Veri Teslim Matrisi

`HW-12` modülü tek başına çalışmaz; elektronik ve orkestrasyon katmanlarıyla aşağıdaki deterministik
dosya ve metrik sözleşmeleri üzerinden veri alışverişi yapar:

| Komşu Modül | Girdi Sözleşmesi (Tüketilen) | Çıktı Sözleşmesi (Üretilen) | Doğrulama Kriteri |
| :--- | :--- | :--- | :--- |
| `00-core-orchestrator` | Sistem zarfı, kütle tavanı ve hedef üretim adedi | Mekanik DoD kanıt paketi ve FEA/kinematik özet raporu | Tüm `G-HW12-*` kapılarının yeşil dönmesi. |
| `11-hw-embedded-ecad` | PCB dış kontur `STEP AP242`, montaj delikleri ve ısı kaynakları (W) | Muhafaza iç boşluk zarfı, soğutucu temas yüzeyi ve konnektör kesiti | `0.0 mm^3` girişim ve termal ped sıkışma uyumu. |
| `20-os-kernel-baremetal` | Gömülü kontrol döngüsü örnekleme periyodu (`dt`, PWM/CAN hızı) | Eyleyici tork-hız sınırı ve eklem eylemsizlik parametreleri | Kontrol periyodunda sıfır sayısal kararsızlık. |

### Parametrik CAD ve Çözücü Tekrarlanabilirlik Kuralları

1. **Birim ve Eksen Standardı**: Tüm B-Rep modelleri `mm-g-s` veya `m-kg-s` birim sistemini dosya
   başlığında açıkça taşır; robotik dışa aktarımda `ROS REP-103` (`+X` ileri, `+Y` sol, `+Z` yukarı)
   sağ el koordinat sistemi zorunludur.
2. **Ağ ve Çözücü Tohum Sabitlemesi**: Otomatik CI boru hattında ağ eleman sayısının ve FEA
   sonuçlarının sürümler arası sapmaması için `Gmsh` karakteristik uzunluk parametreleri
   (`Mesh.CharacteristicLengthMin/Max`) deterministik olarak kilitlenir.
3. **Sürüm Karşılaştırmalı B-Rep Farkı**: Mevcut bir parçada revizyon yapıldığında önceki `STEP`
   taban çizgisine karşı hacim, kütle merkezi ve bağlantı deliği eksen kayması otomatik raporlanır.

