# Türkçe Yazım Stilleri, Bağlam Profilleri ve Yeniden İfade (Rephrase) Kılavuzu

Doğal Türkçe tek tip değildir. Bir mobil uygulamanın hata mesajı ile bir teknik README veya kişisel bir blog yazısı aynı tonda yazılamaz. Yapay zeka metinlerinin en büyük kusuru, her bağlamda aynı "pürüzsüz, aşırı kibar, orta yolcu" dili üretmesidir.

Bu belge, eklentide tanımlı **7 bağlam profilini**, **hitap (sen/siz) disiplinini** ve **6 yeniden ifade (rephrase) stratejisini** tanımlar.

---

## 1. Hitap Disiplini: `Sen` mi, `Siz` mi?

Türkçe UX writing ve içerik tasarımında hitap tercihi baştan seçilir ve tüm metin boyunca korunur.

- **`Sen` dili (Samimi, doğrudan, yakın):** Mobil oyunlar, bireysel tüketici uygulamaları, günlük araçlar, kişisel bloglar, geliştirici notları, genç odaklı ürünler.
  - Örnek: *Şifreni sıfırla*, *Sepetini onayla*, *İlk notunu ekle*.
- **`Siz` dili (Saygılı, güven odaklı, mesafeli ama sıcak):** Bankacılık, finans, sigorta, sağlık, B2B SaaS, resmi kurum ve müşteri destek yazışmaları.
  - Örnek: *Hesabınızı doğrulayın*, *Faturanızı indirin*, *Destek ekibine yazın*.
- **Altın Kural (Karıştırma Yasağı):** Aynı ekranda veya aynı yazıda bir cümlede *"Hesabını aç"* deyip diğerinde *"Şifrenizi giriniz"* yazmak metni anında yapay ve amatör gösterir.
- **Gizli Özne (Pro-Drop) Kuralı:** Türkçede fiil çekimi özneyi zaten taşır. Gereksiz yere her cümlenin başına `Sen`, `Siz`, `Biz` koyma.
  - Zayıf: *Sen dosyayı seçersin. Sen butona basarsın. Sen çıktıyı indirirsin.*
  - Doğal: *Dosyayı seç, analizi başlat, raporu indir.*

---

## 2. Yedi Bağlam Profili (Context Profiles)

### 2.1. `ui` — Arayüz ve UX Mikro-Metin
Butonlar, form etiketleri, boş durumlar, onay pencereleri, bildirimler ve hata mesajları.

- **Amaç:** Kullanıcının görevini en kısa sürede ve tereddütsüz tamamlamasını sağlamak.
- **Uzunluk:** Butonlar 1-3 kelime; hata ve bildirim mesajları 1 kısa cümle (tercihen 12 kelime altı).
- **Kurallar:**
  - Belirsiz komut (`Gönder`, `Tamam`, `İleri`) yerine eylem odaklı net fiil kullan (`Kaydet`, `Siparişi onayla`, `Bağlantıyı kopyala`).
  - Hata mesajında kullanıcıyı suçlama; nedeni ve çözümü söyle.
    - Kötü: *Geçersiz şifre girdiniz!*
    - İyi: *Şifre en az 8 karakter olmalı.*
  - Çift olumsuzluk kurma: *"Bildirim almamayı kapatmak istemediğinize emin misiniz?"* yerine *"Bildirimleri açık tut"*.
  - Edilgen ve bürokratik kalıplardan kaçın: *"İşleminiz sistem tarafından gerçekleştirilemedi."* yerine *"Ödeme alınamadı. Kart bilgilerini kontrol et."*
  - Dinamik değişkenlerden sonra gelen eklerde Türkçe ses uyumuna dikkat et; ek çatışması riski varsa cümleyi eksiz kur (*"Seçili öğe silindi"* veya *"Kullanıcı: Ali"*).

