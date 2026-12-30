# `/boot/FIRST_BOOT.md` — Yeni Cihaz ve Yeni Yapay Zekâ Kurulum Protokolü

Bu protokol; `Linix-Computer` yeni bir bilgisayara, sunucuya veya mobil cihaza klonlandığında ya da yeni bir yapay zekâ aracına ilk kez bağlandığında ajanın sistemi **adım adım, güvenli ve kullanıcı onaylı** olarak nasıl hazırlayacağını tanımlar.

---

## Adım 1 — Salt-Okunur Cihaz ve Araç Keşfi (`Doctor Probe`)

Hiçbir şey kurmadan ve hiçbir dış dosyayı değiştirmeden mevcut ortamı tara:
1. `sbin/linixctl.ps1 doctor` (Windows) veya `sbin/linixctl.sh doctor` (Linux/macOS/Termux) komutunu çalıştır.
2. Şu dört envanteri raporla:
   - **Donanım & OS:** İşletim sistemi, mimari (`x86_64` / `arm64`), çekirdek/RAM kapasitesi, GPU/VRAM varlığı.
   - **Yapay Zekâ Koşumları:** Kurulu masaüstü/CLI ajanları (`agy`/Antigravity, `claude`, `codex`, `opencode`, `ollama`).
   - **Temel Senkron Araçları:** `git`, `gh` (GitHub oturum durumu), `gitleaks`.
   - **Modül Araç Zincirleri:** Aktif `system.toml` modüllerinin ihtiyaç duyduğu derleyici ve araçlardan hangileri hazır, hangileri eksik.

## Adım 2 — Cihaz Profilinin Kaydedilmesi (`/etc/hosts/`)

1. Eğer bu cihaz için [`/etc/hosts/`](../etc/hosts/) altında henüz bir profil yoksa [`/etc/hosts/_host-template.toml`](../etc/hosts/_host-template.toml) şablonunu temel alarak yeni bir `<cihaz-kimligi>.toml` öner.
2. **Güvenlik Kırmızı Çizgisi:** Cihaz profiline **asla** özel IP adresi, MAC adresi, parola, token veya kullanıcıya özel gizli anahtar yazma; yalnızca soyut rol, işletim sistemi sınıfı, donanım yetenekleri (`has_nvidia_gpu = true`, `vram_gb = 12`) ve desteklenen araç zincirlerini yaz.

## Adım 3 — Bağlama Modu Seçimi (Kullanıcıya Sor)

Kullanıcıya iki çalışma modundan hangisini istediğini açıkça sor:
1. **Kendi İçinde Kapalı Çalışma Alanı Modu *(Varsayılan — Önerilen)*:**
   - Tüm kurallar, ajanlar, nesiller ve hafıza yalnızca `Linix-Computer/` klasörü içinde yaşar; sistemdeki mevcut `~/.claude`, `~/.gemini`, `~/.codex` ayarlarına dokunulmaz.
   - Komut: `./linix build` ardından `./linix switch`
2. **Cihaz Geneli Küresel Aktivasyon Modu (`--global`):**
   - Bu cihazdaki masaüstü/CLI yapay zekâ araçlarının tamamı `Linix-Computer/var/generations/current/` nesline bağlanır (mevcut ayarlar önce `var/backups/` altına otomatik yedeklenir).
   - Komut: `./linix switch -Global` (Windows) / `./linix switch --global` (Linux)

## Adım 4 — İsteğe Bağlı Eksik Araç Kurulumu (Onay Zorunlu)

- Eksik bir derleyici, paket yöneticisi (`mise`, `uv`, `rustup`) veya güvenlik aracı (`gitleaks`) varsa **kullanıcıdan açık onay almadan hiçbir paket kurma**.
- Kullanıcı onayladığında [`/ext/toolchains/registry.toml`](../ext/toolchains/registry.toml) içindeki resmi paket komutlarını kullan.

## Adım 5 — Özel GitHub Yedeği ve Doğrulama

1. Eğer kullanıcı bu depoyu doğrudan şablon adresinden klonladıysa ve kendi gelişen sistemini yedeklemek istiyorsa, onayını alarak kendi hesabında özel (`Private`) bir GitHub deposuna bağlamayı öner (`gh repo create linix-computer --private --source=. --remote=origin --push`).
2. `./linix check` çalıştırarak şema, kilit dosyası ve `gitleaks` denetiminin sıfır hatayla geçtiğini kanıtla.
3. [`/var/state/WORLD_STATE.md`](../var/state/WORLD_STATE.md) içindeki güncel durumu kullanıcıya özetle: *"Sistem başarıyla hazırlandı ve doğrulandı."*
