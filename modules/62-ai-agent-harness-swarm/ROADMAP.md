# AI-62 Mühendislik Yol Haritası: Ajan Koşumları, MCP/ACP/A2A, Model-Efor Yönlendirme ve Swarm

Bu belge, tekil kodlama asistanlarından tam denetimli çok-ajanlı mühendislik takımlarına geçişi düzenleyen `L2` referans yol haritasıdır.

---

## 1. Denetimli Koşum ve Swarm Orkestrasyon Akışı

```mermaid
flowchart TD
    REQ["Kullanıcı Görevi"] --> IG["Niyet Kapısı & linix_recommend_model (Model + Efor + Kota Şelalesi)"]
    IG --> LOCK["Sözleşme & owned_paths Klasör Sahipliği Kilidi"]
    LOCK --> WT1["Worktree A (Rol 1 · workspace_only)"]
    LOCK --> WT2["Worktree B (Rol 2 · workspace_only)"]
    WT1 & WT2 --> HOOK["PreToolUse Bekçi + PostToolUse Derleyici/Test Sensörü"]
    HOOK --> BOARD["Paylaşımlı Karatahta (BOARD.md) & 3-Tekrar Salınım Kesici"]
    BOARD --> VER["Bağımsız Salt-Okunur Denetçi (AI-63 / SEC-70)"]
    VER --> MERGE["Kullanıcı Onaylı Temiz Teslim"]
```

---

## 2. Protokol, Yetki ve Efor Standartları

| Katman | Standart / Mekanizma | Mühendislik Kuralı |
| :--- | :--- | :--- |
| **Araç Köprüsü** | **MCP** (`2025-03-26` Stdio & Streamable HTTP) | Katı JSON Schema doğrulaması ve tembel (*lazy*) araç yükleme (`L0 <= 4K token`). |
| **İstemci-Ajan Köprüsü** | **ACP** (*Agent Client Protocol*) | Editör/orkestratör ile farklı CLI ajanların standart oturum ve izin zarfıyla konuşması. |
| **Ajan-Ajan Koordinasyonu** | **A2A** + `BOARD.md` Karatahta | Doğrusal sohbet kirliliği yerine tipli görev zarfı ve paylaşımlı karatahta kaydı. |
| **Fiziksel İzolasyon** | `git worktree` (`var/worktrees/`) | Aynı çalışma ağacında iki yazıcı ajanın çalışması kesinlikle yasaktır. |
| **Efor ve Kota Yönetimi** | 5 Kademe (`minimal..xhigh`) + Şelale | Kişisel sınır modeller otomasyondan korunur; `429`/`auto-denied` anında şelale devreye girer. |

---

## 3. Kaçınılması Gereken Anti-Desenler

1. **Tek Ağaçta Paralel Yazıcı Kaosu:** Worktree ayırmadan iki ajana aynı depoda dosya düzenletip birbirinin yamasını ezdirmek.
2. **Küresel Kanca Kirliliği:** Proje-özel dosya sınırı kancalarını kullanıcının küresel `$HOME` ayarlarına gömüp ilgisiz oturumları kırmak.
3. **Her Göreve `xhigh` Düşünme Bütçesi:** Basit dosya taramalarında maksimum efor yakarak hem gecikmeyi katlamak hem de aşırı-düşünme sapması yaratmak.
