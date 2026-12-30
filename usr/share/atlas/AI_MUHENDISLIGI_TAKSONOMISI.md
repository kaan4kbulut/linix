# Yapay Zekâ Mühendisliği Evrensel Taksonomisi (10 Ana Dal · 42 Alt Dal) ve Ekosistem Sentezi

> **Amaç:** `Omarchy`, `OpenClaw`/`OpenBot`, `OpenCode`/`Oh-My-OpenAgent`, `ECC` (*Everything Claude Code*), `Orca`, `CC-Switch`, `Claude-Mem`, `CodeGraph`, `Crush`, `Goose` ve `OpenHands` ekosistemlerinin derin analiziyle çıkarılmış **tam kapsamlı Yapay Zekâ Mühendisliği haritası** ve `linix-computer` içindeki karşılıklarıdır.

---

## 1. İncelenen Öncü Sistemler: Neyi, Nasıl Yapıyorlar ve Biz Nasıl Üstüne Çıktık?

| Sistem & Açık Kaynak Depo | Neyi ve Nasıl Yapıyor? | Kör Noktası / Sınırı | `linix-computer` v3.1 Entegrasyonu |
| :--- | :--- | :--- | :--- |
| **Omarchy** (`omacom/omarchy` · `49K+ ★`) | DHH tarafından geliştirilen Arch+Hyprland geliştirici işletim sistemi. Sistem DNA'sı ile kullanıcı ayarlarını ayırır, geliştirici `dotfiles` varsayılanları ve güncellemelerde **Numaralı Göç Betikleri (`migrations/`)** sunar. | Yalnızca Arch Linux masaüstüne kilitlidir; Windows 11, Ubuntu sunucu veya mobil cihazlarda çalışmaz; çok-ajanlı bellek/model yönlendiricisi yoktur. | `./linix dotfiles plan` ([`etc/dotfiles/manifest.toml`](../../etc/dotfiles/manifest.toml)) ve `./linix migrate` ([`sbin/migrations/`](../../sbin/migrations/)) şema göç sistemi **çapraz-OS** (Win11 + Linux + Termux) olarak kuruldu. |
| **OpenClaw & OpenBot** (`openclaw/openclaw` `397K+ ★` · `CopilotKit/OpenBot` · `HKUDS/nanobot` `51K+ ★`) | Her zaman açık kişisel ajan ağ geçidi ve masaüstü ajan takımı. Yerel izin sınırları, mesajlaşma köprüleri, zamanlanmış görevler (heartbeat/cron) ve kendi aboneliğini bağlama (*BYOS*) sunar. | Ajan kuralları sık sık tek bir bot çalışma zamanına bağlı kalır; donanım/RTL/CAD/OS gibi 27 mühendislik disiplini derinliği yoktur. | [`etc/automations/schedules.toml`](../../etc/automations/schedules.toml), [`etc/accounts/quota-policy.toml`](../../etc/accounts/quota-policy.toml) BYOS kota şelalesi ve 15 farklı ajan koşumuna derlenen tek çekirdek olarak birleştirildi. |
| **OpenCode & Oh-My-OpenAgent** (`anomalyco/opencode` `237K+ ★` · `oh-my-openagent` `71K+ ★` · `charmbracelet/crush` `29K+ ★`) | Go/TUI tabanlı açık kaynak kodlama ajanı. [`models.dev`](https://models.dev/api.json) canlı model kataloğunu, `#variant` efor etiketlerini, `/connect` çoklu hesap girişini, LSP+`ast-grep` analizini ve çok-kişilikli paralel alt-ajanları kullanır. | Yalnızca kendi TUI oturumu içini yönetir; makinedeki diğer araçları (Antigravity, Claude Code, Codex, Cursor, program paketleri, kardeş repolar) yönetmez. | `./linix models sync` doğrudan `models.dev` canlı API'sine bağlandı; 5 kademeli efor matrisi ve OpenCode + Crush sürücüleri sisteme gömüldü. |
| **ECC, Claude-Mem & CodeGraph** (`affaan-m/ECC` `331K+ ★` · `claude-mem` `124K+ ★` · `codegraph` `81K+ ★`) | Koşum optimizasyonu: oturumlar arası sıkıştırılmış bellek, kancalarla tetiklenen atomik öğrenilmiş davranışlar (*Instincts*) ve yerel AST kod bilgi çizgesiyle `%60-80` daha az token harcama. | Dağınık eklentiler halinde kurulduklarında cihazlar arası deterministik SHA-256 kilit ve geri-alma (*rollback*) garantisi vermezler. | 4 katmanlı bilişsel hafıza (`lessons.md`, `experiments.md`, `WORLD_STATE.md`, `decisions/`), AST/RepoMap kuralları (`ast-grep`) ve atomik nesil (`gen-NNNN`) kilidiyle birleştirildi. |
| **Orca, CC-Switch & CCUsage** (`stablyai/orca` `222K+ ★` · `cc-switch` `165K+ ★` · `ccusage`) | Kendi aboneliklerinle sürü (*fleet*) çalıştırma, tek tıkla çoklu araç yapılandırma geçişi ve 5-saatlik abonelik/token limitlerini yerel loglardan sıfır telemetriyle izleme. | Çoğu masaüstü GUI bağımlıdır veya yalnızca 3-4 aracı destekler. | `./linix accounts`, `./linix quota` (yerel oturum tarama + 429 soğuma şelalesi), `./linix swarm` ve **14 ajan sürücüsü** doğrudan CLI/TUI çekirdeğine eklendi. |

---

## 2. Yapay Zekâ Mühendisliği Ana ve Alt Dalları (10 Ana Dal · 42 Alt Dal)

### Dal 1 — Bağlam ve İstem Mühendisliği (*Context & Prompt Engineering*)
1. **Önek Önbelleği (*Prefix Caching*) Mimarisi:** Değişmez anayasa kurallarını istemin başında tutarak `%90` önbellek okuma indirimi ve düşük `TTFT` sağlama.
2. **Kademeli Bağlam Açma (*Progressive Disclosure `L0 -> L1 -> L2`*):** Binlerce satırlık beceri ve şemayı peşinen yüklemek yerine görev anında açma.
3. **Otomatik Bağlam Sıkıştırma (*Compaction & Trajectory Pruning*):** Pencere dolmadan eski araç çıktılarını kayıpsız durum özetine indirgeme.
4. **Yapılandırılmış Çıktı & Gramer Kısıtlama:** JSON Schema, CFG/BNF kısıtlı dekodlama ve tipli araç çağrıları.
5. **Programatik İstem Optimizasyonu (`DSPy` / `TextGrad`):** El yordamıyla istem yazmak yerine altın eval veri setine göre istem/örnek derleme.

### Dal 2 — Kod Zekâsı ve Bilgi Getirme (*Code Intelligence & Hybrid RAG*)
6. **AST Tabanlı Kod Bilgi Çizgesi (*RepoMap / CodeGraph*):** `tree-sitter` ve `ast-grep` ile sembol/çağrı çizgesi çıkarıp PageRank ile en alakalı tanımları seçme.
7. **Yapısal Parçalama (*AST & Semantic Heading Chunking*):** Sabit karakter sayısı yerine fonksiyon/sınıf/başlık sınırlarından bölme.
8. **Yerel Hibrit Arama (`BM25/FTS5` + Yoğun Vektör `sqlite-vec`/`LanceDB`):** Tam sembol eşleşmesi ile anlamsal aramayı `RRF (k=60)` ile birleştirme.
9. **Çapraz-Kodlayıcı Yeniden Sıralama (*Cross-Encoder Reranking*):** İlk 20 adayı en yüksek kesinlikli 5 parçaya indirme.
10. **Zamansal Bilgi Çizgesi (*Bi-Temporal GraphRAG*):** Hangi mimari kararın ne zaman geçerli olduğunu ve ne zaman yürürlükten kalktığını izleme.

### Dal 3 — Test-Zamanı Hesaplama, Model Yönlendirme ve FinOps (*Model & Effort Routing*)
11. **5-Kademeli Akıl Yürütme Eforu (`minimal..xhigh`):** Görev karmaşıklığına göre düşünme bütçesi tahsisi ve aşırı-düşünme (*overthinking*) tuzağını engelleme.
12. **Canlı Model Kayıt Defteri Senkronu (`models.dev` / `LiteLLM`):** Bağlam limiti, araç desteği ve token fiyatlarını canlı API'den çekme.
13. **Çok-Hesaplı Kota Şelalesi (*BYOS + API + Local Failover*):** 5-saatlik abonelik pencerelerini izleme ve `429` anında otomatik yedek sağlayıcıya geçiş.
14. **Anlamsal ve İstem Önbellekleme (*Prompt & Semantic Caching*):** Tekrarlayan alt-ajan sorgularında sıfır maliyetli yanıt dönüşü.

### Dal 4 — Çok-Ajanlı Sürü Sistemleri (*Multi-Agent & Swarm Systems*)
15. **Hiyerarşik Orkestratör-İşçi (*Lead Architect -> Specialists*):** Sözleşmeyi önce kilitleyip alt görevleri uzmanlara dağıtma.
16. **Paylaşımlı Karatahta (*Blackboard Architecture*):** Eşzamansız çalışan ajanların doğrusal sohbet yerine ortak `BOARD.md` / `roster.json` üzerinden haberleşmesi.
17. **Git Worktree Fiziksel İzolasyonu:** Paralel yazıcı ajanların sıfır dosya çakışmasıyla ayrı dallarda (`wt/*`) kod üretmesi.
18. **Üretici-Denetçi Çifti (*Generator-Evaluator Adversarial Pair*):** Kodu yazan ajan ile testi/güvenliği denetleyen salt-okunur ajanın ayrılması.
19. **Hipotez Yarışı (*Best-of-N Worktree Race*):** Zorlu hatalarda iki farklı çözüm hipotezini ayrı worktree'lerde yarıştırıp deterministik test hakemiyle seçme.
20. **Protokol Birlikteliği (`MCP` + `ACP` + `A2A`):** Araçlar için MCP, editör-ajan köprüsü için ACP, ajanlar arası görev zarfı için A2A.

### Dal 5 — Ajan Koşum Mühendisliği (*Agent Harness Engineering*)
21. **İçerik-Özetli Güvenli Düzenleme (*Hash-Anchored / Exact-Target Edits*):** Satır kayması hatalarını önleyen tam eşleşmeli atomik dosya yamaları.
22. **LSP ve Derleyici Kapalı Çevrimi (*Deterministic Sensors*):** Her düzenleme sonrası tip kontrolcüsü, linter ve test koşucusundan anlık geri besleme.
23. **Salınım Kesici (*Oscillation Circuit Breaker*):** Aynı hata imzası 2-3 kez tekrarlandığında kör denemeyi durdurup kök neden eskalasyonu yapma.
24. **Yaşam Döngüsü Kancaları ve İçgüdüler (*Hooks & Instincts*):** Araç öncesi/sonrası deterministik güvenlik ve biçimlendirme kancaları.

### Dal 6 — Bilişsel Bellek ve Öz-Evrim (*Cognitive Memory & Self-Evolution*)
25. **Çalışma Belleği (*Working Memory*),** **26. Epizodik Bellek (`WORLD_STATE.md`),** **27. Semantik Bellek (`preferences.md` + `decisions/` + `radar/`),** **28. Prosedürel ve Negatif Bellek (`lessons.md` + `experiments.md`):** Başarılı desenleri beceriye, başarısız deneyleri negatif hafızaya dönüştürme.

### Dal 7 — Değerlendirme, Kıyaslama ve Gözlemlenebilirlik (*Evals & LLMOps*)
29. **Birim ve Yörünge Değerlendirmeleri (*Trajectory & Tool-Use Evals — `promptfoo`*):** Yalnızca son metni değil, ajanın seçtiği araç sırasını ve yan etkileri puanlama.
30. **Kirlenmemiş Canlı Kıyaslama (*SWE-bench, Terminal-Bench, LiveBench*):** Ezberlenmemiş gerçek mühendislik görevleriyle model seçimi.
31. **LLM-Yargıç Kalibrasyonu (*Judge Debiasing*) & Doğrulanabilir Ödül:** Uzunluk/konum önyargısını giderme ve mümkün olan her yerde deterministik test skoru kullanma.
32. **OpenTelemetry GenAI İzleme (`gen_ai.*`):** Görev başına gecikme, token, maliyet ve hata izi muhasebesi.

### Dal 8 — Yapay Zekâ Güvenliği, Korkuluklar ve Kum Havuzu (*AI Security & Guardrails*)
33. **Dolaylı İstem Enjeksiyonu ve MCP Araç Zehirlenmesi Kalkanı:** Dış web sayfası, repo veya üçüncü parti MCP açıklamalarından gelen metinleri **güvenilmeyen veri** sayma; gizli talimat çalıştırmama.
34. **En Az Yetkili Kum Havuzu (`bwrap`/Landlock/Job Object/Container):** Ağ, dosya sistemi ve ortam değişkeni sınırlandırması.
35. **Sıfır-Sır Sızıntı Önleme (`gitleaks` + PII Redaction):** `.env` okuma yasağı ve çıktı/git sır taraması.
36. **İnsan Onay Kapıları (*HITL Gates — `etc/gates.toml`*):** Yıkıcı veya dış dünyaya görünür işlemlerde zorunlu onay.

### Dal 9 — Temel Model Eğitimi ve Hizalama (*Pre-Training & Post-Training*)
37. **Akışlı Veri Kürasyonu (`MinHashLSH`, `13-gram` dekontaminasyon),** **38. 4D+ Paralel Eğitim & Özel Çekirdekler (`Triton`, `FlashAttention`, `FP8`, `Muon`),** **39. Eğitim Sonrası Hizalama (`SFT`, `LoRA/QLoRA`, `DPO`, `GRPO`, `RLVR`).**

### Dal 10 — Çıkarım Motorları ve Çok-Kipli Sistemler (*Inference & Multimodal AI*)
40. **Yüksek Verimli Sunum (`vLLM`, `SGLang` RadixAttention, `TensorRT-LLM`, `llama.cpp`),** **41. Niceleme ve Spekülatif Dekodlama (`FP8`/`AWQ`/`GGUF`),** **42. Gerçek Zamanlı Çok-Kipli Ajanlar (Full-Duplex Voice WebRTC, Görsel/CAD Render Öz-Eleştirisi, Programatik Video ve 24fps Etkileşimli Dünya Modelleri).**
