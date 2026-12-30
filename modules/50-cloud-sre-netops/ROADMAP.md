# `INF-50` — İnternet Omurgası, Bulut Altyapı ve SRE Yol Haritası (`L2`)

Bu belge; küresel internet yönlendirme omurgasından (`BGP`, `RPKI`, `Anycast`, `IPv6`, `DNSSEC`) CGNAT arkasındaki şifreli örgü ağlara (`Tailscale`/`WireGuard`), çekirdek seviyesi izole çalışma zamanlarından (`Firecracker`, `cgroups v2`, `Cilium` eBPF) bildirimsel GitOps (`OpenTofu`, `Nix`, `ArgoCD`), `OpenTelemetry` gözlemlenebilirlik, `age` sır yönetimi ve `restic` 3-2-1 silinemez felaket kurtarma mimarisine kadar tam kapsamlı SRE referans el kitabıdır.

---

## 1. Uçtan Uca İnternet Omurgası, Bulut ve SRE Yaşam Döngüsü

### 1.1 Fiziksel Omurga, BGP Anycast ve Kriptografik DNS
- **Girdi:** Otonom sistem/ağ topolojisi, küresel kullanıcı dağılımı ve alan adı varlıkları.
- **Mekanizma:** Yedekli güç ve çoklu operatör bağlantılı (*multi-homed*) veri merkezi yerleşimi, IXP eşleşmesi, rota kaçırmayı önleyen `RPKI ROA` imzalı `BGP` anonsları, istemciyi en yakın sağlıklı POP noktasına çeken `Anycast IP`, çift-yığın `IPv6` ve `DNSSEC` + `CAA` doğrulama zinciri.
- **Çıktı:** Tekil veri merkezi veya fiber kesintisinde dahi ayakta kalan kenar yönlendirme katmanı.

### 1.2 Sıfır-Güven Şifreli Taşıma ve CGNAT-Aşan Mesh Ağ
- **Girdi:** Kamu internet trafiği, servisler arası doğu-batı iletişimi ve CGNAT arkasındaki homelab/saha düğümleri.
- **Mekanizma:** Dış kenarda `TLS 1.3` ve `HTTP/3 (QUIC)` sonlandırma (`Envoy` / `Traefik`), Wasm Edge önbellek/hız sınırlama; iç yönetim ve CGNAT arkasındaki makineler için sıfır açık portlu `WireGuard` / `Tailscale` kimlik tabanlı örgü ağ ve küme içinde SPIFFE iş yükü kimlikli `mTLS`.
- **Çıktı:** Dış dünyaya yalnızca `443` portu açık, yatay sızmaya kapalı sıfır-güven ağ düzlemi.

### 1.3 Donanım Sanallaştırma, Konteyner ve eBPF Veri Düzlemi
- **Girdi:** Çok kiracılı izole iş yükleri, durumsuz mikroservisler ve yüksek verimli veri katmanı.
- **Mekanizma:** Sert çekirdek izolasyonu gereken çok kiracılı işlerde `KVM` / `QEMU` ve `< 125 ms` sürede açılan `Firecracker` mikro-VM; konteyner iş yüklerinde Linux `namespaces` + `cgroups v2` üzerinde `containerd`, `Kubernetes` ve `iptables` darboğazını ortadan kaldıran `Cilium` eBPF L3-L7 ağ/güvenlik motoru.
- **Çıktı:** Kaynak sınırları ve çekirdek güvenlik profilleri kilitlenmiş çalışma zamanı.

### 1.4 Bildirimsel Altyapı (IaC), Tekrarlanabilir İmaj ve GitOps
- **Girdi:** Bulut, ağ, DNS, küme ve uygulama dağıtım tanımları.
- **Mekanizma:** Altyapı kaynaklarının `OpenTofu` ile modüler kodlanması, işletim sistemi ve konteyner bağımlılıklarının `Nix` veya SHA256 özetli değişmez (*immutable*) imajlarla üretilmesi ve tüm küme durumunun `ArgoCD` tarafından Git tek doğruluk kaynağından sürekli uzlaştırılması.
- **Çıktı:** `%0` yapılandırma sapmalı (*zero-drift*), dakikalar içinde sıfırdan kurulabilen sistem.

