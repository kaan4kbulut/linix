# SCI-81 Mühendislik Yol Haritası: Bilimsel Hesaplama, Matematik, Veri Bilimi ve CBS

Bu doküman; matematiksel modelleme, yöneylem araştırması, biçimsel kısıt çözümü, reaktif veri
bilimi, etkileşimli görselleştirme, doğrulanmış akademik literatür sentezi ve mekânsal CBS
analizlerini sıfır halüsinasyonla yürütmek için hazırlanan L2 mühendislik başvuru kılavuzudur.

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Sıfır Kafadan Hesap ve Sembolik-Sayısal Köprü (`SymPy` -> `NumPy`/`SciPy`)
Dil modelleri olasılıksal token üreticileridir; aritmetik ve kalkülüste sessiz yuvarlama veya işaret
hatası yapabilirler. `SCI-81` kapsamında hiçbir matematiksel adım zihinden yürütülmez:
- Cebirsel türetimler, seri açılımları, boyut analizi ve analitik türev/integraller önce `SymPy`
  üzerinde tam kesirli (`Rational`) temsille kanıtlanır.
- Yüksek boyutlu doğrusal cebir, özdeğer, seyrek sistem ve diferansiyel denklem çözümleri `lambdify`
  aracılığıyla BLAS/LAPACK destekli `NumPy` ve `SciPy` çekirdeklerine aktarılır; her çözüm sonunda
  koşul sayısı ($\kappa(A)$) ve artık vektör normu ($\|r\|_\infty$) otomatik sınanır.

### Aşama 2: Yöneylem Araştırması ve SMT Kısıt Mühendisliği (`OR-Tools` & `Z3`)
Karar ve planlama problemleri sezgisel tahminle değil matematiksel programlamayla çözülür:
- **Kombinatoryal Optimizasyon (`Google OR-Tools`)**: Üretim/vardiya çizelgeleme, araç rotalama
  (`VRP`), kesme/paketleme ve ağ akışlarında `CP-SAT` ve MIP çözücüleri kullanılır. Sert kısıtlar
  ile ceza ağırlıklı yumuşak kısıtlar ayrıştırılır ve optimalite boşluğu (*gap*) raporlanır.
- **Biçimsel Mantık ve Tatmin (`Z3` SMT)**: Karmaşık iş kuralları, protokol değişmezleri ve
  konfigürasyon uzayları birinci dereceden mantık formüllerine dönüştürülerek çelişkisizlik kanıtı
  (`unsat_core`) veya somut karşı-örnek (*counterexample*) üretilir.

### Aşama 3: Reaktif, Git-Dostu Veri Bilimi (`Marimo`, `DuckDB`, `Polars`, `scikit-learn`)
Klasik Jupyter (`.ipynb`) defterlerindeki gizli bellek durumu ve bozuk Git farkları kökünden elenir:
- **Reaktif Defter Mimarisi**: Tüm analiz defterleri saf Python `.py` dosyası olarak saklanan,
  hücre bağımlılıklarını yönlü çevrimsiz çizge (DAG) olarak çözen `Marimo` ile geliştirilir.
- **Sıfır-Kopya Veri Motoru**: Apache Arrow sütunsal bellek düzeni üzerinde `DuckDB` SQL ve `Polars`
  tembel (`LazyFrame`) sorgu optimizasyonu kullanılarak tek makinede yüz milyonlarca satır işlenir.
- **Sızıntısız Modelleme**: `scikit-learn` iş akışlarında özellik dönüşümü, eksik veri doldurma ve
  modelleme tek bir `Pipeline` nesnesine kilitlenir; belirsizlik ve kalibrasyon metrikleri zorunludur.

### Aşama 4: Etkileşimli Görselleştirme ve Doğrulanmış Akademik Sentez
- **Görsel Analitik**: Statik ekran görüntüleri yerine `Vega-Lite` deklaratif JSON şemaları, `Plotly`
  grafikleri ve sıfır dış bağımlılıklı HTML/Canvas `Generative UI` simülasyon widget'ları üretilir.
