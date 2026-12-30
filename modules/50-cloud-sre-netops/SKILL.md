---
name: linix-50-cloud-sre-netops
description: "BGP/Anycast/Tailscale sıfır-güven ağ, Firecracker/Docker/K8s+Cilium kurulumu, OpenTofu/ArgoCD GitOps, OpenTelemetry SLO, age sır yönetimi ve restic 3-2-1 DR uygulama prosedürü."
---

# `INF-50` Operasyonel Beceri Kılavuzu — Bulut Altyapı, Ağ ve SRE (`L1`)

## 1. Ölçek ve Güvenilirlik Profiline Göre Altyapı Seçim Matrisi

| Ölçek Sınıfı | Orkestrasyon & Çalışma Zamanı | Ağ ve Güvenlik Düzlemi | Yedekleme ve Kurtarma Hedefi |
| :--- | :--- | :--- | :--- |
| **Nano / Homelab Mesh (1–8 Düğüm)** | `systemd` + `Docker Compose` (`containerd`) | `Tailscale` / `WireGuard` + `Traefik` (`TLS 1.3`) | `restic` 3-2-1 + `age` sır, `RTO < 5 dk` |
| **Growth / Üretim Kümesi** | `Kubernetes` + `ArgoCD` + `OpenTofu` | `Cilium` eBPF + `Envoy` + iş yükü `mTLS` | Çoklu-AZ replikasyon + WORM yedek, `RTO < 60 sn` |
| **Hyperscale / Çok Bölgeli Omurga** | Çok Bölgeli `K8s` + `Nix` değişmez imajlar | `BGP Anycast` + `RPKI` + `DNSSEC` + `HTTP/3` | Multi-Region Active-Active, `RPO ≈ 0`, `RTO < 30 sn` |
| **Çok Kiracılı İzole Kod / Uç** | `Firecracker` mikro-VM + Wasm Edge Runtime | Çekirdek seviyesi TAP + varsayılan-reddet eBPF | Durumsuz anlık önyükleme (`< 125 ms`) |

## 2. Adım Adım Deterministik Uygulama Protokolü

### Adım 1: İnternet Omurgası, DNSSEC ve Sıfır-Güven Mesh Sertleştirmesi
1. Dış uç noktalarda çift-yığın `IPv6` + `IPv4`, `DNSSEC` imzalı bölge kayıtları, `CAA` sertifika yetki kısıtı ve BGP anonsu yapılan otonom sistemlerde `RPKI ROA` doğrulaması uygula.
2. Kamu internetine yalnızca kenar vekilin (`Envoy` veya `Traefik`) `443/TCP` (`TLS 1.3`) ve `443/UDP` (`HTTP/3 QUIC`) portlarını aç.
3. `SSH`, Kubernetes API, gözlemlenebilirlik panoları ve veritabanı portlarını genel ağa tamamen kapat; bu uçlara erişimi yalnızca `Tailscale` / `WireGuard` CGNAT-aşan şifreli mesh ve kimlik tabanlı ACL kurallarıyla sınırla.
4. Küme içi doğu-batı (*east-west*) servis iletişiminde varsayılan-reddet (*default-deny*) `CiliumNetworkPolicy` ve otomatik sertifika rotasyonlu `mTLS` zorunlu kıl.

### Adım 2: Bildirimsel IaC (`OpenTofu` / `Nix`) ve Konteyner İzolasyonu
1. Tüm bulut kaynaklarını, DNS kayıtlarını ve depolama kovalarını `OpenTofu` modülleriyle kodla; durum dosyasını (*state*) şifreli ve kilitli uzak arka uçta sakla. Canlı ortamda `apply` çalıştırmadan önce `tofu plan` farkını üretip `etc/gates.toml` insan onay kapısını işlet.
2. Üretime giren her konteyner ve pod tanımında şu 5 sertleştirmeyi zorla:
   - Değişmez `image@sha256:<digest>` sabitlemesi (`:latest` etiketi kesinlikle yasaktır).
   - `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false` ve tüm Linux yeteneklerinin düşürülmesi (`drop: ["ALL"]`).
   - Açık `cgroups v2` bellek/CPU bütçesi, `/healthz` + `/readyz` sondaları ve `PodDisruptionBudget`.

