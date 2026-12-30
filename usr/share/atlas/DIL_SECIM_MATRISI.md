# `DIL_SECIM_MATRISI.md` — Yapay Zekâ Ajanları İçin Programlama Dili Seçim ve Çok-Dilli Sınır Matrisi

> **Tek Doğruluk Kaynağı:** `linix-computer` içindeki tüm ajanlar ve `00-core-orchestrator` (`CORE-00`), bir projede veya modülde dil seçerken bu matrisi esas alır.  
> **Temel İlke:** *Sınırlı Çok-Dillilik (Bounded Polyglotism)* — gereksiz çok-dillilik vergisinden (*polyglot tax*) kaçın, derleyiciyi/tip denetleyiciyi ajanın otomatik korkuluğu olarak kullan ve yalnızca ölçülebilir fiziksel/NFR sınırı aşıldığında ikinci dile geç.

---

## 1. Varsayılan 4 Çekirdek Dil Paleti (AI-Ajan Çağı)

Aksi kullanıcı tarafından açıkça istenmedikçe her yeni yazılım projesi aşağıdaki **4 çekirdek dilden** (ve ortak veri/yapılandırma katmanı olarak **SQL + TOML/Nix**) seçilir:

| Sıra | Dil | Birincil Görev Alanı | Ajanlar İçin Teknik Gerekçe | Zorunlu Statik Doğrulama Kapısı (Korkuluk) |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Rust** *(2024)* | Sistem programlama, çekirdek, CLI/TUI (`Ratatui`), yerel masaüstü (`GPUI`/`Slint`/`Tauri`), proxy, 60/120Hz netcode, yüksek performanslı ortak çekirdek | En sert derleme-zamanı bellek/yarış güvenliği; tek çekirdekle Python (`PyO3`), TS (`NAPI-RS`/Wasm) ve Mobil (`UniFFI`) besler. Dar görev (`<= 5 dosya`) ile yüksek kalite verir. | `cargo check` · `cargo clippy -- -D warnings` · `cargo test` |
| **2** | **TypeScript** *(strict)* | Web UI, etkileşimli paneller, Tauri/web ön yüzü, hızlı tam-yığın web ürünleri | En geniş UI/web eğitim verisi; ön yüz ve arka yüz arasında şema/tip paylaşımı halüsinasyonu keser. | `strict: true`, `noImplicitAny`, `any` yasağı · `tsc --noEmit` |
| **3** | **Go** | Standart backend API'ler, bulut/homelab servisleri, dağıtık ağ araçları, DevOps CLI'ları | LLM ilk-deneme doğruluğu en yüksek dillerden biri; düz sözdizimi, milisaniyelik derleme ve borrow-checker sürtünmesi olmadan yüksek üretim hızı. | `go vet ./...` · `go test -race ./...` |
| **4** | **Python** *(tipli)* | Yapay zekâ/ML (`PyTorch`), ajan evals, bilimsel/matematiksel hesap (`SymPy`/`SciPy`), `Build123d` CAD, `Blender bpy`, veri/otomasyon betikleri | AI, bilim ve kreatif araç ekosisteminin ana dili. **Asla çıplak/tipsiz yazılmaz.** | `uv` · `pyright --strict` (veya `mypy --strict`) · `ruff check` · `pytest` |

---

## 2. Özel Alan Dilleri (Yalnızca İlgili Alan Açıldığında Devreye Girer)

Bu diller genel amaçlı proje dili değildir; yalnızca ilgili uzmanlık alanı açıldığında otomatik seçilir:

| Özel Alan | Varsayılan Dil | Alternatif / Not | Kaçınılacak (`HOLD`) |
| :--- | :--- | :--- | :--- |
| **Veri Sorgulama & Analitik** | `SQL` (SQLite / Postgres / DuckDB / ClickHouse) | `Polars` (Python/Rust) | Veriyi RAM'e çekip uygulama döngüsünde birleştirmek |
| **Mobil Uygulama UI** | `Kotlin` (Android Compose) · `Swift` (iOS SwiftUI) | Ağır/kritik çekirdek için `Rust + UniFFI`; salt mobil iş mantığı paylaşımı için `Kotlin Multiplatform` | Native modüllerde kopyala-yapıştır çift mantık |
| **Oyun Motoru & GPU Shader** | Motorun yerel dili (`GDScript`/Godot, `Rust`/Bevy, `C#`/Unity, `C++`/UE5) + `WGSL` | `GLSL` / `HLSL` (motor gerektiriyorsa) | 60/120Hz oyun tick'inde GC tahsisi veya heap ayırma |
| **Silikon / FPGA / RTL** | `SystemVerilog` | `Chisel` / `SpinalHDL` | SVA/CDC kontrolsüz elle RTL |
| **Gömülü / Bare-Metal** | `Rust (no_std)` (`Embassy`) | Hedef desteklemiyorsa `Zig` veya `C` | Dinamik/GC'li runtime |
| **Altyapı & Yapılandırma** | `TOML` · `Nix` · `OpenTofu (HCL)` | İnce sarmalayıcı için `Bash` / `PowerShell` | Karmaşık iş mantığını uzun shell betiğine gömmek |

