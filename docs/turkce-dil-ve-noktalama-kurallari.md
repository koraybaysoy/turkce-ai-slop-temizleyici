# Türkçe Dil, Yazım ve Noktalama Kuralları (TDK Temelli Başvuru)

Bu belge, **Türkçe AI Slop Temizleyici** eklentisinin imla, noktalama, bağlaç ve cümle kurulumu kurallarına temel oluşturur. Kurallar, Türk Dil Kurumu (TDK) Güncel Yazım Kılavuzu ve 12. baskı Güncel Türkçe Sözlük değişiklikleri esas alınarak derlenmiştir.

---

## 1. Bağlaçlar ve Eklerin Yazımı

Türkçe metinlerde hem insan yazarların hem de yapay zeka modellerinin en sık hata yaptığı alan bağlaç-ek ayrımıdır.

### 1.1. `de / da` Yazımı
- **Bağlaç olan `de / da`** her zaman **ayrı** yazılır; kendisinden önceki sözcüğün son ünlüsüne göre yalnızca `de` veya `da` biçimini alır, hiçbir zaman `te / ta` olmaz.
  - **Test:** Cümleden çıkardığında anlam daralsa da yapı bozulmuyorsa ayrı yazılır.
  - Doğru: *Bu sürüm çevrim dışı **da** çalışır.* / *Sen **de** ekibin parçası ol.*
  - Yanlış: *Sen **te** katıl.* / *Bu özellik **de** çok hızlı* yerine *Bu özellikde* yazılması.
- **Bulunma durum eki `-de / -da / -te / -ta`** eklendiği sözcüğe **bitişik** yazılır ve ünsüz benzeşmesine uyar.
  - Doğru: *Dosya masaüstün**de** duruyor.* / *Saat 14.30'**da** başlıyor.* / *2025'**te** yayımlandı.*
- **Özel kalıplar:** `ya da`, `hem de`, `bir de` (bağlaç anlamında) her zaman ayrı yazılır (`yada` ve `hemde` yanlıştır).

### 1.2. `ki` Yazımı
- **Bağlaç olan `ki`** her zaman **ayrı** yazılır: *Anladım **ki** kısa cümle daha kolay okunuyor.* / *Öyle hızlı **ki** göz açıp kapayıncaya kadar bitti.*
- **Kalıplaşmış bitişik istisnalar (SOMBAHÇEMİ):** Aşağıdaki sözcüklerde `ki` kalıplaştığı için bitişik yazılır:
  - `sanki`, `oysaki`, `mademki`, `belki`, `halbuki`, `çünkü`, `meğerki`, `illaki`.
- **Ek olan `-ki`** (ilgi zamiri ve sıfat yapan `-ki`) her zaman **bitişik** yazılır:
  - İlgi zamiri: *Benimki hazır, seninki masada.*
  - Sıfat yapan `-ki`: *Ekrandaki uyarı*, *yarınki toplantı*, *masadaki not*.

### 1.3. `mi / mı / mu / mü` Soru Eki
- Kendisinden önceki sözcükten her zaman **ayrı** yazılır; kendisinden sonra gelen kişi ve ek fiil ekleri ona **bitişik** yazılır.
  - Doğru: *Değişiklikleri kaydettin **mi**?* / *Devam etmeye hazır **mısın**?* / *Kısa **mı** kısa bir not yazdı.*
  - Yanlış: *hazırmısın*, *değilmi*, *varmı*, *yokmu*, *olurmu*, *biliyormusun*.

---

## 2. Kesme İşareti (`'`) Kuralları

Yapay zeka modelleri Türkçede kurum adlarına ve yapım ekli özel adlara kesme işareti koyma eğilimindedir. TDK kuralı nettir:

