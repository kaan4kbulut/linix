# AI-60 Mühendislik Yol Haritası: Temel Modeller, Çıkarım ve 6 Katmanlı Ajan Koşumu

Bu belge, `60-ai-foundation-training-inference` modülünün hem insan mühendisler için mimari el kitabı hem de ajanlar için `L2` derin teknik referansıdır. Ham matematiksel optimizasyondan doğrulanabilir ödüllü hizalamaya (RLVR), düşük gecikmeli çıkarım sunumundan deterministik 6 katmanlı ajan koşumuna kadar uçtan uca üretim standardını tanımlar.

---

## 1. Uçtan Uca Yaşam Döngüsü Aşamaları

### Aşama 1: Matematiksel Çekirdek ve Akışlı Veri Kürasyonu
- **Lineer Cebir ve Spektral Kararlılık:** Derin ağlarda katmanlar arası Jacobian tekil değer dağılımının dengelenmesi; düşük dereceli adaptör (LoRA/DoRA) ve KV-cache sıkıştırmasında SVD rütbe analizi; politika hizalamasında ileri ve geri KL-Divergence rejimlerinin kontrolü.
- **Optimizasyon Dinamikleri:** Gömme, norm ve skaler parametrelerde ayrık ağırlık çürümesi uygulayan `AdamW`; gizli doğrusal katmanların 2B ağırlık matrislerinde Newton-Schulz iterasyonuyla gradyanları ortogonalize ederek örneklem verimini artıran `Muon`.
- **Veri Boru Hattı (`Ray Data`):** Heterojen CPU/GPU akışlı işleme, kalite sınıflandırıcıları, **MinHashLSH** yakın-kopya tekilleştirme, çok katmanlı PII temizleme, değerlendirme seti sızıntı arındırması ve Türkçe/kod verimliliği yüksek BPE veya Unigram tokenizasyon tasarımı.

### Aşama 2: Temel Model Mimarileri ve 4D+ Paralel Eğitim
- **Yoğun Mimari Yapıtaşları:** Ön-normalizasyonlu **RMSNorm**, kapılı **SwiGLU** FFN, uzun bağlam frekans ölçeklemeli **RoPE** (YaRN), çıkarım belleğini küçülten **GQA** ve düşük dereceli ortak gizli projeksiyonlu **MLA**.
- **Seyrek, Durum-Uzayı ve Çok-Kipli Modeller:**
  - İnce taneli uzmanlar ve yardımcı-kayıpsız önyargı güncellemesiyle dengelenen **MoE** (Mixture-of-Experts).
  - Doğrusal dizi karmaşıklığına sahip seçici **SSM / Mamba** katmanlarının tam dikkat bloklarıyla birleştirildiği hibrit mimariler.
  - Görüntü, ses ve sensör akışlarını ortak token uzayına eşleyen **Multimodal** modeller ve fiziksel/ortamsal geçişleri simüle eden eylem-koşullu **Dünya Modelleri**.
- **Sistem ve Çekirdek Mühendisliği:** `PyTorch` ve `JAX` üzerinde `CUDA`, `ROCm` ve `Triton` ile yazılmış FlashAttention, kaynaşık RMSNorm ve çapraz-entropi çekirdekleri; `BF16`, ölçekli `FP8` ve `FP4` tensör aritmetiği.
- **4D+ Paralellik Topolojisi:** FSDP (ZeRO-3 veri/durum parçalama), Tensor Parallelism (`TP`), Pipeline Parallelism (`PP`), Context Parallelism (`CP` / Ring Attention) ve Expert Parallelism (`EP`) katmanlarının küme topolojisine (NVLink vs InfiniBand/RoCE) göre eşlenmesi.

### Aşama 3: Eğitim Sonrası Hizalama (SFT, DPO, GRPO ve RLVR)
- **SFT ve DPO:** Doğrulanmış iz dizileriyle denetimli ince ayar (**SFT**) ve ayrı bir ödül ağı gerektirmeyen doğrudan tercih optimizasyonu (**DPO**).
- **GRPO ve Doğrulanabilir Ödüllü RL (RLVR):** Eleştirmen (critic) modelini ortadan kaldırarak grup içi göreli avantaj hesaplayan **GRPO**. Kod derleyicisi, birim test koşucusu, tip denetleyicisi veya formal kanıtlayıcıdan dönen deterministik doğruluk sinyalleriyle (**RLVR**) ödül korsanlığına kapalı derin akıl yürütme eğitimi.