### 2.2. `blog` — Blog, Köşe Yazısı, Deneme ve Bülten
Okuru yakalayan, yazarın gerçek sesini ve bakış açısını koruyan uzun metinler.

- **Amaç:** Somut fikir, deneyim veya hikaye aktarmak.
- **Ritim (Burstiness):** Kısa cümlelerle (4-8 kelime) açıklamalı cümleleri (14-22 kelime) bilinçli olarak harmanla. Üst üste 5 tane aynı uzunlukta cümle kurma.
- **Kurallar:**
  - *"Günümüzde hızla değişen dünyada..."* gibi genel girişleri kes; doğrudan somut olay, soru veya gözlemle başla.
  - Yazarın espri, tereddüt, sert fikir veya konuşma ritmini ("açıkçası", "bence", kısa devrik cümle) silme; yalnızca AI kalıplarını temizle.
  - *"Sonuç olarak..."* diye tüm yazıyı özetleyen son paragrafı sil; somut son düşünce veya eylemle bitir.

### 2.3. `pazarlama` — Landing Page, Uygulama Mağazası ve Ürün Tanıtımı
Dönüşüm, değer önerisi, özellik açıklaması, App Store / Google Play listelemesi ve reklam metinleri.

- **Amaç:** Ürünün ne yaptığını boş sıfatlarla övmek yerine somut faydayla göstermek.
- **Göster, Övme İlkesi:**
  - AI Slop: *Benzersiz, kusursuz ve devrim niteliğinde bir üretkenlik deneyimi sunar.*
  - Doğal: *Günlük harcamalarını 3 saniyede gir, ay sonunda paranın nereye gittiğini tek grafikte gör.*
- **Keyword-Lock (Kilitli Terim Koruması):** SEO veya ASO için kilitlenen anahtar kelimeler temizlik sırasında silinmez, eş anlamlısıyla değiştirilmez; cümleye doğal biçimde yerleştirilir.
- **Taşınabilirlik Testi:** Bir cümle başka herhangi bir rakip ürünün sayfasına hiç değiştirilmeden yapıştırılabiliyorsa o cümle boş dolgudur; sil veya somutlaştır.
- **İlk Cümlede İçeriden Jargon Yasağı:** Ürünü ilk kez gören okura henüz tanımadığı iç terimleri (`kilitlediğin terimler`, `artımlı revizyon`) açıklama yapmadan verme; doğrudan ne işe yaradığını sade dille anlat.

### 2.4. `kurumsal` — E-posta, Teklif, B2B ve Rapor
Mesleki yazışmalar, toplantı özetleri, müşteri yanıtları ve yönetim raporları.

- **Amaç:** Saygılı, net ve eyleme geçirilebilir iletişim.
- **Kurallar:**
  - Tutarlı `siz` dili kullan; ancak eski bürokrasi diline (`önem arz etmektedir`, `hususunda gereğini`, `tarafımızca değerlendirilmeye alınmıştır`) düşme.
  - Etken ve net fiiller seç: *"Rapor tarafınıza iletilmiştir"* yerine *"Raporu ekte paylaştık"*.
  - İlk iki cümlede konuyu ve beklenen adımı açıkça yaz.

### 2.5. `sosyal` — LinkedIn, X (Twitter), Instagram ve YouTube
Akışta hızla okunan kısa ve orta boy sosyal paylaşımlar.

- **Amaç:** Gereksiz tıklama tuzağı olmadan doğrudan fikir ve deneyim paylaşmak.
- **Kurallar:**
  - Klişe kancalardan kaçın: *"Bunu kimse konuşmuyor ama..."*, *"İşte bilmeniz gereken 7 sır 👇"*, *"Sonuna kadar okuyun"*.
  - Her satır başına emoji dizme veya her cümleyi tek satırlık yapay vurguya bölme.
  - Gerçek deneyim, rakam veya somut çıkarım ver.

### 2.6. `teknik` — README, API Rehberi, Sürüm Notu ve Dokümantasyon
Yazılımcılar ve teknik ekipler için açıklayıcı, net ve tekrarlanabilir belgeler.

