# Teknik Spesifikasyon: <Özellik veya Sistem Adı>

- **Ölçek Profili:** `nano | growth | hyperscale`
- **Aktif Modüller:** `[...]`
- **Kapsam Dışı (Zorunlu):** `<Bu işte kesinlikle yapılmayacaklar>`

## 1. Hedef ve Başarı Kriteri
<Tek paragrafta ne inşa edildiği ve kullanıcı/sistem için neyi değiştirdiği.>

## 2. Kilitlenen Arayüz Sözleşmesi (Contract-First)
<Veri şeması, API/ABI imzası, paket düzeni veya durum makinesi.>

## 3. Kapasite, Gecikme ve Güvenlik Bütçesi
- **Bellek / CPU Bütçesi:** ...
- **Gecikme Hedefi ($p95 / p99$):** ...
- **Güvenlik & Sır Sınırı:** ...

## 4. Atomik Görev Dağılımı (DAG) ve Doğrulama Komutları
1. **Görev 1:** `<Başlık>` — Doğrulama: `<komut>`
2. **Görev 2:** `<Başlık>` (Bağımlılık: Görev 1) — Doğrulama: `<komut>`