### Kesme İşareti Kullanılan Yerler
- Özel adlara (kişi, yer, ülke, gezegen, marka, eser adları) getirilen **çekim ekleri**: *İstanbul'un*, *Ankara'da*, *App Store'da*, *GitHub'a*.
- Kısaltmalara gelen ekler (kısaltmanın okunuşuna göre): *TDK'nin* ("te-de-ke-nin", *TDK'nın* veya *TDK'ya* yanlıştır!), *TBMM'ye*, *TÜBİTAK'tan*, *URL'yi*.
- Sayılara ve belirli tarihlere gelen ekler: *1985'te*, *2026'nın*, *29 Ekim'de*, *%25'i*.

### Kesme İşareti Kullanılmayan Yerler
- **Kurum, kuruluş, kurul, birleşim, oturum ve iş yeri adlarına** gelen ekler kesmeyle ayrılmaz:
  - Doğru: *Türk Dil Kurumuna*, *Türkiye Büyük Millet Meclisinde*, *Bakanlar Kurulundan*.
  - Yanlış: *Türk Dil Kurumu'na*, *TBMM Başkanlığı'na*.
- **Özel adlara getirilen yapım ekleri** (`-li, -siz, -cik, -gil, -ce/-ça` vb.) ve bunlardan sonra gelen çekim ekleri ayrılmaz:
  - Doğru: *Türkçenin*, *Türkçede*, *Ankaralılar*, *Avrupalılaşmak*, *Atatürkçülük*.
  - Yanlış: *Türkçe'nin*, *Türkçe'de*, *İngilizce'den*.
- **Sonunda nokta veya üs bulunan kısaltmalar:** *Dr.dan*, *vb.leri*, *cm³e*, *m²ye*.
- **Avrupa Birliği** tek istisna olarak kesmeyle ayrılır: *Avrupa Birliği'ne*.

---

## 3. Düzeltme İşareti (`^`)

TDK, düzeltme işaretini kaldırmamıştır. Aşağıdaki üç durumda kullanılır:
1. **Yazılışları aynı, anlamları ve söylenişleri farklı kelimeleri ayırmak için:**
   - `hâlâ` (henüz) / `hala` (babanın kız kardeşi)
   - `âdet` (gelenek) / `adet` (sayı)
   - `âlem` (dünya, evren) / `alem` (bayrak)
   - `kâr` (kazanç) / `kar` (yağış)
   - `âşık` (tutkun) / `aşık` (kemik)
2. **İnce `g, k, l` ünsüzlerinden sonra gelen `a, u` ünlülerini yumuşatmak için:** `kâğıt`, `dükkân`, `hikâye`, `rüzgâr`, `zekâ` (`yapay zekâ`), `tezgâh`, `kâbus`.
3. **Nispet `-î` ekini iyelik ve belirtme ekinden ayırmak için:** `askerî okul`, `resmî belge`, `dinî bayram`, `millî takım`, `tarihî yapı`.

---

## 4. Noktalama İşaretleri ve Yapay Zeka Hataları

### 4.1. Virgül (`,`) — Özellikle Kullanılmadığı 8 Yer
Virgül eş görevli ögeleri, sıralı cümleleri ve yüklemden uzak düşen özneyi ayırır. Ancak TDK'ye göre şu 8 yerde **kesinlikle virgül konmaz**:
1. **Bağlaçlardan önce ve sonra:** `ve`, `veya`, `yahut`, `ya da` bağlaçlarının önüne veya arkasına virgül konmaz.
   - Yanlış: *Metni tarar, ve raporlar.* (İngilizce Oxford comma aktarımı!)
   - Doğru: *Metni tarar ve raporlar.*
2. **Tekrarlı bağlaçların arasına/önüne/sonrasına:** `hem ... hem`, `ne ... ne`, `ya ... ya`, `ister ... ister`.
   - Doğru: *Ne zaman kaybeder ne de kalite düşer.*