### Adım 3: `OpenTelemetry` Gözlemlenebilirlik ve SLO Hata Bütçesi
1. Tüm servislerden `OTLP` protokolüyle dağıtık iz (*trace*), metrik ve yapılandırılmış JSON günlük topla; her günlük kaydına `trace_id` ve dağıtım sürümünü ekle.
2. Ham CPU/bellek eşikleri yerine kullanıcı deneyimini ölçen **SLI/SLO** (`kullanılabilirlik`, `p99 gecikme`) ve çok-pencereli hata bütçesi yakma hızı (*burn-rate*) alarmları kur (`Prometheus` + `Grafana` + `Loki`/`Tempo`/`ClickHouse`).

### Adım 4: `age` Sır Yönetimi, `restic` 3-2-1 Silinemez Yedekleme ve `RTO < 30 sn` DR
1. Sırları kod deposunda yalnızca `age` (veya `SOPS + age`) ile şifrelenmiş biçimde tut; çalışma anında kalıcı diske yazmadan bellek içi `tmpfs` üzerinden enjekte et.
2. **`restic` 3-2-1 Silinemez Yedekleme** zincirini kur:
   - `3` ayrı veri kopyası, `2` farklı depolama teknolojisi (yerel NVMe/NAS + bulut nesne deposu), `1` coğrafi uzak ve **Object-Lock (WORM)** kilitli silinemez kasa.
   - Zamanlanmış görevle `restic backup`, saklama politikası (`forget --prune`), kriptografik doğrulama (`restic check --read-data-subset=10%`) ve izole sanal alanda otomatik **geri yükleme tatbikatı** çalıştır.
3. Çok bölgeli aktif-aktif kurguda aktif sağlık yoklamasıyla arızalı bölgeyi `< 30 sn` içinde trafikten düşüren otomatik yük devretme (*failover*) tanımla.

## 3. Hata Ayıklama ve Olay Müdahale Protokolü
- **SLO Hata Bütçesi Hızlı Yanması:** İlk adımda dağıtımı geri al (`ArgoCD` / atomik imaj rollback); kök neden analizini sistem kararlılığa döndükten sonra `Tempo` izlerinden yürüt.
- **Yapılandırma Sapması (*Config Drift*):** Sunucuya elle müdahale etme; sapmayı Git üzerindeki `OpenTofu`/`ArgoCD` tanımına taşıyıp uzlaştırma döngüsüyle düzelt.
- **Ağ / CGNAT Kesintisi:** `WireGuard`/`Tailscale` doğrudan UDP delme durumunu (`direct` vs `DERP relay`), MTU (`1280-1420 B`) değerini ve `Cilium` eBPF düşürülen paket akışlarını kontrol et.

### Referans Sertleştirilmiş Konteyner Güvenlik Bağlamı (Kubernetes / Pod)
```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 65532
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  seccompProfile:
    type: RuntimeDefault
  capabilities:
    drop: ["ALL"]
```

## 4. Deterministik Doğrulama Komutları
```powershell
# 1. OpenTofu biçimlendirme ve şema doğrulaması (dizinde .tf dosyası varsa)
if (Get-ChildItem -Filter *.tf -ErrorAction SilentlyContinue) {
  tofu fmt -check ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  tofu init -backend=false ; tofu validate ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 2. Docker Compose bildirimsel şema doğrulaması (compose.yaml varsa)
if (Test-Path "compose.yaml") {
  docker compose -f compose.yaml config -q ; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 3. Sıfır-toleranslı sır, anahtar ve jeton sızıntısı taraması
gitleaks detect --no-git -v
```

## 5. Teslim Öncesi Kalite Kontrol Listesi
- [ ] Altyapıdaki her kaynak `%100` bildirimsel (`OpenTofu`/`Nix`/`Compose`/`K8s`) ve elle SSH yaması sıfır mı?
- [ ] `gitleaks` taraması `0` bulgu verdi ve tüm sırlar `age` şifrelemesiyle korundu mu?
- [ ] Konteyner imajları SHA256 özetiyle sabitlenmiş, `non-root` ve `cgroups v2` limitli mi?
- [ ] `restic` 3-2-1 yedeği WORM/Object-Lock korumalı kasaya yazılıyor ve temiz ortama geri yükleme testi geçti mi?
- [ ] Birincil düğüm veya bölge kapatıldığında otomatik sağlık geçişi `RTO < 30 sn` hedefini sağlıyor mu?
