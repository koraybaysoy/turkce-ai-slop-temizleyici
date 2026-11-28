# Hızlı Başvuru: Türkçe AI Slop ve Çeviri Kokusu Kataloğu

Ayrıntılı EN + TR araştırma için: `docs/ai-slop-arastirma-en-tr.md`.

## Kesin Yasak Klişeler
- `benzersiz / eşsiz / unutulmaz / sürükleyici / kusursuz bir deneyim`
- `dünyasına adım at`, `dünyasına dal`, `evrenine adım at`, `kapılarını arala`, `derinlemesine dal`
- `sınırları zorla`, `bir üst seviyeye taşı`, `yeni bir boyut kazandır`, `yepyeni bir soluk`
- `oyunun kurallarını değiştir`, `devrim niteliğinde`, `çığır açan`, `dönüm noktası`, `bir kanıtı niteliğinde`, `zengin bir mozaik`
- `parmaklarının / parmaklarınızın ucunda`, `daha önce hiç olmadığı gibi`, `sınırsız olanaklar`
- `keşfetmeye hazır mısın(ız)`, `günümüzün hızla değişen`, `hızla gelişen dijital dünyada`
- `ayrıca belirtmek gerekir ki`, `unutulmamalıdır ki`, `göz ardı edilmemelidir`, `önem arz etmektedir`, `büyük bir öneme sahiptir`, `kritik/hayati bir rol oynuyor`

## Çeviri Kokusu (*Translationese*) ve Düzeltmeleri
- `günün sonunda` -> `sonuçta` veya tamamen sil
- `anlam ifade ediyor` -> `mantıklı / işe yarıyor`
- `sadece X değil, aynı zamanda Y` -> Doğrudan `Y` gerçeğini yaz
- `ister yeni başlayan ister uzman ol` -> Somut senaryo yaz
- `analiz gerçekleştirmek` -> `analiz etmek / incelemek`
- `katkı sağlamak` -> `katkıda bulunmak / katmak`
- `deneyim sunuyor / olanak tanıyor` -> doğrudan eylem fiili
- `tarafından gerçekleştirilmiştir / tasarlanmıştır / sunulmaktadır` -> etken çatı (`hazırladık`, `çalışır`)
- `geri iade` -> `iade`, `yaklaşık ... civarında` -> ikisinden biri

## Yapısal ve Ritim Tuzakları
- Üçlü soyut sıfat zinciri (*"hızlı, güvenilir ve yenilikçi"*) -> tek somut ölçüt ver.
- Mekanik geçiş tekrarı (`Ayrıca,`, `Bununla birlikte,`, `Öte yandan,`, `Ek olarak,`, `Dahası,`, `Sonuç olarak,`).
- Monoton cümle boyları (düşük burstiness) -> kısa (4-8 kelime) ve açıklamalı (14-22 kelime) cümleleri karıştır.
- Zorunlu özet kapanışı (*"Sonuç olarak..."*) ve sahte-derin aforizma bitişleri -> son somut fikirle bitir.
- Kalın-ilk madde şablonu yığını (`- **Başlık:** ...`) ve başlıklarda dekoratif emoji.
