# Çekirdek Yasası 40 — 4 Katmanlı Bilişsel Bellek ve Öz-Evrim Döngüsü

`linix-computer`, modern ajan bellek araştırmalarındaki (*Letta/MemFS işletim sistemi bellek modeli* + *Zep/Graphiti zamansal bilgi geçerliliği* + *Anthropic Context Engineering*) dört bilişsel bellek katmanını doğrudan dosya sistemi üzerinde uygular:

---

## 1. Dört Bilişsel Bellek Katmanı

1. **Çalışma Belleği (*Working Memory* — Bağlam Penceresi & Önek Önbelleği):**
   - Değişmez çekirdek yasaları (`kernel/*`) önek önbelleğini (*Prompt Caching*) korumak için oturum başında sabitlenir.
   - Büyük dokümanlar peşinen yüklenmez (`L0 INDEX.md -> L1 SKILL.md -> L2 ROADMAP.md` *Just-in-Time* yükleme); işi biten uzun araç çıktıları özetlenerek bağlam çürümesi (*context rot*) önlenir.
2. **Epizodik Bellek (*Episodic Memory* — Ne Oldu ve Nerede Kaldık?):**
   - [`/var/state/WORLD_STATE.md`](../var/state/WORLD_STATE.md) ve Git geçmişi; aktif hedefleri, tamamlanan kilometre taşlarını ve yarım kalan görev devrini (`DEVIR`) kronolojik gerçeklik olarak tutar.
3. **Semantik Bellek (*Semantic Memory* — Kalıcı Gerçekler, Zevkler ve Zamansal Kararlar):**
   - [`/var/memory/preferences.md`](../var/memory/preferences.md): Kullanıcının estetik/tasarım zevkleri, çalışma alışkanlıkları ve kalıcı tercihleri.
   - [`/var/memory/decisions/`](../var/memory/decisions/): Geçerlilik durumu (`Durum: Kabul Edildi | Yürürlükten Kalktı`, `Yerine Geçen: ADR-XXXX`) izlenen zamansal mimari kararlar ve [`/usr/share/radar/2026-SOTA-MATRISI.md`](../usr/share/radar/2026-SOTA-MATRISI.md).
4. **Prosedürel Bellek (*Procedural Memory* — Nasıl Yapılır ve Öz-İyileştirme):**
   - [`/var/memory/lessons.md`](../var/memory/lessons.md) ve [`/modules/*/SKILL.md`](../modules/): Çözülen her kök neden veya kullanıcı düzeltmesi prosedürel kurala dönüştürülür; böylece gelecekteki hiçbir ajan aynı hatayı tekrarlamaz.

---

## 2. Zorunlu Öz-Evrim Döngüsü (*Act → Reflect → Consolidate → Sync*)

- Çok adımlı işlerde `WORLD_STATE.md`, yeni bir hata/desen öğrenildiğinde `./linix learn`, kullanıcı bir estetik/mimari tercih belirttiğinde `preferences.md`, yeni bir teknoloji doğrulandığında `./linix radar` güncellenir.
- Yapısal değişikliklerden sonra `./linix switch` ile yeni nesil (`gen-NNNN`) mühürlenir ve `./linix sync` ile GitHub sistem yedeğine aktarılır.