3. **`-se / -sa` şart ekinden sonra:** *Dosya boşsa işlem durur.* (Koşuldan sonra virgül konmaz.)
4. **Tek zarf-fiil ekinden sonra:** *Sayfayı açıp hemen düzenledi.* (Ancak art arda birden fazla zarf-fiil sıralanıyorsa aralarına konabilir.)
5. **`de / da` bağlacından sonra:** *Bu yöntem de işe yarıyor.*
6. **İkilemelerin arasına:** *adım adım*, *yavaş yavaş*, *art arda*.
7. **Zaman/koşul anlamlı `mı / mi` ekinden sonra:** *Kayıt bitti mi bildirim gelir.*
8. **Tamlamalarda tamlayan ile tamlanan arasına:** *Güncel raporun özeti hazır.*

### 4.2. Uzun Çizgi (`—`) ve Kısa Çizgi (`-`)
- **Uzun çizgi (`—`)** TDK'ye göre **yalnızca satır başı konuşma (diyalog) çizgisidir**. İngilizce makale ve LLM çıktılarındaki gibi cümle ortasında dramatik ara cümle kurmak için kullanılması Türkçede en belirgin yapay zeka izidir.
  - AI Slop: *Bu araç yalnızca hataları bulmaz — aynı zamanda üslubunuzu dönüştürür.*
  - Doğal Türkçe: *Bu araç hataları bulur, cümleleri sadeleştirir.*
- **Orta tire (`–`)** yerine Türkçede aralıklar ve ilişkiler için **kısa çizgi (`-`)** kullanılır: `3-5 dakika`, `09.30-10.30`, `Ankara-İstanbul hattı`.

### 4.3. İki Nokta (`:`) ve Büyük/Küçük Harf Kuralı
- İki noktadan sonra **tam cümle** geliyorsa **büyük harfle**, yalnızca **örnekler veya kelime grupları** sıralanıyorsa **küçük harfle** başlanır.
  - Tam cümle: *Tek bir kural var: Kısa cümle daha hızlı okunur.*
  - Örnek listesi: *Üç bağlam desteklenir: arayüz, blog ve teknik belge.*
- **Yapay zeka uyarısı:** İki noktayı sürekli dramatik açılış aracı (*"En iyi yanı: tamamen ücretsiz."*) gibi kullanma; düz cümle kur.

### 4.4. Noktalı Virgül (`;`)
- Cümle içinde zaten virgülle ayrılmış takımları ayırmak veya özneyi diğer virgüllü ögelerden ayırt etmek için kullanılır. Basit iki cümleyi ayırmak için gerekmiyorsa nokta tercih edilir.

### 4.5. Nokta, Saat, Tarih, Sayı ve Yüzde Yazımı
- **Saat ve dakika arasına nokta konur, iki nokta değil:** `14.30` (TDK kuralı; dijital ekran saati dışında düz metinde `14:30` yerine `14.30` yazılır).
- **Yüzde işareti ile sayı arasında boşluk bırakılmaz:** `%25`, `%100` (`% 25` yanlıştır).
- **Sıra sayıları:** `2.` veya `2'nci` (aynı anda `2.'nci` yanlıştır).
- **Üleştirme sayıları yazıyla yazılır:** `ikişer`, `üçer` (`2'şer` yanlıştır).
- **Noktalama boşlukları:** Nokta, virgül, soru işareti, ünlem, iki nokta ve noktalı virgülden **önce boşluk bırakılmaz**, sonrasında tek boşluk bırakılır.

### 4.6. Tırnak İşareti (`" "`) ve Başlık Düzeni
- Doğrudan alıntılar ve vurgulanmak istenen terimler çift tırnak içine alınır; tırnak içinde yeni bir tırnak gerekirse tek tırnak (`' '`) kullanılır.
- **Başlıklarda İngilizce Title Case tuzağı:** Türkçede arayüz etiketleri, butonlar, alt başlıklar ve ekran görüntüsü başlıklarında *Her Kelimenin İlk Harfini Büyük Yazmak* yanlıştır. TDK cümle düzeni (yalnızca ilk kelime ve özel adlar büyük) veya resmi eser adlarında bağlaçlar küçük (`ve`, `ile`, `de`, `mi`) kalacak biçimde yazım uygulanır.
- **Türkçe `İ / i` ve `I / ı` harf dönüşümü:** Yazılım metinlerinde büyük/küçük harf dönüşümlerinde `i -> İ` ve `I -> ı` kuralına dikkat edilir (`ıstanbul` veya `INDIR` gibi bozulmalar engellenir).

