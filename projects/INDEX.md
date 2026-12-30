# `/projects/INDEX.md` — Hiyerarşik Proje Ağacı ve Modüler Stüdyo Kayıt Defteri

> **İlke (Yaklaşım C):** Tüm projeler burada Linux çekirdeği alt sistemleri gibi alanlarına göre alt alta düzenli bir ağaçta takip edilir. Canlı kod dışarıdaki kendi Git deposunda (`../<proje>`) yaşar; `./linix project audit <ad>` eksik araç/eklenti/MCP ve dosya sahipliği (`owned_paths`) denetimi yapar, `./linix project build <ad>` ise dış projeye tekil `<proje>/.ai/` Stüdyo Çekirdeğini derler.

```text
projects/
├── INDEX.md
├── _blueprint/                 # Yeni proje doğum DNA'sı (project.toml, team.toml, 01..04 belgeleri)
├── systems/                    # Çekirdek, CLI/TUI, derleyici ve sistem programlama projeleri dalı
├── games-and-netcode/          # Oyun motoru, 60/120Hz UDP/QUIC netcode ve simülasyon projeleri dalı
├── apps-and-media/             # Masaüstü, web, mobil ürün ve ses/video medya projeleri dalı
├── hardware-and-iot/           # PCB, gömülü firmware, 3B CAD/FEA ve akıllı ev projeleri dalı
└── research-labs/              # İzole Ar-Ge PoC ve kıyaslama projeleri dalı
```

## İlk Projeni Başlatma

```powershell
# 1. Kategorik ağaçta yeni proje sözleşmesini ve ekip rollerini oluştur:
.\linix.cmd project init apps-and-media ilk-projem ../ilk-projem

# 2. Dosya sahipliği ayrıklığını (owned_paths) denetle ve dış projeye .ai/ Stüdyo Çekirdeğini derle:
.\linix.cmd project audit ilk-projem
.\linix.cmd project build ilk-projem
```

| Kategori | Proje ID | Canlı Yol | Seçili Yığın | Ekip Rol Sayısı | Otomasyon & Kota Modu |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *(Şablon Hazır)* | [`_blueprint`](./_blueprint/project.toml) | `../<proje-id>` | Modüler (`27` disiplin içinden seçilir) | `3+` uzman | Denetimli Fullstack + Kişisel Kota Korumalı |
