# ADR-0002 — `v3.1` FHS Sıfır-Dağınıklık Ağacı, 27-Modül AI Bölünmesi, `linix-mcp` ve Yaklaşım C Proje Fabrikası

- **Tarih:** `2026-12-30`
- **Durum:** `Kabul Edildi`
- **Yerine Geçen:** Yok (`ADR-0001` üstüne genişletme)

## Bağlam
1. Yapay zekâ mühendisliğinin tüm alt dalları tek bir `60-ai-ml-harness` modülüne sıkıştığı için bağlam/RAG/CodeGraph, ajan koşumu/swarm ve evals/korkuluk uzmanlıkları ayrışmıyordu.
2. Yüzeysel konsol menüsü (`tui`), dosya-sayısı tabanlı sözde kota sayacı ve statik model listesi gerçek mühendislik derinliği sağlamıyordu.
3. Projeler ve ajan ekip yapılandırmalarının dağınıklık yaratmadan hem merkezi bir ağaçtan takip edilmesi hem de proje içinde taşınabilir olması gerekiyordu.

## Karar
1. **9. Çekirdek Yasası (`kernel/05`):** Kök ve FHS dizinlerinde sahipsiz dosyaları reddeden Anti-Sprawl kapısı ve Sıfır Çöp `$HOME` kuralı getirildi; yüzeysel `tui` ve `etc/themes.toml` kaldırılıp `etc/dotfiles/` şablonlarına geçildi.
2. **27 Modüllü Ağaç (`60..67`):** Yapay Zekâ bloğu 4 çekirdek AI modülü (`60` Eğitim/Çıkarım, `61` Bağlam/RAG/CodeGraph/Bellek, `62` Koşum/MCP-ACP-A2A/Swarm, `63` Evals/OTel/Korkuluklar) ve 4 çok-kipli modül (`64..67`) olarak ayrıldı.
3. **Sıfır-Bağımlılıklı `sbin/linix-mcp.py`:** `models.dev` + `SWE-bench` + `Aider` kıyaslamalarını, gerçek yerel JSONL/SQLite token tüketimini ve yapısal kod haritasını tüm bağlı ajanlara canlı sunan Python standart kütüphaneli stdio MCP sunucusu kuruldu.
4. **Yaklaşım C Proje Stüdyo Fabrikası:** Üst-kaynak ve takip `/projects/<kategori>/<proje>/` ağacında tutulurken, dış projeye derleme tekil `<proje>/.ai/` Stüdyo Çekirdeği üzerinden ve hibrit denetimli fullstack + rutin bakım otomasyonuyla yürütülür.
