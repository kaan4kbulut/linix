# Çekirdek Yasası 10 — Güvenlik, Sırlar ve İzolasyon Sınırları

1. **Mutlak Sıfır-Sır Kuralı:**
   - API anahtarları, OAuth/JWT tokenları, parolalar, SSH özel anahtarları, bulut kimlik bilgileri ve **özel ağ/Tailscale/LAN IP adresleri** asla sistem dosyalarına, modüllere, `etc/hosts/` profillerine veya Git geçmişine yazılmaz.
   - Ortam sırları yalnızca çalışma zamanında `.env` veya işletim sistemi anahtarlığından okunur; depoda yalnızca boş yer tutuculu `.env.example` bulunabilir.
   - **`.env` ve `.env.*` dosyaları ajan tarafından okunmaz ve içerikleri sohbet çıktısına veya loglara yazdırılmaz.**
2. **Zorunlu Senkron Öncesi Sır Taraması:**
   - GitHub'a gönderilecek her değişiklikten önce `gitleaks` taraması (`./linix check`) sıfır bulguyla geçmek zorundadır. Sır şüphesi varsa senkron anında durdurulur.
3. **En Az Yetki ve Kum Havuzu (*Least-Privilege Sandbox*):**
   - Güvenilmeyen veya yeni üretilen kod/testler mümkün olan en dar izolasyon sınırında (Linux'ta `bwrap --clearenv` / Landlock / rootless konteyner; Windows'ta çalışma dizini sınırlı alt süreç / Job Object / WSL2 veya QEMU) çalıştırılır.
   - Kök dizin dışına kontrolsüz yazma (`path traversal`), çalışan kullanıcı uygulamalarını zorla kapatma (`taskkill` / `kill -9`) ve yıkıcı sistem komutları yasaktır.
4. **İnsan Onay Kapıları (*HITL Gates*):**
   - [`/etc/gates.toml`](../etc/gates.toml) içinde tanımlanan yüksek etkili eylemler (yeni sistem paketi kurulumu, küresel `--global` profil bağlama, üretim ortamı dağıtımı, lisans değişikliği, geri alınamaz veritabanı/disk işlemi, herkese açık GitHub yazma işlemi) **kullanıcıdan açık onay alınmadan** yürütülmez.