- **Amaç:** Doğru, hatasız ve hızlı taranabilir teknik rehberlik.
- **Kurallar:**
  - Pazarlama sıfatlarını (`güçlü`, `kusursuz`, `çığır açan`, `üst düzey`) tamamen çıkar; sınırları, ön koşulları ve komutları doğrudan yaz.
  - Yerleşik teknik İngilizce terimleri zorlama çevirilerle bozma, ancak Türkçe ek uyumunu doğru kur (`commit'i`, `branch'te`, `endpoint'e`, `token'ı`).
  - Sürüm notlarında *"Çeşitli iyileştirmeler yapılmıştır"* yerine neyin değiştiğini yaz: *"CSV dışa aktarmadaki UTF-8 BOM hatası düzeltildi."*

### 2.7. `genel` — Serbest ve Karma Metinler
Özel bir kanal belirtilmeyen notlar, özetler, açıklamalar ve genel yazılar. TDK yazım ve temel AI slop kurallarını dengeli uygular.

---

## 3. Yeniden İfade (Rephrase) Stratejileri

HTML Stüdyosu ve ajan araçları seçili bir cümle, paragraf veya tüm metin için aşağıdaki 6 yeniden ifade modunu destekler:

| Mod | Ne Yapar? | Ne Zaman Seçilir? |
| :--- | :--- | :--- |
| **`sadelestir`** | Uzun yan cümleleri böler, ağır yardımcı fiilleri sade Türkçe fiillere indirger, sözcük sayısını azaltır. | Metin ağır, karmaşık veya akademik geliyorsa. |
| **`dogallastir`** | Düz çeviri ifadelerini, AI klişelerini ve mekanik geçişleri temizleyip akıcı konuşma ritmine yaklaştırır. | Metin "yapay zeka yazmış gibi" duruyorsa. |
| **`samimi`** | Sıcak, doğal `sen` diline geçirir; mesafeyi azaltır ama ciddiyeti bozmadan akıcı tutar. | Blog, mobil uygulama, sosyal medya, tüketici ürünleri. |
| **`kurumsal`** | Duru ve saygılı `siz` diline geçirir; bürokrasi şişirmesi olmadan net ve profesyonel kılar. | B2B e-posta, teklif, müşteri yanıtı, rapor. |
| **`vurucu`** | Gereksiz giriş ve sıfatları atar; doğrudan somut fayda ve kısa cümlelerle etkiyi yükseltir. | Başlıklar, alt başlıklar, landing hero ve buton üstü açıklamalar. |
| **`genislet`** | Boş dolgu eklemeden, yalnızca somut mekanizma, örnek veya açıklama ekleyerek açar. | Fazla kuru veya eksik kalmış açıklamalar. |

---

## 4. Bağlaç Çeşitliliği Tablosu (Mekanik Geçişlerin Yerine)

Paragrafları üst üste `Ayrıca`, `Bununla birlikte`, `Öte yandan`, `Ek olarak`, `Dahası` ile başlatma. Şu doğal Türkçe geçişleri bağlama göre değiştirerek kullan veya iki cümleyi hiç bağlaç koymadan yan yana yaz:

- **Karşıtlık:** `ama`, `fakat`, `ancak`, `oysa`, `yine de`, `buna karşın`, `ne var ki`
- **Neden / Sonuç:** `çünkü`, `bu yüzden`, `bu nedenle`, `böylece`, `dolayısıyla` (seyrek)
- **Ekleme:** `üstelik`, `bir de`, `hem ... hem`, `üstüne`
- **Koşul / Seçenek:** `yoksa`, `aksi halde`, `ister ... ister`, `ya ... ya`
- **Sıfır Bağlaç (En Doğal Yol):** İki somut cümleyi mantık sırasıyla art arda kurmak çoğu zaman her türlü geçiş bağlacından daha akıcıdır.