### 1.5 Birleşik `OpenTelemetry` Gözlemlenebilirlik ve SLO Mühendisliği
- **Girdi:** Dağıtık servis çağrıları, çekirdek/ağ metrikleri ve uygulama olay günlükleri.
- **Mekanizma:** Satıcı-bağımsız `OTLP` protokolüyle iz (`Tempo`), metrik (`Prometheus`) ve yapılandırılmış günlük (`Loki` / `ClickHouse`) toplama; ortak `trace_id` korelasyonu ve gürültülü donanım alarmları yerine çok-pencereli **SLO hata bütçesi yakma hızı (*burn-rate*)** uyarıları.
- **Çıktı:** Ortalama tespit (`MTTD`) ve kurtarma (`MTTR`) süresini saniyelere indiren telemetri düzlemi.

### 1.6 `age` Sır Yönetimi, `restic` 3-2-1 Silinemez Yedekleme ve Kaos DR
- **Girdi:** Kriptografik anahtarlar, kalıcı veritabanları ve çok bölgeli iş sürekliliği gereksinimi.
- **Mekanizma:** Sırların `age` + `SOPS` ile şifrelenip çalışma anında `tmpfs` üzerinden verilmesi; `restic` ile yerel + uzak **Object-Lock (WORM / silinemez)** kasaya 3-2-1 yedekleme, otomatik geri yükleme tatbikatı, Multi-Region Active-Active (`RPO ≈ 0`, `RTO < 30 sn`) yük devretme ve düzenli kaos deneyleri.
- **Çıktı:** Fidye yazılımına, operatör hatasına ve bölge kaybına dayanıklı üretim mimarisi.

---

## 2. Küresel Anycast Kenardan eBPF Kümeye ve 3-2-1 DR Kasasına Akış

```mermaid
flowchart LR
    CLIENT["İstemci (IPv6 / IPv4 + HTTP/3 QUIC)"] --> ANYCAST["BGP Anycast + RPKI + DNSSEC + Wasm CDN Kenarı"]
    ANYCAST --> PROXY["Envoy / Traefik Kenar Vekil (TLS 1.3, Hız Sınırı, Sağlık Geçişi)"]
    MESH["Tailscale / WireGuard Sıfır-Güven Mesh (CGNAT ve Yönetim Erişimi)"] --> CLUSTER
    PROXY --> CLUSTER["Kubernetes / containerd + Firecracker + Cilium eBPF (mTLS)"]
    GITOPS["OpenTofu + Nix + ArgoCD + age Şifreli Sırlar"] -->|"Bildirimsel Uzlaştırma"| CLUSTER
    CLUSTER --> OTEL["OpenTelemetry Collector -> Prometheus / Grafana / Loki / Tempo / ClickHouse"]
    CLUSTER --> DATA["Multi-Region Active-Active Veri Katmanı (RPO ~ 0, RTO < 30 sn)"]
    DATA --> BACKUP["restic 3-2-1 Şifreli Yedek (Yerel NVMe + Uzak Object-Lock WORM Kasa)"]
```

---

## 3. Açık Kaynak Şampiyonları vs Ticari Endüstri Standardı