### Aşama 4: Düşük Gecikmeli Çıkarım Sunumu ve Yerel-Öncelikli Hibrit RAG
- **Çıkarım Motorları:** Parçalanmayı önleyen **PagedAttention** ve çok turlu ajan istemlerinde ortak öneki yeniden kullanan **RadixAttention** ile `vLLM` ve `SGLang`; maksimum veri merkezi verimi için `TensorRT-LLM`; yerel iş istasyonu ve uç cihazlar için `llama.cpp`.
- **Hızlandırma ve Niceleme:** Taslak model veya çoklu başlıkla bellek-bant-genişliği darboğazını aşan **Speculative Decoding**; aktivasyon duyarlı **AWQ**, **GGUF** ve donanım yerel **FP8** kalibrasyonu.
- **Yerel-Öncelikli Hibrit RAG:** AST ve belge yapısına duyarlı parçalama; gömülü tek düğümde `sqlite-vec` + SQLite FTS5 (BM25), çok düğümlü üretimde `LanceDB` veya `Qdrant`; Reciprocal Rank Fusion (RRF) ve **Cross-Encoder Reranking** ile yüksek hassasiyetli bağlam seçimi.

### Aşama 5: 6 Katmanlı Deterministik Ajan Koşumu (Harness Engineering)
Olasılıksal dil modelini üretim sınıfı yazılım sistemine dönüştüren 6 katmanlı mimari kabuk:
1. **Progressive Disclosure (`L0 / L1 / L2`):** Bağlam penceresini şişirmeden görev anında derin bilgi açma.
2. **MCP + ACP Protokolleri:** Araç erişiminde şema garantili MCP, ajanlar arası koordinasyonda yapılandırılmış ACP mesajlaşması.
3. **Deterministik Sensörler:** Linter, derleyici, test ve şema doğrulayıcılardan gelen kesin hata sinyalleriyle kapalı çevrim düzeltme.
4. **İzole Worktree / Sandbox:** Paralel çalışan ajanların dosya sistemi ve süreç düzeyinde yalıtılması.
5. **`[P0]` Ciddiyet Kapısı ve Salınım Kesici:** Yıkıcı eylemleri bloklayan kapı ve aynı hatada 3 tur takılan ajanı durduran devre kesici.
6. **`promptfoo` Evals ve OTel Gözlemlenebilirlik:** Altın veri setiyle sürekli CI regresyon testi ve OpenTelemetry `gen_ai.*` izleriyle gecikme/maliyet denetimi.

---

## 2. Mimari Veri, Eğitim ve Ajan Koşumu Akış Diyagramı

```mermaid
flowchart LR
    A["Ham Veri Havuzu (Ray Data Akışı)"] --> B["Kürasyon (MinHashLSH + PII + BPE/Unigram)"]
    B --> C["4D+ Paralel Eğitim (PyTorch/JAX + Triton FP8/BF16)"]
    C --> D["Hizalama (SFT -> DPO/GRPO -> RLVR Derleyici/Kanıt Ödülü)"]
    D --> E["Çıkarım Motoru (vLLM / SGLang / TensorRT-LLM / llama.cpp)"]
    F["Yerel Hibrit RAG (sqlite-vec + FTS5 / LanceDB / Qdrant)"] --> G["Cross-Encoder Reranking (İlk 5 Bağlam)"]
    G --> H["6 Katmanlı Ajan Koşumu (L0/L1/L2 + MCP/ACP + Worktree)"]
    E --> H
    H --> I["Deterministik Sensörler (Derleyici / Test / P0 Kapısı)"]
    I -->|"Salınım Kesici (Maks 3 Tekrar)"| H
    I --> J["Kalite & Gözlemlenebilirlik (promptfoo Eval + OTel GenAI)"]
```

---

## 3. Açık Kaynak Şampiyonları ve Ticari Endüstri Standartları

| Teknoloji Katmanı | Açık Kaynak Şampiyonu | Ticari Endüstri Standardı | Seçim Kriteri ve Mimari Denge |
|---|---|---|---|
| Akışlı Veri Kürasyonu | `Ray Data`, `Datatrove` | Databricks Data Intelligence, Snowflake | Sıfır satıcı kilidi ve CPU+GPU karma boru hattı için `Ray Data` birincildir. |
| Dağıtık Eğitim & Çekirdek | `PyTorch` FSDP2, `JAX`, `Triton`, `Megatron-Core` | NVIDIA NeMo Enterprise, Yönetimli TPU Yığını | Özel MoE/MLA/SSM çekirdek geliştirmede `PyTorch` + `Triton` esneklik lideridir. |
| Hizalama & RLVR | `verl`, `TRL`, `OpenRLHF` | Sınır Model Sağlayıcı Dahili RL Altyapıları | Doğrulanabilir derleyici/test ödüllü GRPO döngülerinde `verl` yüksek verim sunar. |
| Çıkarım Sunumu | `vLLM`, `SGLang`, `llama.cpp` | `TensorRT-LLM` Enterprise, Bulut Model API | Ajan önek önbelleklemede `SGLang`/`vLLM`, çevrimdışı kenar dağıtımda `llama.cpp`. |
| Hibrit RAG Depolama | `sqlite-vec` + FTS5, `LanceDB`, `Qdrant` | Pinecone, Turbopuffer, Vertex AI Search | Gömülü tek dosyada `sqlite-vec`+FTS5; disk-öncelikli ölçekte `LanceDB`/`Qdrant`. |
| Eval ve Gözlemlenebilirlik | `promptfoo`, OpenTelemetry (`Phoenix` / `Langfuse`) | Braintrust, LangSmith Enterprise | CI kapısı otomasyonu ve veri egemenliği için `promptfoo` + yerel OTel zorunludur. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları

