---
name: linix-81-science-math-analytics
description: "SymPy/NumPy/SciPy deterministik hesaplama, OR-Tools/Z3 kısıt çözümü, Marimo/DuckDB/Polars veri bilimi, Generative UI, akademik sentez ve PostGIS/GDAL CBS kılavuzu."
---

# Operasyonel Beceri: Bilimsel Hesaplama, Matematik, Veri Bilimi ve CBS (SCI-81)

## Deterministik Uygulama Adımları

### Adım 1: Sıfır Kafadan Hesap — Sembolik ve Sayısal Matematik (`SymPy` / `NumPy` / `SciPy`)
1. İzole `uv` ortamında kayan nokta yuvarlama hatasına duyarlı sabitleri `sympy.Rational` ile kur;
   cebirsel sadeleştirme, Jakobiyen/Hessian ve analitik türevleri `SymPy` ile türet.
2. Sayısal değerlendirme için ifadeyi `sympy.lambdify(..., modules="numpy")` ile derle; doğrusal
   sistemlerde `np.linalg.inv(A) @ b` yerine `scipy.linalg.solve(A, b)` ve koşul sayısı kontrolü kullan.
3. Sayısal integrasyon ve ODE çözümlerinde açık `rtol=1e-8, atol=1e-10` belirle; çözümü denklemde
   yerine koyarak maksimum artık hatayı (*residual*) doğrula.

### Adım 2: Yöneylem Araştırması ve Biçimsel Kısıt Çözümü (`OR-Tools` & `Z3`)
1. Çizelgeleme, kapasiteli rotalama (`VRP`) ve kaynak tahsisinde `ortools.sat.python.cp_model`
   (`CP-SAT`) kullan; sabit işçili deterministik parametreleri ve zaman sınırını açıkça ata.
2. Çözücü döndüğünde yalnızca sayısal skoru değil; durum bayrağını (`OPTIMAL` vs `FEASIBLE`), en iyi
   alt/üst sınırı (*bound*) ve her sert kısıtın sağlandığını bağımsız bir doğrulayıcı fonksiyonla sına.
3. Mantıksal kural çelişkisi ve biçimsel doğrulama görevlerinde `z3.Solver()` kur; `unsat` durumunda
   `unsat_core()` ile çelişen minimum kural alt kümesini çıkar.

### Adım 3: Reaktif Veri Bilimi (`Marimo`, `DuckDB`, `Polars`, `scikit-learn`)
1. Ham CSV/JSON yerine sıkıştırılmış ve şemalı `Parquet` kullan; ağır filtreleme/birleştirmeleri
   disk-dışı vektörel çalışan `DuckDB` SQL ve `Polars` `LazyFrame` (`scan_parquet`) üzerinde yürüt.
2. Keşif ve sunum defterlerini saf Python `Marimo` (`.py`) formatında yaz; hücreler arası tekil
   değişken tanımı kuralını `marimo check` ile doğrula.
3. Makine öğrenmesinde tüm ölçekleme ve kodlama adımlarını `sklearn.pipeline.Pipeline` içine göm;
   veri yapısına uygun katmanlı veya grup bazlı çapraz doğrulama ve kalibrasyon hatası raporla.

### Adım 4: Etkileşimli Görselleştirme (`Generative UI`, `Plotly`, `Vega-Lite`) ve Akademik Sentez
1. İstatistiksel grafiklerde deklaratif `Vega-Lite` şeması veya `Plotly` kullan; eksen birimleri,
   örneklem büyüklüğü ($n$) ve güven aralıkları olmadan çıplak ortalama çubuğu çizme.
2. Parametre duyarlılık analizleri için harici ağ bağlantısı gerektirmeyen tek dosya HTML/Canvas
   `Generative UI` simülatörü üret.
3. Akademik literatür taramasında `OpenAlex`, `Semantic Scholar` ve `ArXiv` API kayıtlarından
   `DOI` / `arXiv ID`, yayın yılı, örneklem ve kısıt alanlarını çekerek kanıt tablosu oluştur.

### Adım 5: Coğrafi Bilgi Sistemleri ve Mekânsal Analiz (`PostGIS`, `GDAL`, `QGIS`)
1. Girdi katmanlarını `gdalinfo` / `ogrinfo` ile denetle; tanımsız CRS veya bozuk poligonları
   (`ST_MakeValid`) analiz öncesinde düzelt.
2. Mesafe, tampon (*buffer*) ve alan hesaplamalarında `EPSG:4326` derecelerini doğrudan kullanma;
   `PostGIS` `geography` tipini ya da bölgeye uygun metrik `EPSG` projeksiyonunu (`ST_Transform`) seç
   ve `GIST` mekânsal indeksini (`CREATE INDEX ... USING GIST`) zorunlu kıl.

## Hesaplama ve Veri Hata Triyajı Tablosu

| Arıza Belirtisi | Tipik Kök Neden | Mühendislik Müdahalesi |
| :--- | :--- | :--- |
| Matris çözümünde büyük sapma | Kötü koşullu (*ill-conditioned*) matris veya `inv()` | `np.linalg.cond` ölç; QR/SVD ayrıştırması veya Tikhonov regülarizasyonu uygula. |
| `CP-SAT` modeli `INFEASIBLE` dönüyor | Birbiriyle çelişen sert kısıtlar | Kısıtlara gevşetme (*slack*) değişkenleri veya varsayım (*assumption*) etiketleri ekleyip çelişki çekirdeğini bul. |
| Eğitimde yüksek, testte çökük skor | Ön-işleme veya hedef sızıntısı (*data leakage*) | Dönüşümleri tam `Pipeline` içine al; grup/zaman bazlı bölünmeyi denetle. |
| CBS alan/mesafe hesabı anlamsız | Derece (`EPSG:4326`) biriminde düzlemsel geometri | Katmanı yerel UTM / Eşit Alan CRS'ine projekte et veya jeodezik `geography` kullan. |

## Uygulama Kontrol Listesi

- [ ] Tüm sayısal iddialar çalıştırılmış betik çıktısına dayanıyor; kafadan hesap oranı `0`.
- [ ] Kayan nokta karşılaştırmalarında açık tolerans (`rtol`/`atol`) ve artık hata kontrolü mevcut.
- [ ] `OR-Tools` / `Z3` çözümlerinde bağımsız kısıt doğrulayıcısı `%100` geçti.
- [ ] Veri keşfi `.ipynb` yerine Git-dostu `Marimo` (`.py`) ile yazıldı ve `marimo check` temiz.
- [ ] Tüm akademik kaynaklar geçerli `DOI` / `arXiv ID` ile, CBS katmanları açık `EPSG` koduyla mühürlendi.

## Deterministik Doğrulama Komutları

```powershell
# 1. Statik kod kalitesi ve Marimo reaktif DAG doğrulaması
uv run ruff check .
uv run marimo check notebooks/

# 2. Sayısal tolerans, kısıt çözücü ve mekânsal CRS birim testleri
uv run pytest -q --durations=5

# 3. DuckDB analitik sorgu planı ve Parquet şema bütünlük kontrolü
duckdb -c "SELECT count(*) FROM read_parquet('data/*.parquet');"
```