- **Akademik Literatür Doğrulaması**: `ArXiv`, `OpenAlex` ve `Semantic Scholar` sorgularıyla yalnızca
  birincil kaynak metaverisi doğrulanmış çalışmalar sentezlenir; her iddia `DOI` veya `arXiv ID` taşır.

### Aşama 5: Coğrafi Bilgi Sistemleri ve Mekânsal Analiz (`PostGIS`, `GDAL`, `QGIS`)
Vektör ve raster boru hatları `GDAL`/`OGR`, `PostGIS` ve GeoParquet standartlarıyla kurulur; her
katmanın `EPSG` koordinat referans sistemi açıkça izlenir, topolojik geçerlilik (`ST_IsValid`) ve
`GIST` / R-Tree mekânsal indeksleme zorunlu tutulur.

## 2. Mimari Akış Diyagramı

```mermaid
flowchart LR
    A["Problem Tanımı, SI Birimleri ve Sabit Tohum (Seed)"] --> B{"Problem Sınıfı"}
    B -->|"Analitik / Sayısal"| C["SymPy Sembolik Türetim -> NumPy / SciPy Çözücü"]
    B -->|"Optimizasyon / Mantık"| D["Google OR-Tools (CP-SAT / VRP) ve Z3 SMT"]
    B -->|"Tablosal / İstatistik"| E["Parquet -> DuckDB + Polars -> scikit-learn Pipeline"]
    B -->|"Mekânsal / CBS"| F["GDAL / PostGIS / QGIS (Açık CRS + GIST İndeks)"]
    B -->|"Akademik Literatür"| G["ArXiv + OpenAlex + Semantic Scholar DOI Doğrulama"]
    C --> H["Artık Hata, Kısıt ve İstatistiksel Geçerlilik Kapısı"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["Reaktif Marimo (.py) + Vega-Lite / Plotly / Generative UI"]
```

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standardı Karşılaştırması

| Bilimsel Alan | Açık Kaynak Şampiyonu | Ticari / Platform Endüstri Standardı | Mühendislik Tercih Gerekçesi |
| :--- | :--- | :--- | :--- |
| Sembolik ve Sayısal Matematik | `SymPy`, `NumPy`, `SciPy` | MATLAB, Wolfram Mathematica | Saf Python ekosisteminde Git-dostu otomasyon, sıfır lisans kilidi ve C/Fortran BLAS hızı. |
| Yöneylem ve Kısıt Çözümü | `Google OR-Tools` (`CP-SAT`), `Z3` SMT | Gurobi, IBM ILOG CPLEX | Çizelgeleme, VRP ve mantıksal tatminde endüstri lideri açık kaynak performans ve tam taşınabilirlik. |
| Reaktif Veri Bilimi ve SQL | `Marimo`, `DuckDB`, `Polars`, `scikit-learn` | Databricks Notebooks, Snowflake, SAS | `.py` tabanlı deterministik DAG defterleri ve yerel Arrow/Parquet üzerinde sıfır-kopya analitik hız. |
| Görselleştirme ve CBS | `Vega-Lite`, `Plotly`, `PostGIS`, `GDAL`, `QGIS` | Tableau, Power BI, Esri ArcGIS Pro | Deklaratif JSON grafik şeması, OGC/SQL uyumlu mekânsal veritabanı ve başsız (*headless*) CI otomasyonu. |

## 4. Sayısal Bütçe, Kısıt İlkeleri ve Zorunlu Doğrulama Kapıları

- **Sayısal Doğruluk ve Tekrarlanabilirlik Bütçesi**:
  - Zihinden (kodsuz) üretilmiş sayısal veya istatistiksel sonuç sayısı `0`.
  - Doğrusal ve diferansiyel çözücülerde göreli artık hata toleransı `rtol <= 1e-7`.
  - Sabit tohum (`seed`) altında iki ardışık çalıştırma arasındaki çıktı sapması `0`.