| Mühendislik Alanı | Sayısal Kısıt / Hedef Metrik | Doğrulama Kapısı (Gate) | Bloklayıcı Başarısızlık Koşulu |
|---|---|---|---|
| Eğitim Küme Verimi | `MFU >= %42` (Yoğun), `MFU >= %32` (Seyrek MoE) | `torch.profiler` / Nsight Compute izi | AllToAll/AllReduce darboğazı veya NaN gradyan sapması |
| Veri Hijyeni | Eval `13-gram` sızıntısı `= 0`, PII kaçak oranı `= 0` | Otomatik dekontaminasyon ve PII tarayıcı | Eğitim kümesinde altın değerlendirme sorusu bulunması |
| Niceleme Sadakati | AWQ/FP8/GGUF sonrası altın eval kaybı `<= %1.5` | `promptfoo` karşılaştırmalı regresyon koşusu | Şema uyumunda veya görev başarısında `> %1.5` düşüş |
| Çıkarım Gecikmesi | `TTFT p95 <= 400 ms`, `TPOT p95 <= 25 ms/token` | Eşzamanlı yük altında sentetik kıyaslama | KV-cache OOM hatası veya kuyruk gecikmesi patlaması |
| Hibrit RAG Kesinliği | `NDCG@10 >= 0.82`, enjekte edilen parça `<= 6` | Etiketli altın sorgu-belge doğrulama seti | BM25 katmanı olmadan yalnızca yoğun vektör araması yapılması |
| Ajan Bağlam Bütçesi | `L0` başlangıç sistem + araç yükü `<= 4.000 token` | Koşum başlangıç token bütçe denetçisi | Tüm MCP ve beceri metinlerini ilk turda isteme gömmek |
| Ajan Döngü Güvenliği | Aynı hata tekrarı `< 3`, maksimum tur `<= 25` | Salınım kesici ve `pytest` koşum testleri | Sonsuz yeniden deneme döngüsü veya izolesiz dosya yazımı |

---

## 5. Kaçınılması Gereken Anti-Desenler

1. **Bağlam Çöplüğü (Context Stuffing):** Onlarca araç şemasını ve filtresiz RAG çıktısını tek isteme yığarak hem dikkat doğruluğunu düşürmek hem de token bütçesini yakmak; `L0/L1/L2` kademeli açma kullan.
2. **Salt Vektör Araması Yanılgısı:** Tam sembol adı, hata kodu veya sürüm numarası aramalarında başarısız olan saf vektör benzerliğine güvenmek; her zaman FTS5/BM25 + yoğun vektör + Reranker üçlüsünü kur.
3. **Ölçümsüz İstem Değişikliği (Vibe Tuning):** Altın değerlendirme seti koşmadan el yordamıyla sistem istemi veya sıcaklık parametresi değiştirmek; her değişiklik `promptfoo` CI kapısından geçmelidir.
4. **Ödül Korsanlığına Açık RL:** Zayıf bir ödül modelini kandırarak uzun ama yanlış yanıtlar üreten politika eğitmek; kod ve mühendislik alanlarında derleyici/test tabanlı **RLVR** kullan.
5. **Kafadan VRAM ve Küme Boyutlandırma:** Optimizer durumlarını, aktivasyonları ve KV-cache büyümesini analitik formülle hesaplamadan donanım tahsis edip çalışma anında OOM çökmesi yaşamak.
6. **Sensörsüz ve Salınım Kesicisiz Otonom Döngü:** Derleyici veya test hatasını okumadan aynı bozuk yamayı tekrar tekrar deneyen ajan kurgulamak; 3-hata salınım kesici ve deterministik sensör zorunludur.
7. **Gözlemlenebilirlik Körlüğü:** Hangi ajan adımının kaç token harcadığını ve hangi araç çağrısında takıldığını OTel `gen_ai.*` izleriyle kaydetmeden çok-ajanlı sistemi üretime açmak.

