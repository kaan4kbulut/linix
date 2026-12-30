# Çekirdek Yasası 05 — Dizin Tertibi, FHS Hiyerarşisi ve Sıfır-Dağınıklık Yasası

1. **Tek FHS Adresi Zorunluluğu (*Deterministic Home*):**
   - `linix-computer` içindeki ve bağlı projelerdeki her dosya, araştırma, mimari karar, kanca, beceri kilidi, geçici iş ağacı (`worktree`) ve proje stüdyosu yalnızca **tek bir yetkili FHS dizininde** yaşar.
   - Kök dizine veya modül/proje köklerine sınıflandırılmamış geçici betik (`*.tmp`, `test2.py`, `notlar.md`), rastgele ekran görüntüsü veya sahipsiz klasör bırakmak **`[P0]` tertip ihlalidir** ve `./linix check` (Anti-Sprawl kapısı) tarafından reddedilir.
2. **Hiyerarşik Proje Ağacı (`/projects/<kategori>/<proje-adi>/`):**
   - Projeler düz bir yığın halinde tutulmaz; Linux çekirdeği alt sistemleri gibi alanlarına göre (`/projects/systems/`, `/projects/games-and-netcode/`, `/projects/apps-and-media/`, `/projects/hardware-and-iot/`, `/projects/research-labs/`) kategorik bir ağaç altında yapılandırılır.
   - Dışarıdaki canlı proje deposuna yansıtılan tüm ajan, beceri, MCP, kota, kanca ve otomasyon yapılandırmaları çok sayıda dağınık gizli klasör yerine tek bir düzenli **`<proje>/.ai/` Stüdyo Çekirdeği** altında toplanır.
3. **Sıfır Çöp Klasör Kuralı (*Zero Stray `$HOME` Directories*):**
   - Küresel bağlama (`./linix switch -Global`) çalıştığında kullanıcının `$HOME` dizinine **yalnızca o makinede gerçekten kurulu olan** araçların yapılandırmaları bağlanır; kurulu olmayan hiçbir IDE veya CLI aracı için boş gizli klasör oluşturulmaz.
4. **İzole Geçici Çalışma Alanları (`var/worktrees/` ve `var/run/`):**
   - Paralel sürü (`swarm`) ve denetimli görev otomasyonlarının açtığı tüm `git worktree` dalları masaüstüne veya üst klasörlere saçılmaz; yalnızca `.gitignore` korumalı `var/worktrees/<proje-veya-suru>/<rol>` altında açılır ve iş bitiminde temizlenir.