| Alt Disiplin | Açık Kaynak Şampiyonu (`ADOPT`) | Ticari / Yönetilen Endüstri Standardı | Mühendislik Takas ve Seçim Kuralı |
| :--- | :--- | :--- | :--- |
| **BGP, DNS ve Kenar Vekil** | `FRRouting` / `BIRD`, `PowerDNS` / `CoreDNS`, `Envoy` / `Traefik` | Cloudflare Enterprise, AWS Route53 + CloudFront, Arista EOS | Hacimsel DDoS emilimi için Anycast kenar + kendi kontrolünde `Envoy`/`Traefik` yönlendirme en esnek hibrit yapıdır. |
| **Sıfır-Güven Mesh Ağ** | `WireGuard`, `Headscale` / `Tailscale` | Zscaler, Palo Alto Prisma, Cloudflare Zero Trust | CGNAT arkasındaki homelab, bulut VM ve saha cihazını sıfır açık portla tek kimlik düzleminde birleştirir. |
| **Sanallaştırma ve Mikro-VM** | `KVM` / `QEMU`, `Firecracker`, `Cloud Hypervisor` | VMware vSphere, AWS Nitro | Çok kiracılı kod yürütme ve sunucusuz iş yüklerinde `Firecracker` milisaniye önyükleme ve donanım sınırı sunar. |
| **Konteyner ve eBPF Ağ** | `containerd` + `Kubernetes` + `Cilium` (eBPF + Hubble) | AWS EKS, GCP GKE, Red Hat OpenShift | `Cilium` çekirdek içi eBPF ile yüksek verimli ağ, L7 görünürlük ve kimlik tabanlı güvenlik politikası sağlar. |
| **Bildirimsel IaC ve GitOps** | `OpenTofu`, `Nix` / NixOS, `ArgoCD` | Terraform Cloud, Pulumi Enterprise, Spacelift | `OpenTofu` açık kaynak IaC güvencesidir; `Nix` tekrarlanabilir derleme, `ArgoCD` sıfır-sapmalı küme sağlar. |
| **Gözlemlenebilirlik Yığını** | `OpenTelemetry` + `Prometheus` + `Grafana` + `Loki`/`Tempo`/`ClickHouse` | Datadog, Dynatrace, New Relic, Splunk | `OTel` satıcı bağımlılığını bitirir; yüksek hacimli günlük/iz analitiğinde `ClickHouse` maliyeti dramatik düşürür. |
| **Sır ve Silinemez Yedek** | `age` + `SOPS`, `OpenBao`, `restic` (S3 Object-Lock) | AWS KMS / Vault Enterprise, Veeam, Rubrik | `age` + `SOPS` Git dostu şifreleme sunar; `restic` tekilleştirilmiş, bütünlük kanıtlı ve WORM uyumlu yedek alır. |

---

## 4. Sayısal Bütçe İlkeleri ve Zorunlu Doğrulama Kapıları (Gate)

### 4.1 Sayısal SRE, Ağ ve Felaket Kurtarma Bütçeleri

| Metrik / Kısıt | Hedef Bütçe | Kırmızı Çizgi (`[P0]` Bloklayıcı) | Ölçüm Yöntemi |
| :--- | :--- | :--- | :--- |
| **Kurtarma Noktası Hedefi (`RPO`)** | `≈ 0 sn` (çok bölgeli konsensüs / sürekli WAL akışı) | `> 60 sn` onaylanmamış veri kaybı penceresi | Yazma sırasında birincil düğüm kesme tatbikatı |
| **Kurtarma Süresi Hedefi (`RTO`)** | `< 30 sn` (otomatik sağlık yoklamalı kenar geçişi) | `> 5 dk` veya manuel DNS/operatör müdahalesi | Bölge karartma (*blackhole*) yük devretme testi |
| **Servis Kullanılabilirlik SLO'su** | `%99.95` (`21.9 dk/ay`) – `%99.99` (`4.38 dk/ay`) | Tükenmiş hata bütçesine rağmen riskli dağıtım | `Prometheus` çok-pencereli *burn-rate* kaydı |
| **3-2-1 Yedek ve Geri Yükleme** | WORM Object-Lock aktif, `0` bozuk veri paketi | Geri yüklemesi test edilmemiş veya silinebilir yedek | Otomatik `restic check` + izole geri yükleme testi |
| **Altyapı Sapması (*Drift*)** | `%0` (Git bildirimi = Canlı sistem durumu) | SSH veya `kubectl edit` ile yapılmış izsiz yama | `tofu plan -detailed-exitcode` / `ArgoCD` durumu |
| **Sır ve Ağ Yüzeyi Hijyeni** | `gitleaks = 0`, yalnızca `443` genel port açık | Düz metin sır, süresi dolan TLS veya genel ağa açık `:22` | `gitleaks` + harici port/politika taraması |

