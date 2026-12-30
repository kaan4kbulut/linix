# Çok-Ajanlı İş Akışı 4 — Derin Araştırma, Kapsam Genişletme ve Kör Nokta Keşfi

Bu boru hattı; kullanıcı açık uçlu bir konuyu araştırmak, bir sistemin kapsamını genişletmek, **bilinmeyen bilinmeyenleri (kör noktaları)** yakalamak veya mimari eksikleri gidermek istediğinde yürütülen 5 aşamalı çok-ajanlı istihbarat protokolüdür.

```mermaid
flowchart TD
    Q["Araştırma veya Kapsam Genişletme İsteği"] --> D["Aşama 1: 5 Eksenli Sorgu Ağacı Ayrıştırması (CORE-00 + CORE-01)"]
    D --> R1["Eksen 1: Akademik & Standart (arxiv + fetch + RFC/ISA)"]
    D --> R2["Eksen 2: Açık Kaynak & Kod (exa + context7 + gh search + ast-grep)"]
    D --> R3["Eksen 3: Endüstri & Bütçe (Ölçek, p99, FinOps, Lock-in)"]
    R1 & R2 & R3 --> ADV["Aşama 3: Karşıt-Kanıt ve Kör Nokta Avcısı (SEC-70 + CORE-01)"]
    ADV --> MAT["Aşama 4: Atomik İddia-Kanıt Doğrulama Matrisi"]
    MAT --> ACT["Aşama 5: Kapsam Genişletme, Radar TOML ve Modül Evrimi"]
```

---

## Aşama 1 — 5 Eksenli Sorgu Ağacı Ayrıştırması (*Query-Tree DAG*)

Tek bir arama sorgusuyla yetinmek yasaktır. [`01-research-radar`](../modules/01-research-radar/AGENT.md) problemi birbirinden bağımsız 5 araştırma dalına böler:

1. **Teorik ve Standart Temel:** İlgili IETF RFC, IEEE/JEDEC/RISC-V şartnamesi ve `arxiv` MCP üzerinden hakemli/ön-baskı akademik makaleler.
2. **Açık Kaynak Şampiyonlar ve Gerçek Kaynak Kod:** `exa` MCP, `context7` MCP ve `gh search repos/code` ile üretimde çalışan açık kaynak uygulamalar, `ast-grep`/`rg` ile gerçek kod desenleri.
3. **Endüstriyel Üretim Sınırları ve Fiziksel Bütçe:** Bellek (RSS), gecikme ($p99$), enerji/termal maliyet, kurumsal ölçek darboğazları ve çıkış maliyeti (*exit cost*).
4. **Karşıt-Kanıt ve Çöküş Analizi (*Disconfirmation Search*):** *"Bu yaklaşım nerede çöker?"*, *"Why we migrated away from X"*, post-mortem raporları ve `osv-scanner` CVE geçmişi.
5. **27-Modül Çapraz Kör Nokta Taraması (*Scope Expansion*):** Kullanıcının başlangıçta hiç sormadığı ama sistem büyüdüğünde darboğaz yaratacak komşu disiplinler ([`modules/INDEX.md`](../modules/INDEX.md) üzerinden güvenlik, AI korkulukları, yerel-öncelikli senkron, gözlemlenebilirlik, erişilebilirlik, lisans/hukuk, FinOps, donanım/termal sınırlar).

---

## Aşama 2 — Çok-Kaynaklı Paralel Kazı (*Zero-Hallucination Retrieval*)

| Kaynak Katmanı | Birincil Araç / MCP | Doğruladığı Gerçeklik |
| :--- | :--- | :--- |
| **SDK / Çerçeve API'si** | `context7` MCP | Sürüm sabitli güncel fonksiyon imzaları ve resmi kullanım desenleri |
| **Akademik Literatür** | `arxiv` MCP (`arxiv-mcp-server`) | Algoritmik sınırlar, mimari kıyaslamalar, matematiksel/sistem kanıtları |
| **Semantik Web & Kod** | `exa` MCP + isteğe bağlı `brave`/`tavily`/`firecrawl` | Güncel mühendislik mimarileri, gerçek üretim post-mortemleri |
| **Spesifikasyon & RFC** | `fetch` MCP (`mcp-server-fetch`) | Ham protokol standartları, resmi `CHANGELOG.md` ve `SECURITY.md` |
| **Depo & Zafiyet Sağlığı** | `gh`, `osv-scanner`, `ast-grep`, `rg` | Bakım hızı, bus factor, CVE geçmişi, SPDX lisansı ve gerçek kod kalitesi |

---

## Aşama 3 — Adversarial Kör Nokta Sorgulaması (*"Neyi Gözden Kaçırdık?"*)

İlk bulgular toplandıktan sonra ajan zorunlu olarak **Kırmızı Takım Eleştirmeni** şapkasını takar ve şu 4 soruyu yanıtlamadan sentezi kapatamaz:

1. **Yol Bağımlılığı Kırıcı:** İlk bulduğumuz popüler çözüme aşırı mı bağlandık? Tam tersi mimari yaklaşım hangi durumda daha üstün?
2. **Sessiz Varsayım Avı:** Ağın her zaman açık olduğu, verinin belleğe sığdığı, tek cihaz kullanıldığı veya API kotasının sınırsız olduğu gibi gizli varsayımlar var mı?
3. **Kapsam Boşluğu (*Missing Sub-disciplines*):** 27 modüllük bilgisayar ve yapay zekâ atlasında bu konuyla kesişen ama raporda henüz değinilmeyen hangi alt dal açıkta kaldı?
4. **Negatif Hafıza Kontrolü:** [`var/memory/experiments.md`](../var/memory/experiments.md) içinde daha önce denenip reddedilmiş bir çıkmaz sokağı tekrar mı öneriyoruz?

---

## Aşama 4 — Atomik İddia-Kanıt Matrisi (*Claim-Evidence Verification*)

Teslim edilen araştırma raporundaki her kritik teknik/sayısal iddia aşağıdaki üç statüden biriyle etiketlenir:

- **`[DOĞRULANDI — Seviye 1/2/3]`:** Doğrudan birincil kaynak URL'si, RFC bölümü, makale kimliği (`arXiv:XXXX.XXXXX`) veya kaynak kod satırıyla kanıtlandı.
- **`[ÇELİŞKİLİ KANIT]`:** Dokümantasyon ile gerçek kaynak kod veya farklı benchmarklar çelişiyor; her iki kanıt açıkça yazılır ve Ar-Ge deneyi önerilir.
- **`[DOĞRULANAMADI / HİPOTEZ]`:** Birincil kanıt bulunamadı; kesin gerçek gibi sunulmaz, [`autonomous-rd-and-self-evolution.md`](./autonomous-rd-and-self-evolution.md) deney kuyruğuna aktarılır.

---

## Aşama 5 — Sistem İçine Kalıcı İşleme (*Self-Contained Consolidation*)

Araştırma sohbet penceresinde uçup gitmez; doğrulanan çıktılar sistemin kalıcı hafızasına işlenir:
1. Yeni teknoloji/araç kararıysa `./linix radar "<Ad>" "<ADOPT|TRIAL|ASSESS|HOLD>" "<Kanıt>"` ve `/usr/share/radar/<ceyrek>/<id>.toml` güncellenir.
2. Kapsam genişlemesi bir modülün pratiğini değiştiriyorsa ilgili `/modules/<id>/SKILL.md` ve `ROADMAP.md` güncellenir.
3. `./linix radar-audit && ./linix switch` ile tüm cihazlara ve ajan koşumlarına derlenir.
