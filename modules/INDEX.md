# `/modules/INDEX.md` — Yüklenebilir Bilgisayar ve Yapay Zekâ Modülleri Kataloğu (`L0` İndeks — 27 Modül)

> **Aşamalı Bağlam (Progressive Disclosure) Kuralı:**
> Yapay zekâ ajanı önyükleme sırasında tüm modülleri belleğe yığmaz; önce yalnızca bu `L0` indeks tablosuna bakar ve görevin gerektirdiği modüllerin `SKILL.md` (`L1`) ile gerektiğinde `ROADMAP.md` (`L2`) dosyalarını yükler.

| Modül ID | Kod | Katman | Yetki | Kapsadığı Ana ve Alt Dallar |
| :--- | :--- | :--- | :--- | :--- |
| [`00-core-orchestrator`](./00-core-orchestrator/SKILL.md) | `CORE-00` | `frontier` | Salt-okunur | Sistem mimarisi, ölçek seçimi, sözleşme kilitleme, ADR ve paralel DAG orkestrasyonu |
| [`01-research-radar`](./01-research-radar/SKILL.md) | `CORE-01` | `frontier` | Salt-okunur | 5-eksenli derin araştırma (`context7`/`exa`/`arxiv`/`fetch`), kör nokta avı ve Teknoloji Radarı |
| [`10-hw-silicon-rtl`](./10-hw-silicon-rtl/SKILL.md) | `HW-10` | `frontier` | Düzenle | Silikon, VLSI, RISC-V, SystemVerilog/Chisel, OpenROAD/Yosys/Verilator, Formal SVA, Açık PDK |
| [`11-hw-embedded-ecad`](./11-hw-embedded-ecad/SKILL.md) | `HW-11` | `workhorse` | Düzenle | Yüksek hızlı PCB (KiCad 9), SI/PI, Ngspice, `#![no_std]` Embassy Rust, UEFI/Coreboot |
| [`12-mcad-fea-robotics`](./12-mcad-fea-robotics/SKILL.md) | `HW-12` | `workhorse` | Düzenle | Parametrik 3B CAD (`Build123d`), Blender `bpy`, OpenSCAD, CalculiX/Gmsh FEA, MuJoCo |
| [`13-iot-physical-edge`](./13-iot-physical-edge/SKILL.md) | `HW-13` | `workhorse` | Düzenle | Akıllı ev IoT (`Home Assistant`, `MQTT`, `Matter`, `ESPHome`, `Frigate`), CAN/Modbus, Sigrok/SDR |
| [`20-os-kernel-baremetal`](./20-os-kernel-baremetal/SKILL.md) | `OS-20` | `frontier` | Düzenle | OS çekirdeği, Boot/HAL, sayfalama/bellek, EEVDF zamanlayıcı, VFS/CoW, eBPF ve QEMU testi |
| [`21-sys-platform-native`](./21-sys-platform-native/SKILL.md) | `SYS-21` | `workhorse` | Düzenle | Rust 2024, C/C++/Zig, Linux (`bwrap`/Landlock/io_uring), Win11 (`windows-rs`) ve dotfiles |
| [`30-dist-software-data`](./30-dist-software-data/SKILL.md) | `SW-30` | `workhorse` | Düzenle | Modüler monolit, mikroservis, Local-First/CRDT, SQLite/Postgres/ClickHouse/Kafka, `iroh`, `TLA+`/DST |
| [`31-client-ui-craft`](./31-client-ui-craft/SKILL.md) | `SW-31` | `workhorse` | Düzenle | `DESIGN.md` anti-slop arayüz zanaatı, GPUI/Slint/Tauri v2/React 19, a11y ve 120Hz kare bütçesi |
| [`32-media-mobile-field`](./32-media-mobile-field/SKILL.md) | `SW-32` | `workhorse` | Düzenle | Android (`android` CLI/ADB/Compose/Termux), WebRTC/LiveKit SFU, FFmpeg ve `cpal`/RNNoise DSP |
| [`40-game-engine-netcode`](./40-game-engine-netcode/SKILL.md) | `GM-40` | `frontier` | Düzenle | Veri odaklı ECS, Godot/Unreal/Unity/Bevy, Vulkan/WGSL, Jolt fizik ve 60/120Hz Rollback Netcode |
| [`50-cloud-sre-netops`](./50-cloud-sre-netops/SKILL.md) | `INF-50` | `workhorse` | Düzenle | BGP/Anycast/Tailscale, Firecracker/Docker/K8s/Cilium, OpenTofu, OTel, `age` ve `restic` 3-2-1 |
| [`60-ai-foundation-training-inference`](./60-ai-foundation-training-inference/SKILL.md) | `AI-60` | `frontier` | Düzenle | Veri/MinHash, MoE/SSM, PyTorch/Triton 4D+ eğitim, LoRA/GRPO/RLVR hizalama, `vLLM`/`SGLang`/`llama.cpp` |
| [`61-ai-context-rag-memory`](./61-ai-context-rag-memory/SKILL.md) | `AI-61` | `workhorse` | Düzenle | Bağlam mühendisliği, önek önbelleği, otomatik sıkıştırma, `sqlite-vec`+FTS5 RAG, AST CodeGraph, Bellek |
| [`62-ai-agent-harness-swarm`](./62-ai-agent-harness-swarm/SKILL.md) | `AI-62` | `frontier` | Düzenle | Niyet kapısı, `MCP+ACP+A2A` protokolleri, kancalar, dinamik model+efor yönlendirme ve Worktree Swarm |
| [`63-ai-evals-obs-guardrails`](./63-ai-evals-obs-guardrails/SKILL.md) | `AI-63` | `frontier` | Salt-okunur | `promptfoo` birim/yörünge evals, OTel GenAI izleme, prompt-injection/MCP zehirlenme kalkanı ve `skills-lock` |
| [`64-creative-visual-design`](./64-creative-visual-design/SKILL.md) | `CR-64` | `workhorse` | Düzenle | Görsel tasarım, Figma/Penpot/Canva, Inkscape SVG, `ComfyUI`+`Flux` görsel/doku ve 10/10 Görsel Rubrik |
| [`65-voice-audio-music`](./65-voice-audio-music/SKILL.md) | `CR-65` | `workhorse` | Düzenle | Canlı sesli ajan (`gemini-live-1`/Duplex), `Faster-Whisper`, TTS/ses tasarımı, SFX ve `Strudel`/`lyria-4` müzik |
| [`66-video-motion-world`](./66-video-motion-world/SKILL.md) | `CR-66` | `workhorse` | Düzenle | Programatik video (`Remotion`), teknik animasyon (`Manim`), üretken video/`genie-4` dünya modelleri ve OBS |
| [`67-computer-browser-workspace`](./67-computer-browser-workspace/SKILL.md) | `CR-67` | `workhorse` | Düzenle | Otonom tarayıcı (`Playwright`/CDP), masaüstü GUI (`Windows UIA`/`Linux AT-SPI2`), Workspace ve proaktif takip |
| [`70-sec-verification-redblue`](./70-sec-verification-redblue/SKILL.md) | `SEC-70` | `frontier` | Salt-okunur | `[P0]` adversarial denetim, Formal/Miri/Kani/Fuzzing, SBOM/SLSA, Sysmon/YARA-X/Hayabusa, Mor Takım |
| [`71-re-binary-modding`](./71-re-binary-modding/SKILL.md) | `SEC-71` | `workhorse` | Düzenle | Yasal/etik PE/ELF/PDB analizi, GhidraMCP, x64dbg, Frida, ImHex ve BepInEx/UE4SS köprüleri |
| [`80-product-finops-gov`](./80-product-finops-gov/SKILL.md) | `GOV-80` | `frontier` | Salt-okunur | 0→1→N teknoloji şirketi, atomik WBS/DAG, SPDX lisans uyumluluk matrisi ve bulut/BOM/AI FinOps |
| [`81-science-math-analytics`](./81-science-math-analytics/SKILL.md) | `SCI-81` | `workhorse` | Düzenle | Sıfır kafadan hesap: `SymPy`/`SciPy`, `OR-Tools`/`Z3` çözücü, `Marimo`/`DuckDB`/`Polars`, GIS/akademik analiz |
| [`82-knowledge-publishing-edu`](./82-knowledge-publishing-edu/SKILL.md) | `PUB-82` | `workhorse` | Düzenle | İkinci Beyin (`Obsidian`), `MarkItDown`/`Pandoc`, `Typst`/`LaTeX` dizgi, `Starlight`/`Slidev` ve eğitim |
| [`83-quant-finance-legal`](./83-quant-finance-legal/SKILL.md) | `FIN-83` | `frontier` | Düzenle | Düz-metin muhasebe (`Beancount`), kantitatif finans/backtest, `Stripe`, uygulamalı kriptografi/ZKP, KVKK/GDPR |