---

## 5. Sık Karıştırılan Kelimeler ve TDK 12. Baskı Güncellemeleri

### 5.1. Sık Yanlış Yazılan Birleşik ve Ayrı Kelimeler

| Yanlış | Doğru (TDK) | Kural Notu |
| :--- | :--- | :--- |
| `herşey` | **her şey** | `şey` sözcüğü her zaman ayrı yazılır |
| `hiç bir` | **hiçbir** | Kalıplaşmış belirsizlik sıfatı bitişik |
| `bir çok` / `bir kaç` / `bir az` | **birçok** / **birkaç** / **biraz** | Kalıplaşmış bitişik yazım |
| `pekçok` | **pek çok** | Ayrı yazılır |
| `artarda` / `ard arda` | **art arda** | İkileme ayrı yazılır |
| `yanısıra` | **yanı sıra** | `sıra` ile kurulan birleşikler ayrı |
| `işbirliği` | **iş birliği** | Ses düşmesi veya anlam kayması yok, ayrı |
| `haftasonu` | **hafta sonu** | Ayrı yazılır |
| `anasayfa` | **ana sayfa** | Ayrı yazılır |
| `çevrimiçi` / `çevrimdışı` | **çevrim içi** / **çevrim dışı** | Bilişim terimleri ayrı yazılır |
| `alış veriş` | **alışveriş** | Kalıplaşmış bitişik |
| `farketmek` / `terketmek` / `haketmek` / `vaadetmek` / `arzetmek` | **fark etmek** / **terk etmek** / **hak etmek** / **vaat etmek** / **arz etmek** | Ses düşmesi veya türemesi yoksa yardımcı fiil ayrı yazılır (`hissetmek`, `affetmek`, `reddetmek` bitişiktir) |
| `hoşçakal` / `sağol` / `hoşgeldin` | **hoşça kal** / **sağ ol** / **hoş geldin** | Ayrı yazılır |
| `herkez` / `yanlız` / `yalnış` | **herkes** / **yalnız** / **yanlış** | Köken ve ses kuralı (`yalın-ız`, `yanıl-ış`) |
| `şarz` / `orjinal` / `süpriz` / `döküman` / `insiyatif` | **şarj** / **orijinal** / **sürpriz** / **doküman** / **inisiyatif** | TDK güncel imla |
| `şöför` / `malesef` / `tesbit` / `stajer` / `klavuz` | **şoför** / **maalesef** / **tespit** / **stajyer** / **kılavuz** | TDK güncel imla |

### 5.2. TDK 12. Baskı Güncel Yazım Değişiklikleri

| Eski Yazım | Güncel TDK (12. Baskı) |
| :--- | :--- |
| `unvan` | **ünvan** |
| `çiğ börek` | **çi börek** |
| `yeşilzeytin`, `yeşilbiber`, `yeşilsoğan` | **yeşil zeytin**, **yeşil biber**, **yeşil soğan** |
| `hasıraltı` | **hasır altı** |
| `kayyum` | **kayyım** |
| `Doğubeyazıt` | **Doğubayazıt** |
| `Marmara Ereğlisi` | **Marmaraereğlisi** |
| `yakan top` | **yakantop** |
| `pilili` | **pileli** |
| `yürük` | **yörük** |
| `horon vurmak` / `kümeden düşmek` / `boy bos` | **horon tepmek** / **küme düşmek** / **boy pos** |
