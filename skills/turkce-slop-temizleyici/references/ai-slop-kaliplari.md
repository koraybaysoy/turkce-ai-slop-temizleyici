# Hızlı Başvuru: Türkçe AI Slop ve Düz Çeviri Kataloğu

Ayrıntılı EN + TR araştırma için: `docs/ai-slop-arastirma-en-tr.md`.

## Kesin Yasak Klişeler
- `benzersiz / eşsiz / unutulmaz / sürükleyici / kusursuz bir deneyim`
- `dünyasına adım at`, `dünyasına dal`, `evrenine adım at`, `kapılarını arala`, `derinlemesine dal`
- `sınırları zorla`, `bir üst seviyeye taşı`, `yeni bir boyut kazandır`, `yepyeni bir soluk`
- `oyunun kurallarını değiştir`, `devrim niteliğinde`, `çığır açan`, `dönüm noktası`, `bir kanıtı niteliğinde`, `zengin bir mozaik`
- `parmaklarının / parmaklarınızın ucunda`, `daha önce hiç olmadığı gibi`, `sınırsız olanaklar`
- `keşfetmeye hazır mısın(ız)`, `günümüzün hızla değişen`, `hızla gelişen dijital dünyada`
- `ayrıca belirtmek gerekir ki`, `unutulmamalıdır ki`, `göz ardı edilmemelidir`, `önem arz etmektedir`, `büyük bir öneme sahiptir`, `kritik/hayati bir rol oynuyor`

## Düz Çeviri Kalıpları ve Doğal Karşılıkları
- `günün sonunda` -> `sonuçta` veya tamamen sil
- `anlam ifade ediyor` -> `mantıklı / işe yarıyor`
- `sadece X değil, aynı zamanda Y` -> Doğrudan `Y` gerçeğini yaz
- `ister yeni başlayan ister uzman ol` -> Somut senaryo yaz
- `analiz gerçekleştirmek` -> `analiz etmek / incelemek`
- `katkı sağlamak` -> `katkıda bulunmak / katmak`
- `deneyim sunuyor / olanak tanıyor` -> doğrudan eylem fiili
- `tarafından gerçekleştirilmiştir / tasarlanmıştır / sunulmaktadır` -> etken çatı (`hazırladık`, `çalışır`)
- `geri iade` -> `iade`, `yaklaşık ... civarında` -> ikisinden biri
- **Yazılım / Ürün / SEO Düz Çevirileri:**
  - `çeviri kokusu` -> `düz çeviri`
  - `üst sağdaki / alt solda` -> `sağ üstteki / sol altta`
  - `doğal destek` -> `hazır / yerleşik destek`
  - `arama niyeti kümeleri` -> `arama amacına göre gruplanmış kelimeler`
  - `artımlı revizyon` -> `adım adım düzeltme`
  - `yüzer menü` -> `metnin üstünde açılan küçük menü`
  - `keşif yolu` -> `dosya yolu`
  - `alarmı üretir` -> `uyarır`
  - `sorunsuz entegrasyon` -> `ek ayar gerekmeden bağlanır`

## Yapısal ve Ritim Tuzakları
- Üçlü soyut sıfat zinciri (*"hızlı, güvenilir ve yenilikçi"*) -> tek somut ölçüt ver.
- Mekanik geçiş açılışları (`Öte yandan,`, `Bununla birlikte,`, `Bunun yanı sıra,`, `Sonuç olarak,`, `Özetlemek gerekirse,`) -> tek kullanımda bile sadeleştir veya bağlaçsız aç.
- Dev sıfat-fiil zinciri (35+ kelimelik tek cümlede 3+ `-en/-an` ortacı) -> 2-3 kısa ve net cümleye böl.
- Parantez içi İngilizce karşılık yığılması (3+ kez `(*burstiness*)`, `(*search intent*)`) -> yalnızca zorunlu teknik terimleri bırak.
- Noktalı virgül (`;`) kaçışı (uzun tire yerine kısa cümleleri `;` ile soğuk bağlamak) -> `ve`, virgül veya nokta ile iki net cümle kur.
- Aynı cümle içi kelime/sıfat tekrarı (*"Türkçe metinlerdeki ... akıcı Türkçe metin"*) -> ikinci tekrarı sil.
- Sıkışık kısaltma tamlaması (`TDK yazım hataları`) ve ağır resmi bağlayıcılar (`çerçevesindeki`, `doğrultusunda`, `bazında`) -> `TDK kurallarına göre yazım hataları` gibi açık ve hafif Türkçe kur.
- İlk cümlede okurun tanımadığı içeriden ürün jargonu (`kilitlediğin...`) -> önce işlevi sade dille anlat.
- Tekdüze cümle boyları -> kısa (4-8 kelime) ve açıklamalı (14-22 kelime) cümleleri karıştır.
- Zorunlu özet kapanışı (*"Sonuç olarak..."*) ve sahte-derin aforizma bitişleri -> son somut fikirle bitir.
- Kalın-ilk madde şablonu yığını (`- **Başlık:** ...`) ve başlıklarda dekoratif emoji.
