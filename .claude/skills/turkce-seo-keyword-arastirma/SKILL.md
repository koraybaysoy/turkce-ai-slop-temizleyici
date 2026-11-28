---
name: turkce-seo-keyword-arastirma
description: >
  Türkçe içerikler (blog, açılış sayfası, ürün açıklaması, mağaza, teknik rehber) için anahtar
  kelime araştırması, arama niyeti (bilgilendirici/ticari/işlemsel) kümeleme, uzun kuyruk önerisi,
  H1/H2/ilk-100-kelime yerleşim denetimi ve keyword stuffing önleme optimizasyonu yapar. Tek başına
  kurulabilir modüler skill.
---

# Türkçe İçerik Anahtar Kelime Araştırıcısı ve SEO Optimizasyoncusu

Bu skill, Türkçe içerikler için gerçek arama niyetine dayalı anahtar kelime havuzu çıkarır ve mevcut veya yeni metinleri **aşırı doldurma (keyword stuffing) tuzağına düşmeden** optimize eder.

Ayrıntılı kaynak kılavuz: `docs/turkce-seo-keyword-rehberi.md`.

---

## Ne Zaman Kullanılır?
- Kullanıcı bir blog yazısı, landing page, ürün sayfası, YouTube açıklaması veya rehber için Türkçe anahtar kelime araştırması istediğinde.
- Mevcut bir Türkçe metnin SEO yerleşimi (H1, H2, ilk 100 kelime), anahtar kelime yoğunluğu ve eksik terimler açısından denetlenmesi gerektiğinde.
- İçerik takvimi veya sayfa yapısı için ana (`primary`), ikincil (`secondary`) ve uzun kuyruk (`long-tail`) kelime kümeleri oluşturulacağında.

---

## 4 Adımlı Çalışma Akışı

### Adım 1: Canlı + Niyet Tabanlı Anahtar Kelime Araştırması
Konu ve bağlam (`blog`, `pazarlama`, `ui`, `kurumsal`, `sosyal`, `teknik`) için araçla anahtar kelime havuzu çıkar:
- **MCP ile:** `research_turkish_keywords(topic="<konu>", context="blog", limit=20, live=True)`
- **CLI ile:**
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli research-keywords "<konu>" --context blog --limit 20
  ```
*(Çevrim dışı ortamlarda `--offline` veya `live=False` kullan.)*

### Adım 2: Niyet Kümeleme ve Hedef Listeyi Kilitleme
Çıkan havuzdan sayfanın amacına göre düzenli bir plan kur:
- **1 Ana Anahtar Kelime (`primary_keyword`):** H1, ilk 100 kelime ve 1 alt başlıkta yer alır.
- **3-6 İkincil Anahtar Kelime (`secondary_keywords`):** H2/H3 alt başlıklarına ve ilgili bölümlere dağılır.
- **Uzun Kuyruk / Soru Kalıpları (`long-tail`):** SSS veya somut örnek alt başlıklarında kullanılır.

### Adım 3: Doğal Türkçe Yerleştirme (Sondan Eklemeli Dil Kuralları)
- Türkçede anahtar kelimeleri robotik biçimde eksiz tekrarlama; doğal çekim ekleriyle (`bütçe takibi` -> `bütçe takibini`, `yapay zeka` -> `yapay zekanın`) fiilin nesnesi yap.
- Ana anahtar kelime yoğunluğunu **%0.8 - %2.2** aralığında tut; **%3.0 üzerine** çıkma ve 45 karakter içinde peş peşe tekrar etme (*stuffing*).
- Cümle sonuna yapay etiket gibi yapıştırma; somut bilgi veren cümlenin parçası yap.

### Adım 4: SEO + Doğallık Birleşik Denetimi
Metni teslim etmeden önce mutlaka hem yerleşim/yoğunluk hem de okunabilirlik için denetle:
- **MCP ile:** `optimize_turkish_keywords(text=..., primary_keyword=..., secondary_keywords=[...], context="blog")`
- **CLI ile:**
  ```powershell
  .\.venv\Scripts\python.exe -m turkce_slop.cli optimize-keywords --primary "<ana>" --secondary "<ikincil1,ikincil2>" --context blog --file taslak.txt --strict
  ```
Eksik anahtar kelime ve stuffing uyarısı sıfırlanana kadar optimize et.
