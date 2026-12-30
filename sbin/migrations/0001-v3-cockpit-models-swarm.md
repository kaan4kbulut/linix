# Göç `0001` — `v2.1 -> v3.0` (Omarchy TUI Kokpit, Canlı Model-Efor, Hesap/Kota Şelalesi, Swarm ve 15 Ajan Sürücüsü)

- **Tarih:** `2026-12-30`
- **Tetikleyici:** `./linix upgrade` şema uyumluluk kontrolü
- **Değişiklik Özeti:**
  1. Çekirdek Yasası 45 (`kernel/45-model-efor-kota-ve-suru.md`) anayasa listesine eklendi.
  2. `etc/models.toml` 5 kademeli akıl yürütme eforu (`minimal..xhigh`) ve `https://models.dev/api.json` canlı senkronuyla genişletildi.
  3. Sıfır-sır çoklu hesap/kota şelalesi (`etc/accounts.toml`), karatahta+worktree swarm topolojileri (`etc/swarm.toml`) ve tema profilleri (`etc/themes.toml`) eklendi.
  4. Desteklenen ajan sürücüleri 5'ten 15'e (`antigravity`, `claude`, `codex`, `opencode`, `gemini-cli`, `cursor`, `windsurf`, `cline`, `roo-code`, `github-copilot`, `zed`, `aider`, `goose`, `crush`, `generic-markdown`) çıkarıldı.
  5. Etkileşimli terminal çalışma ortamı (`./linix tui`) devreye alındı.