### 4.2 Zorunlu Geçiş Kapıları (Gate Matrisi)

| Kapı Kodu | Tetikleyici Aşama | Zorunlu Kanıt / Doğrulama Komutu | Bloklama Kriteri (`[P0]`) |
| :--- | :--- | :--- | :--- |
| **`G1-IaCPlanHITL`** | Altyapı değişikliği | `tofu fmt -check`, `tofu validate`, `tofu plan` + insan onayı | Doğrulanmamış şema veya onaysız canlı üretim mutasyonu |
| **`G2-HardenedRuntime`** | İş yükü dağıtımı | Digest sabitleme, `non-root`, `cgroups v2` ve eBPF politikası | `:latest` imaj, `privileged` konteyner veya limitsiz bellek |
| **`G3-ZeroSecret`** | Her commit / paket | `gitleaks detect --no-git` ve `age` şifreleme kontrolü | Repoda tek bir açık anahtar, jeton, parola veya gerçek ağ adresi |
| **`G4-RestoreChaos`** | Sürüm / DR hazırlığı | İzole `restic restore` kanıtı + `< 30 sn` failover testi | Geri yüklenemeyen yedek veya manuel müdahale bekleyen geçiş |

---

## 5. SLO Hata Bütçesi ve Yakma Hızı (*Burn-Rate*) Matematiği

SRE operasyonlarında çağrı (*paging*) kararı ham CPU yüzdesine göre değil, aylık hata bütçesinin tükenme hızına göre verilir:

$$B_{\text{hata}} = 1 - \text{SLO}, \qquad \text{Yakma Hızı (Burn Rate)} = \frac{e_{\text{pencere}}}{B_{\text{hata}}}$$

- Örneğin $\text{SLO} = \%99.95$ için izin verilen hata bütçesi $B_{\text{hata}} = 0.0005$ (`30` günde `21.6 dakika` kesinti eşdeğeri) olur.
- `1 saatlik` ve `5 dakikalık` çift pencerede $\text{Yakma Hızı} \ge 14.4$ görülmesi, mevcut hata hızıyla tüm aylık bütçenin `50 saat` içinde sıfırlanacağını gösterir ve anında otomatik geri alma (*rollback*) + nöbetçi çağrısını tetikler.

---

## 6. Kaçınılması Gereken Anti-Desenler

1. **Kar Tanesi Sunucu (*Snowflake Server*):** *Belirti:* SSH ile elle kurulmuş, sahibi dışında kimsenin yeniden ayağa kaldıramadığı sunucu. *Çözüm:* Tüm durumu `OpenTofu`, `Nix`, `Compose`/`K8s` ve `ArgoCD` ile bildirimsel kıl.
2. **Geri Yüklemesi Denenmemiş "Schrödinger Yedeği":** *Belirti:* Yedek görevinin başarılı göründüğü ancak felaket anında `age` anahtarının eksik veya dökümün bozuk çıktığı senaryo. *Çözüm:* Otomatik izole geri yükleme tatbikatını zorunlu kapı yap.
3. **Aynı Anahtarla Silinebilen Yedek Kovası:** *Belirti:* Ele geçirilen üretim sunucusunun uzak yedekleri de sıfırlaması. *Çözüm:* Yalnızca-eklenir kimlik bilgisi ve depolama katmanında WORM **Object-Lock** kilidi uygula.
4. **Alarm Yorgunluğu (*Alert Fatigue*):** *Belirti:* Kullanıcıyı etkilemeyen yüzlerce sahte uyarı yüzünden gerçek kesintinin gözden kaçması. *Çözüm:* Yalnızca kullanıcı etkili SLO yakma hızı ve doygunluk sınırlarında çağrı üret.
5. **Genel İnternete Açık Yönetim ve Veritabanı Portları:** *Belirti:* Genel arayüzde açık bırakılan `SSH (22)`, `PostgreSQL (5432)` veya `Docker` soketleri. *Çözüm:* Yönetim düzlemini tamamen `Tailscale`/`WireGuard` özel mesh arkasına al.
6. **`:latest` Etiketli ve Kaynak Sınırsız Konteynerler:** *Belirti:* Gece yeniden başlayan podun farklı imaj çekip kırılması veya tek bellek sızıntısının tüm düğümü OOM-Kill ile çökertmesi. *Çözüm:* SHA256 digest sabitlemesi ve katı `cgroups v2` limitleri uygula.
7. **Tek Hata Noktalı (*SPOF*) DNS ve Manuel Sertifika:** *Belirti:* Çok bölgeli mimarinin süresi unutulan tek bir TLS sertifikası veya yanlış DNSSEC kaydıyla tamamen erişilemez kalması. *Çözüm:* Otomatik ACME/SPIFFE rotasyonu ve çoklu-sağlayıcı/Anycast sağlık kontrolü kur.