- **Optimizasyon ve Veri Boru Hattı Bütçesi**:
  - Teslim edilen `OR-Tools` / `Z3` çözümlerinde sert kısıt ihlali sayısı `0`.
  - Yerel `10M` satır Parquet toplama/filtreleme sorgularında `DuckDB`/`Polars` hedef süresi `< 2 s`
    ve bellek taşması (*OOM*) `0`.
- **Akademik ve Mekânsal Doğruluk Bütçesi**:
  - Doğrulanmamış `DOI` / `arXiv ID` içeren literatür referansı `0`.
  - Tanımsız CRS (`SRID = 0`) veya onarılmamış geçersiz poligon geometrisi `0`.

| Kapı Kodu | Doğrulama Kapısı (Gate) | Zorunlu Kanıt ve Geçiş Ölçütü |
| :--- | :--- | :--- |
| `G-SCI81-01` | Sıfır Kafadan Hesap ve Artık Kapısı | Tüm sayısal sonuçların `pytest` ile doğrulanan betik çıktısından üretilmesi ve artık normunun bütçe içinde olması. |
| `G-SCI81-02` | Kısıt ve Optimalite Doğrulama Kapısı | `OR-Tools` / `Z3` çıktısının çözücüden bağımsız doğrulama fonksiyonundan `%100` sıfır ihlalle geçmesi. |
| `G-SCI81-03` | Reaktif Defter ve Sızıntısız ML Kapısı | `marimo check` sıfır hata; `scikit-learn` dönüşümlerinin tam `Pipeline` izolasyonunda çalışması. |
| `G-SCI81-04` | CRS Mekânsal ve DOI Kaynak Kapısı | Tüm CBS katmanlarında açık `EPSG` + `ST_IsValid` onayı ve literatür tablosunda `%100` geçerli kimlik. |

## 5. Kaçınılması Gereken Anti-Desenler

1. **LLM Metin Tahminiyle Aritmetik, İstatistik veya Birim Dönüşümü Yapmak**:
   İnandırıcı görünen ama basamak veya büyüklük mertebesi yanlış sonuçlar üretir; en küçük hesabı
   dahi çalıştırılabilir `Python` / `DuckDB` betiğiyle doğrulayın.
2. **Gizli Durumlu `.ipynb` Defterleriyle Üretim Analizi Teslim Etmek**:
   Silinmiş hücrelerden kalan bellek değişkenleri analizi bozar; saf `.py` tabanlı `Marimo` kullanın.
3. **Eğitim ve Test Verisini Bölmeden Önce Ölçekleme (`StandardScaler.fit`) Yapmak**:
   Test dağılımını eğitime sızdırarak yapay yüksek doğruluk üretir; tüm adımları `Pipeline` içine gömün.
4. **`EPSG:4326` Enlem-Boylam Dereceleri Üzerinde Düzlemsel Alan/Mesafe Hesaplamak**:
   Enleme bağlı ağır metrik çarpılma yaratır; daima jeodezik `geography` veya yerel metrik CRS kullanın.
5. **Büyük Veri Kümesini `pandas.read_csv` ile Tamamen Belleğe Yüklemek**:
   Tip çıkarım hatalarına ve OOM çökmesine yol açar; şemalı `Parquet` + `DuckDB` / `Polars` `scan` kullanın.

## 6. Modüller Arası Sözleşme ve Entegrasyon Matrisi

1. **`00-core-orchestrator` Entegrasyonu**: Karar ve kapasite planlama problemlerinde orkestratöre
   deterministik `OR-Tools` / `Z3` çözüm JSON'u ve duyarlılık sınırları sunulur.
2. **`01-research-radar` Entegrasyonu**: `ArXiv`, `OpenAlex` ve `Semantic Scholar` taramalarından
   elde edilen doğrulanmış makale bulguları `01-research-radar` birincil kaynak standartlarıyla eşlenir.
