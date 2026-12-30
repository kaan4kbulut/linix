# `/harnesses/` — 15 Çoklu Yapay Zekâ Araç, TUI ve IDE Sürücüsü

Linux çekirdeğindeki `drivers/` katmanı gibi, bu klasördeki 15 sürücü tanımı `linix-computer` tek doğruluk kaynağını piyasadaki tüm başlıca yapay zekâ kodlama ajanlarının, TUI terminallerinin ve IDE'lerin beklediği yerel dosya biçimine derler:

| Sürücü | Hedef Araçlar | Üretilen Nesil Paketi (`var/generations/gen-NNNN/harnesses/<ad>/`) |
| :--- | :--- | :--- |
| [`antigravity.toml`](./antigravity.toml) | Google Antigravity App, IDE & `agy` CLI | `GEMINI.md`, `plugin/plugin.json`, `plugin/agents/*.md`, `plugin/mcp_config.json`, `skills/*/SKILL.md` |
| [`claude.toml`](./claude.toml) | Claude Code CLI & Claude Desktop | `CLAUDE.md`, `agents/*.md` (`opus`/`sonnet`/`haiku` + efor notlu), `skills/*/SKILL.md`, `mcpServers.json` |
| [`codex.toml`](./codex.toml) | OpenAI Codex CLI & ChatGPT Desktop | `AGENTS.md`, `config.toml` (`model_reasoning_effort` + `[mcp_servers.*]`), `skills/*/SKILL.md`, `chatgpt-*.txt` |
| [`opencode.toml`](./opencode.toml) | OpenCode TUI, Desktop & Oh-My-OpenAgent | `AGENTS.md`, `agents/*.md` (`mode: subagent` + `#effort`), `opencode.json` |
| [`gemini-cli.toml`](./gemini-cli.toml) | Google Gemini CLI (`gemini`) | `GEMINI.md`, `settings.json` (`mcpServers`) |
| [`cursor.toml`](./cursor.toml) | Cursor AI IDE | `rules/linix-kernel.mdc` (`alwaysApply: true`), `mcp.json` |
| [`windsurf.toml`](./windsurf.toml) | Windsurf Cascade IDE | `.windsurfrules`, `mcp_config.json` |
| [`cline.toml`](./cline.toml) | Cline VS Code Otonom Ajanı | `.clinerules/00-linix-kernel.md`, `cline_mcp_settings.json` |
| [`roo-code.toml`](./roo-code.toml) | Roo Code Çok-Modlu Ajan | `.roo/rules/00-linix-kernel.md`, `.roo/mcp.json`, `.roomodes` (5 çekirdek uzman modu) |
| [`github-copilot.toml`](./github-copilot.toml) | GitHub Copilot & VS Code Agent Mode | `copilot-instructions.md`, `vscode-mcp.json`, `agents/*.agent.md` |
| [`zed.toml`](./zed.toml) | Zed Editor AI & ACP | `.rules`, `zed-context-servers.json` |
| [`aider.toml`](./aider.toml) | Aider Terminal Pair Programmer | `CONVENTIONS.md`, `.aider.conf.yml` |
| [`goose.toml`](./goose.toml) | Block Goose Otonom Ajan | `.goosehints`, `goose-mcp.yaml` |
| [`crush.toml`](./crush.toml) | Charmbracelet Crush TUI Ajanı | `CRUSH.md`, `.crush.json` (`mcp`) |
| [`generic-markdown.toml`](./generic-markdown.toml) | Herhangi bir yerel/web LLM, Ollama, OpenClaw | `SYSTEM_BUNDLE.md` (10 çekirdek yasası + 27 modül indeksi), `.cursorrules` |

> **Önemli:** Varsayılan `self_contained` modunda bu 15 derlenmiş paket yalnızca `var/generations/` altında üretilir. Cihaz genelinde kurulu ajanlara Sıfır-Çöp `$HOME` kuralıyla bağlamak için `./linix switch -Global` (Windows) / `./linix switch --global` (Linux), belirli bir projeye özel modüler `.ai/` Stüdyo Çekirdeği derlemek için `./linix project build <proje-id>` kullanılır.