---

## 3. 3 Kapılı Deterministik Dil Karar Protokolü (`CORE-00`)

`00-core-orchestrator` herhangi bir projeye başlamadan önce bu 3 kapıyı sırayla işletir ve sonucu `project.toml` + ADR'ye kilitler:

1. **Kapı 1 — Tek Dil Testi (`nano` Kuralı):**
   - `nano` ölçekteki (tek cihaz, CLI, küçük masaüstü/servis) projede **tek çekirdek dil** işi çözüyorsa ikinci dil **yasaktır**.
   - 4 çekirdek dil + özel alan listesi dışındaki diller (ör. yeni projede Java, PHP, Ruby, Elixir, Scala, C++) yalnızca kullanıcı açıkça isterse veya mevcut zorunlu bir SDK gerektiriyorsa seçilir.
2. **Kapı 2 — Ölçülebilir Fiziksel/NFR Kanıtı ve Cerrahi Sıcak-Yol:**
   - İkinci dil yalnızca somut bir teknik zorunlulukla (Web UI ihtiyacı, AI ekosistem zorunluluğu, native mobil SDK veya ölçülmüş p99/GC/RAM duvarı) eklenir.
   - **Hype için Baştan Yazma (*RIIR*) Yasağı:** Çalışan bir servis sırf dil tercihiyle komple baştan yazılmaz; yalnızca profil/ölçümle kanıtlanan sıcak yol (*hot path*) cerrahi olarak Rust'a indirilir.
3. **Kapı 3 — Sınır, Köprü ve Hata Çeviri Sözleşmesi:**
   - İki dil konuşacaksa köprü teknolojisi ve hata/panic çeviri kuralı uygulama kodundan önce kilitlenir. **Hiçbir Rust/C++ `panic` veya ham istisna FFI sınırından geçip konak süreci düşüremez.**

---

## 4. Çok-Dilli Köprü ve Sınır Matrisi (FFI / Wasm / IPC)

| Köprü | Kullanım Senaryosu | Sınır Maliyeti | Güvenlik / İzolasyon | Zorunlu Kural |
| :--- | :--- | :--- | :--- | :--- |
| **`PyO3`** | Python içindeki CPU/veri darboğazını Rust'a indirme | ~40–70 ns (GIL dikkat) | Düşük (aynı süreç) | Tüm Rust hataları `PyResult`'a çevrilir; `unwrap()` yasak |
| **`NAPI-RS`** | Node.js / TypeScript içindeki ağır işi Rust'a verme | ~15–30 ns (ABI kararlı) | Düşük (aynı süreç) | Büyük veride `Buffer`/`TypedArray` sıfır-kopya kullanılır |
| **`UniFFI`** | Tek Rust çekirdeğini Swift + Kotlin + Python'a açma | Orta (C-ABI) | Orta (panic → exception) | Ortak kripto/DSP/offline çekirdeklerde varsayılan köprü |
| **`Wasm Component Model + WIT`** | Eklenti sistemi, güvenilmeyen kullanıcı kodu, OS-bağımsız dağıtım | Orta–Yüksek (lifting/lowering) | **Çok yüksek (tam sandbox)** | Eklenti çökse bile ana uygulama etkilenmez; sıkı iç döngüde kullanma |
| **`Protobuf / gRPC / Zero-Copy IPC`** | Ayrı süreçler, istemci-sunucu, mikroservis sınırı | Ağ / IPC gecikmesi | **Tam süreç izolasyonu** | Önce `.proto` / OpenAPI / sabit ikili şema kilitlenir |
| **`C-ABI / MMIO`** | Donanım (SystemVerilog) ↔ Gömülü (Zig/Rust/C) | En düşük | Donanım düzeyi | `#[repr(C)]`, açık hizalama/padding ve derleme-zamanı boyut doğrulaması |