---

## 7. Ölçek Kademelerine Göre Mimari Evrim ve Modüller Arası Sözleşme

### 7.1 Ölçek Profilleri (`Nano` -> `Growth` -> `Hyperscale`)
| Ölçek Profili | Hesaplama ve Orkestrasyon | Ağ, Güvenlik ve Sır Katmanı | Gözlemlenebilirlik ve Felaket Kurtarma |
| :--- | :--- | :--- | :--- |
| **`nano`** | Tek Linux sunucu / 4 cihazlı homelab + `systemd` + `Docker Compose` | `Tailscale`/`WireGuard` CGNAT mesh + `Traefik` (`TLS 1.3`) + `age` sırlar | Tek düğüm `OTel` + `Prometheus`/`Grafana` + `restic` 3-2-1 WORM yedek |
| **`growth`** | `OpenTofu` + çok düğümlü `Kubernetes` + `ArgoCD` GitOps | `Cilium` eBPF ağ politikası + `Envoy` + otomatik iş yükü `mTLS` | Tam `OTel` (`Tempo` + `Loki`/`ClickHouse`) + çoklu-AZ `RTO < 60 sn` |
| **`hyperscale`** | Çok bölgeli K8s + `Firecracker` mikro-VM + `Nix` değişmez imajlar | `BGP Anycast` (`RPKI`) + `DNSSEC` + `HTTP/3` + Wasm Edge POP ağı | Küresel SLO yakma hızı otomasyonu + Active-Active `RPO ≈ 0`, `RTO < 30 sn` |

### 7.2 Komşu Modüllerle Arayüz Sınırları
- **`00-core-orchestrator` (`CORE-00`):** Altyapı topolojisi, bölge yük devretme stratejisi ve insan onay kapısı (`etc/gates.toml`) gerektiren üretim değişiklikleri `CORE-00` ADR kararlarıyla yönetilir.
- **`21-sys-platform-native` (`SYS-21`) & `20-os-kernel-baremetal` (`OS-20`):** Linux `cgroups v2`, `namespaces`, `seccomp-bpf`, `io_uring`, `eBPF` çekirdek kancaları ve `KVM`/`Firecracker` hipervizör ayarları alt sistem katmanlarıyla uyumlu yapılandırılır.
- **`30-dist-software-data` (`SW-30`):** Çok bölgeli veritabanı replikasyonu, WAL arşiv akışı, kesintisiz şema migrasyonu ve geri yükleme tutarlılık noktaları `SW-30` veri sözleşmesine bağlanır.
- **`70-sec-verification-redblue` (`SEC-70`) & `80-product-finops-gov` (`GOV-80`):** İmaj zafiyet taraması (`trivy`/`osv-scanner`), SBOM/SLSA imzası ve `gitleaks` denetimi `SEC-70`; bulut/bant genişliği birim maliyet telemetrisi ise `GOV-80` ile bütünleşir.
