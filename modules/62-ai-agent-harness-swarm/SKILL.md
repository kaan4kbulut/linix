---
name: linix-62-ai-agent-harness-swarm
description: "MCP/ACP/A2A ajan koşumu, 3 kademeli yetki zarfı, Pre/PostToolUse kancaları, dinamik model+efor seçimi ve Karatahta+Worktree swarm uygulama kılavuzu."
---

# Operasyonel Beceri: Ajan Koşumu, Model/Efor Yönlendirme ve Swarm (AI-62)

## Adım 1: Niyet Kapısı ve Dinamik Model + Efor Seçimi

1. Görevi sınıflandır ve `linix_recommend_model` MCP aracıyla en uygun `(Model + Efor)` çiftini seç:
   - İzci / arama / biçim kontrolü -> `fast#low` veya `fast#minimal` (*aşırı-düşünme sapmasını önle*).
   - Standart modül / UI / API kodlama -> `workhorse#medium`.
   - Çok-modüllü sözleşme / derin araştırma / güvenlik incelemesi -> `frontier#high`.
   - Formal kanıt / yarış durumu / 2-strike salınım kurtarma -> `frontier#xhigh`.
2. Otomasyon görevlerinde (`mode="automation"`) korunan etkileşimli sınır modellere dokunmadan aktif kota şelalesini uygula.

## Adım 2: Proje-Özel Ekip, `owned_paths` ve 3 Kademeli Yetki Zarfı

1. Her ekip rolüne `team.toml` içinde açık `permission_mode` (`read_only` | `workspace_only` | `ask_first`) ata.
2. Yazma yetkili her rolün `owned_paths` klasör kalıplarını ayrık tanımla; kesişme olmadığından `./linix project audit <proje>` ile emin ol.
3. Çalışma zamanı kancalarını (`pre-tool-guard.py` ve `post-tool-sensor.py`) küresel `$HOME` yerine proje-içi `.ai/hooks.json` düzeyinde bağla.

## Adım 3: Karatahta + Git Worktree Swarm Yürütmesi

1. 2'den fazla bağımsız dosya alanında paralel üretim gerektiğinde önce arayüz sözleşmesini kilitle.
2. Her yazıcı rol için `var/worktrees/<swarm-id>/<rol>` altında izole dal aç (`.worktreeinclude` kurallarıyla).
3. İlerlemeyi doğrusal sohbet şişkinliği yerine `var/run/swarm/<swarm-id>/BOARD.md` karatahtasında izle ve birleştirme öncesi salt-okunur denetçi (`AI-63` / `SEC-70`) kapısından geçir.

## Doğrulama Komutları

```bash
./linix project audit <proje-adi>
git diff --check
```