---

## 6. L2 Derin Referans: Analitik Kapasite Denklemleri ve 6 Katmanlı Koşum Sözleşmesi

### 6.1 Eğitim, KV-Cache ve Bant Genişliği Denklemleri
Ajan hiçbir küme veya çıkarım boyutlandırmasını tahmine dayandırmaz; aşağıdaki deterministik denklemleri uygular:

```text
# 1. Karma Duyarlıklı Eğitim Durum Belleği (BF16 Ağırlık/Gradyan + FP32 AdamW)
Bytes_Model_State = P * (2 [ağırlık] + 2 [gradyan] + 4 [ana ağırlık] + 8 [m,v momentleri]) = 16 * P
Bytes_Per_GPU_FSDP = (16 * P) / N_dp + Bytes_Activations + Bytes_AllGather_Buffer

# 2. Çıkarım KV-Cache Kapasitesi (GQA / MLA)
Bytes_KV_GQA = 2 * L * H_kv * D_head * S_seq * B_batch * Bytes_dtype
Bytes_KV_MLA = L * (D_latent + D_rope) * S_seq * B_batch * Bytes_dtype

# 3. Bellek-Bant-Genişliği Sınırlı Dekodlama Teorik Alt Sınırı (TPOT)
TPOT_min_sec = (P_active * Bytes_weight + Bytes_KV_read) / HBM_Effective_Bandwidth
```

### 6.2 Mimari Seçim Karar Matrisi (Yoğun vs MoE vs SSM/Mamba)
- **Yoğun Transformer (GQA + RoPE + SwiGLU):** `<= 32B` ölçeğinde en basit dağıtım ve öngörülebilir gecikme profili gerektiğinde seçilir.
- **İnce Taneli MoE (MLA + Yardımcı-Kayıpsız Yönlendirme):** Toplam bilgi kapasitesini büyütürken token başına aktif FLOPs (`P_active << P_total`) maliyetini sabit tutmak için `EP + TP` topolojisinde seçilir.
- **Hibrit SSM / Mamba + Tam Dikkat:** `128K+` uzunluklu kod deposu, günlük akışı ve sürekli sensör dizilerinde doğrusal `O(N)` ön-dolum (prefill) ve sabit durum belleği elde etmek için tercih edilir.

### 6.3 RLVR Doğrulanabilir Ödül Boru Hattı Kuralları
1. Her eğitim istemi izole bir sanal alanda çalıştırılabilir birim testleri, tip denetimi veya formal kanıt yükümlülüğü taşır.
2. GRPO grup örneklemesinde (`G = 8..16` tamamlama) ödül yalnızca deterministik doğrulayıcı geçtiğinde `r = 1.0`, biçim/şema hatasında `r = -0.5`, derleme/test başarısızlığında kısmi aşama skoru olarak atanır.
3. Referans politikaya göre KL sapması eşiği aşıldığında öğrenme hızı düşürülür veya erken durdurma tetiklenir.

### 6.4 6 Katmanlı Ajan Koşumu Çalışma Zamanı Sözleşmesi
| Koşum Katmanı | Zorunlu Teknik Mekanizma | Çalışma Zamanı Doğrulama Kanıtı |
|---|---|---|
| `K1` Progressive Disclosure | `L0` dizin özeti -> `L1` `SKILL.md` -> `L2` `ROADMAP.md` | İlk tur sistem bağlamı `<= 4.000 token` |
| `K2` MCP + ACP İletişimi | Katı JSON Schema doğrulamalı MCP araçları ve tipli ACP zarfı | Şema dışı argümanda araç çalıştırmadan deterministik ret |
| `K3` Deterministik Sensörler | `pytest`, `ruff`, `cargo check`, tip ve şema doğrulayıcıları | Sensör çıkış kodu `0` olmadan görev kapanışı engeli |
| `K4` İzole Yürütme | Bağımsız Git worktree veya ağ-kısıtlı kapsayıcı sandbox | Ana çalışma ağacında çakışma ve yan etki sayısı `= 0` |
| `K5` `[P0]` Kapısı & Kesici | Tehlikeli komut blokajı + 3 ardışık aynı hata imzası sayacı | 3. tekrarda otomatik durdurma ve yapılandırılmış eskalasyon |
| `K6` Eval & OTel Telemetri | `promptfoo` altın kümesi + OTel `gen_ai.usage.*` iz kaydı | Sürüm başına tam gecikme, maliyet ve doğruluk raporu |

