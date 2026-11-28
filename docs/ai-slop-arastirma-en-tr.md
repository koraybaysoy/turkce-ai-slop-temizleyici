# AI Slop Nedir? İngilizce ve Türkçe Kaynaklar Işığında Tespit, Temizleme ve Önleme Rehberi

Bu belge, uluslararası literatürdeki **AI slop** araştırmalarını ve Türkçeye özgü **çeviri kokusu (translationese)** ile LLM yazı alışkanlıklarını tek bir teknik kılavuzda toplar.

---

## 1. "AI Slop" Kavramının Kökeni ve Tanımı

- **Köken:** "AI slop" terimi 2024 yılında geliştirici ve yazar **Simon Willison** tarafından (şair/kullanıcı `@deepfates`'in kullanımını yaygınlaştırmasıyla) popülerleştirildi. Willison, slop'u tıpkı "spam" gibi tanımlar: **insanların istemediği, gözden geçirilmeden seri üretilip kamusal alanlara boca edilen düşük emekli yapay zeka çıktısı.**
- **Temel Sorun:** Mesele metnin bir dil modeli yardımıyla yazılıp yazılmaması değil; metnin **özgün düşünce, somut bilgi ve gerçek insan sesi taşımadan** yalnızca "kulağa cilalı gelen" olasılıksal dolgu üretmesidir.
- **Dedektör Yanılgısı:** Otomatik "AI dedektörleri" yüksek yanlış pozitif oranlarıyla çalışır ve yalnızca tahmin yürütür. Güvenilir yaklaşım, skor tahmini yerine **kanıtlanabilir dil desenlerini** (klişeler, sözdizimi kalıpları, noktalama alışkanlıkları, ritim tekdüzeliği) göstermek ve somut içerikle düzeltmektir.

---

## 2. İngilizce Literatürde Kanıtlanan AI Yazım İzleri

### 2.1. Akademik "Excess Vocabulary" Bulgusu (Kobak ve ark., *Science Advances*)
Dmitry Kobak ve çalışma arkadaşları, 2010-2024 arasındaki milyonlarca PubMed özetini inceleyerek ChatGPT sonrasında belirli stil kelimelerinde ani ve olağan dışı sıçramalar olduğunu kanıtladı. LLM'ler konuyla ilgili somut adlar yerine süslü stil sözcüklerini aşırı seçer:
- `delve`, `intricate`, `meticulous`, `underscore`, `pivotal`, `crucial`, `beacon`, `testament`, `foster`, `showcase`, `tapestry`, `realm`, `multifaceted`, `transformative`, `ever-evolving`, `seamlessly`.

### 2.2. Wikipedia `WP:AISIGNS` (WikiProject AI Cleanup) Sınıflandırması
Wikipedia editörlerinin topladığı kanıtlı LLM yazım izleri 10 ana grupta toplanır:
1. **Şişirilmiş Sembolizm (Inflated Symbolism):** Sıradan bir olayı tarihi veya büyük bir dönüm noktası gibi sunma (*"stands as a testament"*, *"marks a pivotal moment"*, *"plays a vital role"*).
2. **Üçlü Kuralı Saplantısı (Rule of Three):** Sıfatları, faydaları ve soyut kavramları mekanik olarak hep üçlü öbekler halinde sıralama (*"fast, reliable, and innovative"*).
3. **Uzun Tire (`—`) Aşırı Kullanımı:** Ara cümle ve dramatik vurgu için sürekli em-dash dizme.
4. **Olumsuz Paralellik / İkili Zıtlık (Negative Parallelism):** *"It's not just X, it's Y"*, *"The question isn't X; it's Y"* kalıbını tekrarlama.
5. **Yüzeysel Ortaç Kuyrukları (Superficial Participial Analysis):** Cümle sonuna gerçek kanıt eklemeden anlam uyduran `-ing` ekleri (*"..., highlighting the team's commitment to excellence"*).
6. **Zorunlu Özet Kapanışları (Compulsive Summaries):** Okurun az önce okuduğu metni *"In conclusion"*, *"Ultimately"*, *"Overall"* diyerek tekrarlama.
7. **Belirsiz Atıf (Weasel Attribution):** Kaynak göstermeden *"Experts agree"*, *"Studies show"*, *"Many argue"* yazma.
8. **Koşaçtan Kaçınma (Copula Avoidance):** Basit *"is / has"* yerine *"serves as a centralized hub"*, *"acts as a catalyst"* gibi şişirilmiş fiiller seçme.
9. **Eş Anlamlı Döndürme (Synonym Cycling):** Aynı kavramı her cümlede başka adla anıp metni bulandırma (*"The agent... The assistant... The tool..."*).
10. **Biçimlendirme Şişirmesi (Formatting Overkill):** Düz iki cümleyle anlatılacak yerde her paragrafı kalın-başlıklı madde listesine (`- **Başlık:** ...`) ve emojiye boğma.

---

## 3. Türkçede AI Slop ve Çeviri Kokusu (*Translationese*)

Büyük dil modellerinin eğitim verisinin ağırlığı İngilizce olduğu için Türkçe çıktılarda iki katmanlı bir bozulma görülür: **doğrudan İngilizce kalıp sızıntısı** ve **Türkçenin sondan eklemeli yapısına aykırı sözdizimi**.

### 3.1. Türkçeye Sızan İngilizce Kalıplar (Calques)

| AI Slop / Düz Çeviri | İngilizce Kaynağı | Doğal Türkçe Karşılığı |
| :--- | :--- | :--- |
| `günün sonunda` | *at the end of the day* | `sonuçta`, `özetle` (veya tamamen sil) |
| `sadece X değil, aynı zamanda Y` | *not just X, but also Y* | Doğrudan `Y` gerçeğini söyle |
| `oyunun kurallarını değiştiren` | *game-changing* | Somut farkı yaz (`süreyi yarıya indiren`) |
| `bir üst seviyeye taşı` | *take it to the next level* | Somut kazanımı yaz (`hatayı %40 azalt`) |
| `parmaklarınızın ucunda` | *at your fingertips* | `tek tıkla eriş`, `hemen aç` |
| `derinlemesine dalalım` | *let's dive deep / delve into* | Doğrudan konuya gir |
| `anlam ifade ediyor` | *makes sense* | `mantıklı`, `yerinde`, `işe yarıyor` |
| `kritik / hayati bir rol oynuyor` | *plays a vital/crucial role* | Etkisini doğrudan fiille göster |
| `ister yeni başlayan ister uzman olun` | *whether you're a beginner or a pro* | Somut kullanım senaryosu ver |
| `daha önce hiç olmadığı gibi` | *like never before* | Sil ve somut özelliği anlat |
| `benzersiz / eşsiz / kusursuz bir deneyim` | *a unique / seamless experience* | Ne yaptığını ve sonucunu yaz |
| `günümüzün hızla değişen dijital dünyasında` | *in today's fast-paced digital world* | Sil, ilk cümlede meseleye gir |

### 3.2. Türkçenin Yapısını Bozan 13 Düz Çeviri ve Sözdizimi Alışkanlığı
1. **Gereksiz Zamir Yığılması (Pro-Drop İhlali):** Türkçe fiiller kişiyi zaten bildirir. *"Sen hesabını açarsın. Sen dosyalarını yüklersin."* yerine *"Hesabını aç, dosyalarını yükle."*
2. **Aşırı Edilgen Çatı:** *"Sistem tarafından analiz edilmektedir"*, *"kullanıcılar için tasarlanmıştır"* gibi cansız yapılar yerine etken fiil: *"Araç metni tarar"*, *"Ekipler için hazırladık."*
3. **Gereksiz Yardımcı Fiiller (`gerçekleştirmek`, `sağlamak`, `oluşturmak`, `sunmak`):**
   - `analiz gerçekleştirmek` -> **analiz etmek / incelemek**
   - `ziyaret gerçekleştirmek` -> **ziyaret etmek**
   - `katkı sağlamak` -> **katkıda bulunmak / katmak**
   - `olanak tanımak / imkân sağlamak` -> doğrudan eylem fiili (`kaydeder`, `böler`, `hesaplar`)
   - `deneyim sunmak` -> somut fayda fiili
4. **Mekanik Paragraf Başı Geçişleri:** Cümle ve paragrafları `Ayrıca,`, `Bununla birlikte,`, `Bunun yanı sıra,`, `Öte yandan,`, `Ek olarak,`, `Dahası,`, `Bu bağlamda,` ile açma.
5. **Üçlü Soyut Sıfat Zincirleri:** *"hızlı, güvenilir ve yenilikçi"*, *"verimli, etkili ve sürdürülebilir"*. Somut tek bir ölçü, üç boş sıfattan güçlüdür.
6. **Anlatım Bozukluğu Yaratan Çifte İfadeler:** `geri iade` (`iade`), `yaklaşık ... civarında` (ikisi birlikte kullanılmaz), `birebir aynı` (`aynı`).
7. **Uzun Tire (`—`) ve İngilizce Title Case:** Türkçe düz metinde ara cümle için uzun tire ve başlıklarda *Her Kelimeyi Büyük Başlatma* refleksi.
8. **İngilizce Yön ve Terim Düz Çevirileri:** `üst sağdaki` -> `sağ üstteki` (`top-right`), `doğal destek` -> `hazır / yerleşik destek` (`native support`), `arama niyeti kümeleri` -> `arama amacına göre gruplanmış kelimeler`, `artımlı revizyon` -> `adım adım düzeltme` (`incremental revision`), `yüzer menü` -> `metnin üstünde açılan küçük menü` (`floating menu`), `keşif yolu` -> `dosya yolu` (`discovery path`), `alarmı üretir` -> `uyarır` (`raises an alert`), `sorunsuz entegrasyon` -> `ek ayar gerekmeden bağlanır`.
9. **Parantez İçi İngilizce Çiftleme Yığılması:** Türkçe karşılığı zaten açıkken 3+ kez arka arkaya `(*burstiness*)`, `(*translationese*)`, `(*search intent*)` gibi parantez içi İngilizce karşılık dizmek yapay zeka çeviri izidir.
10. **Dev Sıfat-Fiil Zinciri (35+ Kelimelik Tek Cümle):** *"...temizleyen; ...sunan; ...yürüten ... eklentisi"* gibi tek nefeste üç dört ortacı üst üste yığmak yerine 2-3 kısa ve net cümle kur.
11. **Noktalı Virgül (`;`) Kaçışı:** Uzun tire (`—`) yasaklandığında modeller kısa ürün veya tanıtım cümlelerini refleks olarak noktalı virgülle birleştirir (*"hataları temizler; sıfırdan metin yazdırır"*). TDK'deki virgüllü öbek ayrımı dışında `;` yerine `ve`, virgül veya nokta kullan.
12. **Aynı Cümlede Gereksiz Sıfat / Kelime Tekrarı:** Cümle *"Türkçe metinlerdeki..."* diye başlarken 10 kelime sonra tekrar *"akıcı Türkçe metin"* yazmak yapay zeka unutkanlığıdır. Bağlamı zaten kurduğun sıfatı aynı cümlede yineleme.
13. **Sıkışık Kısaltma Tamlamaları ve Resmi Dolgu Bağlayıcılar:** `TDK yazım hataları` (*TDK'nin yaptığı hata?* gibi okunur) yerine `TDK kurallarına göre yazım hataları`; ürün ve web metinlerinde `çerçevesindeki`, `doğrultusunda`, `nezdinde`, `bazında` gibi ağır rapor sözcükleri yerine sade Türkçe karşılıklar kullan. İlk giriş cümlesinde okurun henüz tanımadığı içeriden özellik jargonu (`kilitlediğin...`) yerine doğrudan ne işe yaradığını anlat.

---

## 4. AI Slop Nasıl Silinir? (5 Aşamalı Temizlik Protokolü)

1. **Kanıtlı Tespit (Detect):** Metni skor tahminiyle değil, satır ve aralık bazlı somut bulgularla tara (klişeler, çeviri kalıpları, edilgen yüklemler, TDK ve noktalama hataları, cümle ritmi).
2. **Klişe ve Dolgu Ayıklama:** Taşınabilirlik testini geçemeyen tüm giriş, geçiş ve özet cümlelerini kes.
3. **Türkçe Fiil ve Sözdizimi Onarımı:** Gereksiz zamirleri sil, edilgenleri etken yap, `gerçekleştirmek / sağlamak / sunmak` öbeklerini yalın Türkçe fiillere indirge, cümle uzunluklarını çeşitlendir.
4. **TDK ve Noktalama Denetimi:** `de/da`, `ki`, `mi`, kesme işareti, virgül kuralları, 12. baskı sözlük yazımları ve hitap tutarlılığını (`sen`/`siz`) doğrula.
5. **İnsan Döngüsü (Human-in-the-Loop) Adım Adım İnceleme:** Yazarın sesini korumak için tek seferde tüm metni yeniden yazıp dayatmak yerine, etkileşimli HTML sayfasında seçili parçalar üzerinden yorum ve rephrase varyantlarıyla `v1 -> v2 -> v3` ilerle.

---

## 5. Sıfırdan Yazarken AI Slop Nasıl Engellenir?

- **Yazmadan önce 3 şeyi kilitle:** (1) Bağlam (`ui`, `blog`, `pazarlama`, `kurumsal`, `sosyal`, `teknik`), (2) Hedef hitap (`sen` / `siz`), (3) Değiştirilmemesi gereken terimler veya anahtar kelimeler (`locked_terms`).
- **İlk cümlede konuya gir:** *"Günümüzde..."* veya *"Bu yazıda..."* ısınma cümlelerini daha taslak aşamasında yasakla.
- **Her soyut iddia için bir somut detay ekle:** Sayı, süre, araç adı, adım, örnek veya sonuç yoksa o cümleyi yazma.
- **Ritim planla:** Kısa bir vurucu cümleden sonra açıklamalı bir cümle kur; üst üste 3 cümleyi aynı kelime veya aynı bağlaçla başlatma.
- **Son kontrol kapısı:** Metni teslim etmeden önce `turkce-slop analyze` denetleyicisinden geçir; kritik hata sıfırlanıp doğallık puanı hedefi (85+) geçmeden yayınlama.
