# Türkçe İçerik İçin Anahtar Kelime Araştırması, SEO Optimizasyonu ve Keyword-Safe Anti-AI-Slop Rehberi

İçerik üretiminde iki uç hata sık görülür:
1. **SEO uğruna metni spama boğmak:** Aynı anahtar kelimeyi her cümleye yapıştırıp robotik, okunmaz metin üretmek (*keyword stuffing*).
2. **Metni doğallaştırırken SEO değerini yok etmek:** AI slop temizlerken hedef anahtar kelimeleri eş anlamlılarıyla değiştirip arama görünürlüğünü kaybetmek.

Bu belge, **Türkçe anahtar kelime araştırması**, **sondan eklemeli dilde doğal yerleştirme** ve **anahtar kelime silmeden AI slop temizleme (`%100 Keyword-Lock`)** ilkelerini tanımlar.

---

## 1. Türkçe Anahtar Kelime Araştırması ve Arama Niyeti (Search Intent)

Bir konu için anahtar kelime çıkarırken yalnızca tekil kök kelimelere değil, kullanıcıların Türkçede arama çubuğuna gerçekte yazdığı niyet kalıplarına bakılır:

| Arama Niyeti (Intent) | Türkçe Kalıp Örnekleri | Uygun İçerik Türü |
| :--- | :--- | :--- |
| **Bilgilendirici (Informational)** | `... nedir`, `... nasıl yapılır`, `... örnekleri`, `... rehberi`, `... neden olur`, `... kuralları` | Blog, rehber, dokümantasyon, SSS |
| **Ticari Araştırma (Commercial)** | `en iyi ...`, `... karşılaştırma`, `... alternatifleri`, `... yorumları`, `... avantajları` | Karşılaştırma yazısı, kategori sayfası |
| **İşlemsel (Transactional)** | `... fiyatları`, `ücretsiz ...`, `... indir`, `... satın al`, `online ...`, `... aracı` | Landing page, ürün sayfası, mağaza açıklaması |
| **Yerel / Bağlamsal (Contextual)** | `türkçe ...`, `2026 ...`, `yeni başlayanlar için ...`, `küçük işletmeler için ...` | Uzun kuyruk (long-tail) niş içerikler |

### Kümelenmiş Anahtar Kelime Havuzu Nasıl Kurulur?
1. **1 Ana Anahtar Kelime (`primary_keyword`):** Sayfanın odak konusu (ör. `bütçe takibi uygulaması`).
2. **3-6 İkincil Anahtar Kelime (`secondary_keywords`):** Alt başlıkları ve ana soruları karşılayan destekleyici öbekler (ör. `aylık harcama planı`, `çevrim dışı bütçe`, `gelir gider tablosu`).
3. **3-8 Anlamsal / LSI Terim (`semantic_terms`):** Konunun doğal söz varlığı (ör. `fiş fotoğrafı`, `kategori limiti`, `tasarruf hedefi`).

---

## 2. Türkçenin Sondan Eklemeli Yapısında Doğal Yerleştirme

İngilizce SEO araçları birebir dize eşleştirmesi beklediği için Türkçede garip ifadeler doğurur (*"bütçe takibi uygulaması indir için hemen..."*). Oysa arama motorları Türkçenin ek sistemini anlar:
- `bütçe takibi` -> `bütçe takibini`, `bütçe takibinde`, `bütçe takibine` (hepsi aynı kök öbeği doğal biçimde karşılar).
- `yapay zeka` -> `yapay zekayı`, `yapay zekanın`, `yapay zekaya`.

### Doğal Yerleştirme İçin 5 Altın Kural
1. **Yerleşim Kontrolü (Placement):** Ana anahtar kelime şu 4 kritik bölgede doğal biçimde yer almalıdır:
   - Ana başlık (`H1` / ilk satır)
   - İlk 100 kelime (giriş paragrafı)
   - En az 1 alt başlık (`H2` / `H3`)
   - Gövde içinde doğal fiil nesnesi olarak
2. **İdeal Yoğunluk (Density) ve Stuffing Sınırı:**
   - Ana anahtar kelime için hedef yoğunluk: **%0.8 - %2.2** (kısa UI/mağaza metinlerinde 1-2 doğal geçiş).
   - **%2.8 üzeri** veya 25 kelime içinde aynı anahtar kelimenin üst üste 2 kez tekrar edilmesi **keyword stuffing** (aşırı doldurma) uyarısı verir.
3. **Cümle Sonuna Yapıştırma:** Anahtar kelimeyi parantez veya ekleme gibi sona atma; doğrudan cümlenin öznesi ya da nesnesi yap.
   - Kötü: *Harcamalarını kolayca izle: bütçe takibi uygulaması.*
   - Doğal: *Günlük harcamalarını bu bütçe takibi uygulamasıyla 3 saniyede kaydet.*
4. **TDK Ek Uyumu:** Anahtar kelimeye gelen Türkçe eklerde ünsüz yumuşaması ve ünlü uyumunu bozma (`kitap` -> `kitabı`, `takip` -> `takibi`).
5. **Kısa Kuyruk + Uzun Kuyruk Dengesi:** Aynı öbeği papağan gibi tekrarlamak yerine ikincil ve soru tabanlı uzun kuyruk ifadeleri alt başlıklara dağıt.

---

## 3. Anahtar Kelime Temizlemeden AI Slop Temizleme (`%100 Keyword-Lock`)

Bir metin hem SEO/ASO anahtar kelimelerini korumak hem de yapay zeka kokusundan arınmak zorundaysa şu 4 adımlı **Keyword-Safe Anti-AI-Slop** protokolü uygulanır:

1. **Kilit Listesini Sabitle (`LOCK`):** Metindeki tüm `primary_keyword` ve `secondary_keywords` terimlerini `locked_terms` olarak kilitle.
2. **Çakışma Önceliği:** Kilitli bir anahtar kelime, yasaklı bir AI klişesiyle çakışırsa **kilitli terim kazanır**; o terim silinmez, yalnızca çevresindeki dolgu sözcükler ve yapay sözdizimi temizlenir.
   - Örnek: `bütçe takibi` ve `çevrim dışı` kilitliyken:
   - AI Slop: *"Günümüzün hızla değişen dünyasında bütçe takibi artık parmaklarının ucunda — çevrim dışı kusursuz bir deneyim sunuyor!"*
   - Keyword-Safe Temiz Türkçe: *"Bütçe takibini çevrim dışı yap; harcamanı 3 saniyede gir ve ay sonunda nereye ne ödediğini tek ekranda gör."*
3. **Çevre Cümleyi Yeniden Kur:** Boş sıfatları (`benzersiz`, `kusursuz`, `devrim niteliğinde`), uzun tireleri (`—`), çeviri kokusunu (`günün sonunda`, `analiz gerçekleştirmek`) ve TDK hatalarını temizlerken kilitli kelimenin etrafına somut sayı, eylem fiili ve fayda ekle.
4. **Çifte Doğrulama Kapısı (`VERIFY`):**
   - **Kapı 1 (Doğallık):** `turkce-slop analyze` -> `0` kritik hata, `85+` doğallık puanı.
   - **Kapı 2 (Anahtar Kelime Koruması):** `turkce-slop verify-keywords` -> `%100` kilitli terim koruması (`0` kayıp terim, `0` stuffing alarmı).
