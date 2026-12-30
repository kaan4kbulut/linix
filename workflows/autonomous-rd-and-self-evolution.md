# Çok-Ajanlı İş Akışı 5 — Otonom Ar-Ge Deney Döngüsü ve Öz-Güncelleme

Araştırma (*Research*) neyin mümkün olduğunu bulur; **Ar-Ge (*R&D*)** ise bunu izole ortamda deneyerek kanıtlar ve sistemi kendi kendine üst sürüme taşır. Bu protokol, `linix-computer` sisteminin kendi bilgisini, araçlarını ve modüllerini nasıl deneysel olarak geliştirdiğini tanımlar.

```mermaid
flowchart LR
    HYP["1. Yanlışlanabilir Hipotez & Başarı Ölçütü"] --> NEG{"experiments.md içinde daha önce çürütüldü mü?"}
    NEG -->|"Evet (Aynı Koşullar)"| SKIP["Kota Yakma: Çıkmaz Sokağı Atla"]
    NEG -->|"Hayır / Yeni Koşul"| POC["2. İzole Worktree / Scratch PoC & Benchmark"]
    POC --> EVAL{"3. Baseline vs Aday Deterministik Ölçüm"}
    EVAL -->|"Başarısız / Gerileme"| FAIL["4A. ./linix experiment ... RED (Negatif Hafıza)"]
    EVAL -->|"Kanıtlanmış Üstünlük"| PASS["4B. ./linix experiment ... GECTI"]
    PASS --> PROMOTE["5. Radar TOML + Modül SKILL/ROADMAP + ./linix upgrade"]
```

---

## 1. Yanlışlanabilir Hipotez Kurulumu

Hiçbir Ar-Ge çalışması *"Şunu bir deneyelim bakalım"* diye belirsiz başlatılmaz. Deney başlamadan önce 3 parametre sabitlenir:
- **Mevcut Temel Çizgi (*Baseline*):** Şu anki çözüm ve ölçülebilir değeri (ör. derleme süresi, $p99$ gecikme, RSS bellek, test kapsama veya doğruluk skoru).
- **Aday Hipotez:** *"X tekniği/aracı uygulandığında Y metriği en az %Z iyileşir ve hiçbir `[P0]` güvenlik/doğruluk kapısı kırılmaz."*
- **Negatif Hafıza Ön-Kontrolü:** [`var/memory/experiments.md`](../var/memory/experiments.md) okunarak aynı hipotezin daha önce aynı kısıtlar altında çürütülmediği doğrulanır.

---

## 2. İzole Kum Havuzu Deneyi (*Worktree / Scratch PoC*)

- Deneysel kod veya yapılandırma asla doğrudan `main` dalında veya çalışan kullanıcı ortamında denenmez.
- İzole bir `git worktree` (`wt/rd-<konu>`) veya geçici doğrulama dizininde en küçük ama **gerçek çözücü/çekirdek** kullanan prototip kurulur (sahte/mock sayılarla Ar-Ge kanıtı üretmek yasaktır).
- Hem temel çizgi (*baseline*) hem aday aynı donanım telemetrisi (`./linix telemetry`) altında ölçülür.

---

## 3. Pozitif ve Negatif Bilginin Kaydı (`./linix experiment`)

Bilimsel Ar-Ge'de **neyin çalışmadığını bilmek**, neyin çalıştığını bilmek kadar değerlidir:

- **Hipotez Çürütüldüyse (`RED`):**
  ```powershell
  ./linix experiment "<Hipotez Başlığı>" "RED" "<Ölçülen rakamlar ve neden başarısız olduğu>"
  ```
  İzole dal temizlenir; negatif sonuç [`var/memory/experiments.md`](../var/memory/experiments.md) içinde mühürlenir. Gelecekteki hiçbir ajan bu çıkmaz sokağa tekrar girmez.
- **Hipotez Kanıtlandıysa (`GECTI`):**
  ```powershell
  ./linix experiment "<Hipotez Başlığı>" "GECTI" "<Baseline vs Yeni ölçüm farkı ve kanıt komutu>"
  ```

---

## 4. Sistem Terfisi ve Küresel Öz-Güncelleme (`./linix upgrade`)

Kanıtlanan bir Ar-Ge çıktısı veya uzak depodan gelen yeni sistem evrimi şu sırayla canlı işletim sistemine terfi ettirilir:

1. **Radar ve Modül Güncellemesi:** `/usr/share/radar/<ceyrek>/<id>.toml` (`Assess -> Trial` veya `Trial -> Adopt` ve yeni `review_due_date`) ile ilgili `/modules/<id>/SKILL.md` güncellenir.
2. **Bayatlama ve Sağlık Denetimi:** `./linix radar-audit` komutu çalıştırılarak 180 günü dolmuş radar kayıtları ve 27 modül kapsama matrisi denetlenir.
3. **Atomik Sistem Yükseltme:** `./linix upgrade` komutu çalıştırılır:
   - Uzak GitHub sistem yedeğindeki (`origin/main`) yeni evrimleri çeker,
   - Radar tazelik denetimini (`radar-audit`) koşar,
   - Yeni atomik nesli (`gen-NNNN`) derler ve makine küresel bağlıysa (`--global`) tüm ajan koşumlarını (Antigravity, Claude Code, Codex, OpenCode) otomatik günceller,
   - SHA-256 kilit ve `gitleaks` sır kapısını doğrulayarak yükseltme özetini raporlar.
