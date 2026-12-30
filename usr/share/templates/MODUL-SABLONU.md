# Yeni Modül Oluşturma Şablonu (`/modules/<XX-alan-adi>/`)

`linix-computer` sistemine yeni bir mühendislik disiplini eklemek için `modules/<XX-alan-adi>/` klasörü açıp aşağıdaki 4 dosyayı oluşturun ve modül kimliğini `system.toml` (veya ilgili `etc/presets/*.toml`) içine ekleyin:

## 1. `module.toml`
```toml
[module]
id = "90-ornek-modul"
code = "EXT-90"
title = "Ornek Muhendislik Modulu"
tier = "workhorse"
read_only = false
max_turns = 25
summary = "Tek satirda bu modulun kapsadigi muhendislik alani."

[dependencies]
modules = ["00-core-orchestrator", "01-research-radar"]
mcp = ["context7"]
toolchains = ["core_base"]

[gates]
verification_commands = [
  "echo dogrulama-komutu",
]
required_artifacts = [
  "Arayuz sozlesmesi",
  "Otomatik birim ve entegrasyon testi",
]
```

## 2. `AGENT.md`
YAML frontmatter (`name`, `description`, `tier`, `maxTurns`, `tools`) + Uzman Kimliği, Kırmızı Çizgiler ve Teslim Kriterleri.

## 3. `SKILL.md`
YAML frontmatter (`name`, `description`) + Adım adım operasyonel çalışma prosedürü (`L1` aşamalı bağlam).

## 4. `ROADMAP.md`
İnsan ve yapay zekâ için uçtan uca yaşam döngüsü, Mermaid mimari diyagramı, Açık Kaynak vs Endüstri Standardı tablosu, sayısal bütçeler ve Definition-of-Done kalite kapıları (`L2` derin bilgi katmanı).
