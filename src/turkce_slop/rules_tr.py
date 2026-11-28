"""TDK yazım/noktalama ve EN/TR AI slop kural bankası.

Tüm kurallar docs/ altındaki araştırma belgelerinden türetilmiştir.
Metin eşleştirmeleri 1:1 uzunluk koruyan tr_lower() üzerinden yürütülür.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class PhraseRule:
    """Sabit söz öbeği tabanlı AI slop veya düz çeviri kuralı."""

    phrase: str
    category: str  # ai_cliche | translationese
    severity: str  # error | warning
    penalty: int
    suggestion: str
    rule_ref: str


@dataclass(frozen=True)
class RegexRule:
    """Düzenli ifade tabanlı yapısal veya bağlam kuralı."""

    code: str
    category: str
    severity: str
    penalty: int
    message: str
    suggestion: str
    pattern: re.Pattern[str]
    rule_ref: str
    contexts: tuple[str, ...] = ()  # Boşsa tüm bağlamlarda geçerli


@dataclass(frozen=True)
class SpellingRule:
    """Kesin TDK yazım hatası veya 12. baskı sözlük güncellemesi."""

    wrong: str
    correct: str
    severity: str  # error | warning
    penalty: int
    reason: str
    auto_fixable: bool = True
    rule_ref: str = "docs/turkce-dil-ve-noktalama-kurallari.md"


# ==============================================================================
# 1. TÜRKÇE AI SLOP KLİŞELERİ & ŞİŞİRME SÖZLÜĞÜ
# ==============================================================================

AI_CLICHE_RULES: tuple[PhraseRule, ...] = (
    # Deneyim ve yolculuk şişirmeleri
    PhraseRule("benzersiz bir deneyim", "ai_cliche", "error", 12, "Soyut 'deneyim' yerine ürünün somut sonucunu yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("eşsiz bir deneyim", "ai_cliche", "error", 12, "Boş sıfatı sil, kullanıcının eline ne geçtiğini yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("unutulmaz bir deneyim", "ai_cliche", "error", 12, "Övgüyü çıkar, somut özellik veya örnek ver.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("sürükleyici bir deneyim", "ai_cliche", "error", 12, "Somut akışı veya mekaniği anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kusursuz bir deneyim", "ai_cliche", "error", 12, "Abartıyı at, hız veya kolaylığı sayıyla göster.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("sorunsuz bir deneyim", "ai_cliche", "warning", 8, "'Seamless experience' çevirisi; somut faydayı yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("sürükleyici bir yolculuk", "ai_cliche", "error", 12, "Klişe metaforu çıkar, doğrudan ne olduğunu anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("unutulmaz bir macera", "ai_cliche", "error", 11, "Jenerik reklam klişesi; somut farkı yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("dünyasına adım at", "ai_cliche", "error", 12, "'Step into the world of' çevirisi; doğrudan eylem yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("dünyasına dal", "ai_cliche", "error", 12, "'Dive into the world' çevirisi; düz fiil seç.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("evrenine adım at", "ai_cliche", "error", 12, "Yapay tanıtım kalıbı; somut giriş kur.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kapılarını arala", "ai_cliche", "error", 10, "Klişe metafor; doğrudan ne açıldığını/sağlandığını yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kapılarını aralıyor", "ai_cliche", "error", 10, "Klişe metaforu sil, net etken fiil kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("derinlemesine dal", "ai_cliche", "error", 12, "'Delve / dive deep' çevirisi; doğrudan konuyu anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("derinlemesine incele", "ai_cliche", "warning", 7, "'Delve into' kalıbı; 'incele' veya doğrudan bulguyu yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("yolculuğa çık", "ai_cliche", "warning", 8, "Gerçek seyahat değilse klişe yolculuk metaforunu kaldır.", "docs/ai-slop-arastirma-en-tr.md"),
    # Abartılı sembolizm ve üstünlük klişeleri
    PhraseRule("sınırları zorla", "ai_cliche", "error", 11, "Boş reklam sloganı; somut ölçüt veya mekanik yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("bir üst seviyeye taşı", "ai_cliche", "error", 12, "'Take to the next level' çevirisi; somut kazanımı yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("üst seviyeye taşı", "ai_cliche", "error", 12, "Somut olarak neyin hızlandığını veya iyileştiğini yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("yeni bir boyut kazandır", "ai_cliche", "error", 11, "Soyut şişirme; neyin değiştiğini doğrudan söyle.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("yepyeni bir soluk", "ai_cliche", "error", 11, "Klişe övgü; somut yeniliği adıyla yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("oyunun kurallarını değiştir", "ai_cliche", "error", 12, "'Game-changer' çevirisi; ölçülebilir farkı belirt.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("devrim niteliğinde", "ai_cliche", "error", 12, "Abartılı sıfat; gerçek yeniliği kanıtıyla anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("çığır açan", "ai_cliche", "error", 11, "Şişirilmiş sembolizm; somut sonucu göster.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("ezber bozan", "ai_cliche", "warning", 8, "Klişe pazarlama sıfatı; neyin farklı olduğunu yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("dönüm noktası", "ai_cliche", "warning", 7, "'Pivotal moment / watershed' kalıbı; olguyu sade anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("bir kanıtı niteliğinde", "ai_cliche", "error", 11, "'Stands as a testament' çevirisi; gerçeği doğrudan yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("canlı bir kanıtı", "ai_cliche", "error", 11, "'Living testament' çevirisi; doğrudan örneği ver.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("zengin bir mozaik", "ai_cliche", "error", 12, "'Rich tapestry' çevirisi; somut ögeleri listele.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("karmaşık bir doku", "ai_cliche", "error", 11, "'Intricate tapestry' çevirisi; açıkça ne olduğunu yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("ışık tutuyor", "ai_cliche", "warning", 7, "'Sheds light on' klişesi; doğrudan neyi açıkladığını yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("ışık tutmak", "ai_cliche", "warning", 7, "'Shed light on' yerine 'açıklamak' veya 'göstermek'.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("parmaklarının ucunda", "ai_cliche", "error", 11, "'At your fingertips' çevirisi; 'tek ekranda / hemen aç'.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("parmaklarınızın ucunda", "ai_cliche", "error", 11, "'At your fingertips' çevirisi; doğrudan erişim biçimini yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("daha önce hiç olmadığı gibi", "ai_cliche", "error", 12, "'Like never before' çevirisi; sil ve somut özelliği yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("sınırsız olanaklar", "ai_cliche", "error", 11, "'Endless possibilities' çevirisi; somut örnek ver.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("keşfetmeye hazır mısın", "ai_cliche", "error", 12, "Klişe retorik soru; doğrudan fayda cümlesiyle aç.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("keşfetmeye hazır mısınız", "ai_cliche", "error", 12, "Klişe retorik soru; doğrudan faydayla başla.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("maceraya hazır mısın", "ai_cliche", "error", 12, "Klişe açılış sorusu; somut eylemi yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("maceraya hazır mısınız", "ai_cliche", "error", 12, "Klişe açılış sorusu; somut eylemi yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("büyüleyici", "ai_cliche", "warning", 7, "Boş övgü sıfatı; neyin neden dikkat çektiğini göster.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kusursuz", "ai_cliche", "warning", 7, "Abartılı sıfat; somut ölçüt veya özellik kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("vazgeçilmez bir", "ai_cliche", "warning", 7, "İddiayı sıfatla değil, kullanım örneğiyle göster.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("son teknoloji", "ai_cliche", "warning", 7, "'Cutting-edge' çevirisi; kullanılan gerçek teknolojiyi yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    # Klişe girişler ve akademik/robotik dolgu
    PhraseRule("günümüzün hızla değişen", "ai_cliche", "error", 14, "'In today's fast-paced world' klişesi; tamamen sil, konuya gir.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("hızla gelişen dijital dünyada", "ai_cliche", "error", 14, "Isınma klişesi; ilk cümlede doğrudan meseleye başla.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("hızla değişen dünyada", "ai_cliche", "error", 13, "Jenerik giriş cümlesi; silip asıl fikri öne çek.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("dijital dünyada", "ai_cliche", "warning", 7, "Genel dolgu girişi; spesifik alanı adıyla yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("dijital çağda", "ai_cliche", "warning", 7, "Genel dolgu girişi; somut bağlamı yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("ayrıca belirtmek gerekir ki", "ai_cliche", "error", 11, "Dolgu girişi kes, asıl cümleyi doğrudan yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("unutulmamalıdır ki", "ai_cliche", "error", 11, "Okura ne düşüneceğini dikte etme; olguyu doğrudan yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("göz ardı edilmemelidir", "ai_cliche", "error", 10, "Dolgu kalıbı sil, doğrudan nedeni söyle.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("göz ardı etmemek gerekir", "ai_cliche", "error", 10, "Dolgu kalıbı sil, asıl noktayı doğrudan ver.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("büyük bir öneme sahiptir", "ai_cliche", "error", 10, "Şişirilmiş ifade; neden önemli olduğunu somut sonuçla göster.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("önem arz etmektedir", "ai_cliche", "error", 11, "Bürokratik dolgu; 'önemli' yerine somut etkiyi yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("önem arz ediyor", "ai_cliche", "error", 10, "Gereksiz ağırlık; somut sonucu doğrudan söyle.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kritik bir rol oyna", "ai_cliche", "error", 11, "'Plays a crucial role' çevirisi; tam olarak ne yaptığını yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("hayati bir rol oyna", "ai_cliche", "error", 11, "'Plays a vital role' çevirisi; somut etkiyi fiille anlat.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kilit bir rol oyna", "ai_cliche", "error", 10, "'Plays a key role' çevirisi; doğrudan işlevini yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("şüphesiz ki", "ai_cliche", "warning", 6, "Boş vurgu zarfı; kanıt zaten açıksa sil.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("bu bağlamda", "ai_cliche", "warning", 7, "Akademik/LLM geçiş klişesi; sil veya 'bu yüzden' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("özetlemek gerekirse", "ai_cliche", "warning", 8, "Zorunlu özet kapanışı; okur metni az önce okudu, somut kapanış yap.", "docs/ai-slop-arastirma-en-tr.md"),
)


# ==============================================================================
# 2. DÜZ ÇEVİRİ (TRANSLATIONESE) & YARDIMCI FİİL TEMBELLİĞİ
# ==============================================================================

TRANSLATIONESE_RULES: tuple[PhraseRule, ...] = (
    PhraseRule("günün sonunda", "translationese", "error", 11, "'At the end of the day' birebir çevirisi; 'sonuçta' de veya sil.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("anlam ifade ediyor", "translationese", "error", 10, "'Makes sense' çevirisi; 'mantıklı', 'yerinde' veya 'işe yarıyor'.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("anlam ifade eder", "translationese", "error", 10, "'Makes sense' çevirisi; 'mantıklıdır' veya doğrudan açıkla.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("deneyim sunuyor", "translationese", "error", 10, "Soyut yüklem; doğrudan eylem fiili kullan ('hesaplar', 'kaydeder').", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("deneyimi sunuyor", "translationese", "error", 10, "Soyut yüklem yerine ürünün yaptığı işi yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("deneyim sunar", "translationese", "error", 10, "Soyut yüklem yerine doğrudan somut fiil kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("olanak tanıyor", "translationese", "warning", 7, "'Allows you to' çevirisi; doğrudan fiil kur ('yapabilirsin', 'sağlar').", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("olanak tanır", "translationese", "warning", 7, "Gereksiz yardımcı fiil; eylemi doğrudan yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("imkân sağlıyor", "translationese", "warning", 7, "Dolaylı anlatım; doğrudan eylem fiiline indirge.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("imkan sağlıyor", "translationese", "warning", 7, "Dolaylı anlatım; doğrudan eylem fiiline indirge.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("analiz gerçekleştir", "translationese", "error", 9, "Yardımcı fiil şişirmesi; 'analiz et' veya 'incele' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("ziyaret gerçekleştir", "translationese", "error", 9, "'Ziyaret et' veya 'git' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("katkı sağla", "translationese", "warning", 6, "Doğal Türkçe: 'katkıda bulun' veya 'kat'.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("oluşturulmasını sağla", "translationese", "warning", 7, "Zincirleme yardımcı fiil; doğrudan 'oluştur' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kullanımını sağla", "translationese", "warning", 7, "Zincirleme yapı; doğrudan 'kullan' veya 'kullandır'.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("karar alma sürecini", "translationese", "warning", 6, "'Decision-making process' çevirisi; çoğu zaman sadece 'karar vermeyi' yeterli.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("söz konusu olduğunda", "translationese", "warning", 6, "'When it comes to' çevirisi; doğrudan özneyi yaz ('... için / ...da').", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("geri iade", "translationese", "error", 9, "Anlatım bozukluğu ('iade' zaten geri verme demektir); yalnızca 'iade' yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("birebir aynı", "translationese", "warning", 6, "Gereksiz pekiştirme; bağlama göre 'birebir' veya 'aynı' yeterli.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("bir fark yarat", "translationese", "warning", 7, "'Make a difference' çevirisi; neyin nasıl değiştiğini somut söyle.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("uzmanlar hemfikir", "translationese", "error", 10, "Belirsiz atıf (weasel words); kaynağı adıyla ver veya sil.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("araştırmalar gösteriyor ki", "translationese", "warning", 8, "Kaynak adı olmadan genel atıf yapma; hangi araştırma olduğunu belirt.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("birçok uzman", "translationese", "warning", 7, "Belirsiz atıf; gerçek isim/kurum ver veya doğrudan iddiayı savun.", "docs/ai-slop-arastirma-en-tr.md"),
    # Yazılım, ürün ve içerik düz çevirileri (dogfooding ile eklenen gerçek LLM izleri)
    PhraseRule("çeviri kokusu", "translationese", "warning", 6, "'Translationese' için yapay tamlama; 'düz çeviri' veya 'çeviri dili' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("çeviri kokulu", "translationese", "warning", 6, "Yapay sıfat; 'düz çeviri gibi duran' veya 'çeviri kokan' yerine 'düz çeviri' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("doğal destek", "translationese", "warning", 7, "'Native support' düz çevirisi; 'hazır', 'doğrudan çalışır' veya 'yerleşik destek' kullan.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("arama niyeti küme", "translationese", "warning", 8, "'Search intent clusters' düz çevirisi; 'arama amacına göre gruplanmış kelimeler' veya 'soru ve karşılaştırma kalıpları' yaz.", "docs/turkce-seo-keyword-rehberi.md"),
    PhraseRule("artımlı revizyon", "translationese", "warning", 7, "'Incremental revision' düz çevirisi; 'adım adım düzeltme' veya 'tur tur revize etme' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("artımlı olarak", "translationese", "warning", 6, "'Incrementally' düz çevirisi; 'adım adım' veya 'parça parça' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("yüzer menü", "translationese", "warning", 6, "'Floating menu' düz çevirisi; 'metnin üstünde açılan küçük menü' veya 'açılır menü' yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("yüzer bubble", "translationese", "warning", 6, "'Floating BubbleMenu' düz çevirisi; 'seçimin üstünde açılan küçük menü' yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("yüzer çubuk", "translationese", "warning", 6, "'Floating bar' düz çevirisi; 'açılır araç çubuğu' yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("keşif yolu", "translationese", "warning", 6, "'Discovery path' düz çevirisi; 'dosya yolu' veya 'kurulum yolu' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kanıtlı dil desen", "translationese", "warning", 7, "'Evidence-backed language patterns' düz çevirisi; 'somut yazım kuralları' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("alarmı üret", "translationese", "warning", 6, "'Raises an alert' düz çevirisi; 'uyarır' veya 'uyarı verir' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("organik görünürlü", "translationese", "warning", 6, "'Organic visibility' düz çevirisi; 'arama sıralaması' veya 'aramalarda görünürlük' yaz.", "docs/turkce-seo-keyword-rehberi.md"),
    PhraseRule("sorunsuz entegrasyon", "translationese", "warning", 7, "'Seamless integration' düz çevirisi; 'ek ayar gerekmeden bağlanır' yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kesintisiz entegrasyon", "translationese", "warning", 7, "'Seamless integration' düz çevirisi; nasıl bağlandığını somut söyle.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kullanıcı deneyimini artır", "translationese", "warning", 7, "'Improve user experience' soyut kalıbı; neyin hızlandığını veya kolaylaştığını yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("kullanıcı deneyimini geliştir", "translationese", "warning", 7, "Soyut UX klişesi; somut ekran veya süre kazanımını yaz.", "docs/yazim-stilleri-ve-baglamlar.md"),
    PhraseRule("verimliliği artır", "translationese", "warning", 6, "'Boost efficiency' soyut klişesi; somut zaman veya adım tasarrufunu yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("üretkenliği artır", "translationese", "warning", 6, "'Boost productivity' soyut klişesi; hangi işin ne kadar kısaldığını yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("zaman ve emek tasarrufu", "translationese", "warning", 7, "'Save time and effort' klişesi; gerçek süreyi sayıyla ver.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("kapsamlı bir çözüm", "ai_cliche", "warning", 7, "'Comprehensive solution' şişirmesi; neleri yaptığını doğrudan sırala.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("uçtan uca çözüm", "ai_cliche", "warning", 7, "'End-to-end solution' klişesi; baştan sona adımları somut yaz.", "docs/ai-slop-arastirma-en-tr.md"),
    PhraseRule("güçlü özellikler", "ai_cliche", "warning", 6, "'Powerful features' boş övgüsü; doğrudan özellikleri yaz.", "docs/ai-slop-arastirma-en-tr.md"),
)

# İngilizce yön sırasından sızan (top-right -> üst sağ) kesin otomatik düzeltmeler
DIRECTION_ORDER_RULES: tuple[SpellingRule, ...] = (
    SpellingRule("üst sağdaki", "sağ üstteki", "warning", 6, "Türkçede yön önce gelir ('top-right' -> 'sağ üstteki').", auto_fixable=True),
    SpellingRule("üst sağda", "sağ üstte", "warning", 6, "Türkçede yön önce gelir ('top-right' -> 'sağ üstte').", auto_fixable=True),
    SpellingRule("üst sağ", "sağ üst", "warning", 6, "Türkçede yön önce gelir ('top-right' -> 'sağ üst').", auto_fixable=True),
    SpellingRule("üst soldaki", "sol üstteki", "warning", 6, "Türkçede yön önce gelir ('top-left' -> 'sol üstteki').", auto_fixable=True),
    SpellingRule("üst solda", "sol üstte", "warning", 6, "Türkçede yön önce gelir ('top-left' -> 'sol üstte').", auto_fixable=True),
    SpellingRule("üst sol", "sol üst", "warning", 6, "Türkçede yön önce gelir ('top-left' -> 'sol üst').", auto_fixable=True),
    SpellingRule("alt sağdaki", "sağ alttaki", "warning", 6, "Türkçede yön önce gelir ('bottom-right' -> 'sağ alttaki').", auto_fixable=True),
    SpellingRule("alt sağda", "sağ altta", "warning", 6, "Türkçede yön önce gelir ('bottom-right' -> 'sağ altta').", auto_fixable=True),
    SpellingRule("alt sağ", "sağ alt", "warning", 6, "Türkçede yön önce gelir ('bottom-right' -> 'sağ alt').", auto_fixable=True),
    SpellingRule("alt soldaki", "sol alttaki", "warning", 6, "Türkçede yön önce gelir ('bottom-left' -> 'sol alttaki').", auto_fixable=True),
    SpellingRule("alt solda", "sol altta", "warning", 6, "Türkçede yön önce gelir ('bottom-left' -> 'sol altta').", auto_fixable=True),
    SpellingRule("alt sol", "sol alt", "warning", 6, "Türkçede yön önce gelir ('bottom-left' -> 'sol alt').", auto_fixable=True),
)

# Tek kullanımda bile satır içi vurgulanacak yüksek sinyalli AI geçiş açılışları
STRONG_AI_TRANSITION_RE = re.compile(
    r"(?:^|(?<=[.!?])\s+|\n)\s*(öte\s+yandan|bununla\s+birlikte|bunun\s+yanı\s+sıra|sonuç\s+olarak|özetlemek\s+gerekirse|bu\s+bağlamda|nihayetinde)\b\s*,?"
)


# ==============================================================================
# 3. YAPISAL & BAĞLAMSAL AI SLOP DESENLERİ (REGEX)
# ==============================================================================

STRUCTURAL_REGEX_RULES: tuple[RegexRule, ...] = (
    RegexRule(
        code="BINARY_CONTRAST",
        category="structure",
        severity="error",
        penalty=12,
        message="İkili zıtlık AI kalıbı ('sadece/yalnızca X değil, aynı zamanda Y').",
        suggestion="X'i reddedip dramatize etmek yerine doğrudan Y gerçeğini sade biçimde söyle.",
        pattern=re.compile(r"\b(?:sadece|yalnızca)\b[^.!?\n]{2,80}\bdeğil\s*[,;]?\s*aynı\s+zamanda\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="NEGATIVE_PARALLELISM",
        category="structure",
        severity="warning",
        penalty=9,
        message="Olumsuz paralellik AI kalıbı ('bu bir X değil, Y' / 'mesele X değil, Y').",
        suggestion="Doğrudan asıl iddiayı (Y) kur; yapay karşıtlık ritmini kaldır.",
        pattern=re.compile(r"\b(?:mesele|sorun|konu|bu)\b[^.!?\n]{1,45}\bdeğil\s*[.;,]\s*(?:asıl|gerçek|bu\s+bir|mesele|tam\s+aksine)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="CLICHE_AUDIENCE_PAIR",
        category="structure",
        severity="error",
        penalty=11,
        message="Klişe hedef kitle kalıbı ('ister yeni başlayan ... ister uzman/profesyonel').",
        suggestion="Herkese hitap eden kalıp yerine somut bir kullanım senaryosu ver.",
        pattern=re.compile(r"\bister\s+(?:yeni\s+başlayan|acemi|amatör)\b[^.!?\n]{2,55}\bister\s+(?:uzman|profesyonel|usta|deneyimli)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="RULE_OF_THREE_ADJECTIVES",
        category="structure",
        severity="warning",
        penalty=8,
        message="Üçlü AI sıfat zinciri (Rule of Three) tespit edildi.",
        suggestion="Üç soyut sıfatı peş peşe dizmek yerine tek bir somut özellik veya ölçü ver.",
        pattern=re.compile(
            r"\b(?:hızlı|güvenilir|yenilikçi|verimli|etkili|sürdürülebilir|modern|esnek|güçlü|akıllı|kolay|yaratıcı|dinamik|kapsamlı|kusursuz|şeffaf|ölçeklenebilir)"
            r"\s*,\s*"
            r"(?:hızlı|güvenilir|yenilikçi|verimli|etkili|sürdürülebilir|modern|esnek|güçlü|akıllı|kolay|yaratıcı|dinamik|kapsamlı|kusursuz|şeffaf|ölçeklenebilir)"
            r"\s+ve\s+"
            r"(?:hızlı|güvenilir|yenilikçi|verimli|etkili|sürdürülebilir|modern|esnek|güçlü|akıllı|kolay|yaratıcı|dinamik|kapsamlı|kusursuz|şeffaf|ölçeklenebilir)\b"
        ),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="BUREAUCRATIC_PASSIVE",
        category="translationese",
        severity="warning",
        penalty=7,
        message="Yapay edilgen / bürokratik yüklem kullanımı.",
        suggestion="Etken ve canlı Türkçe fiil seç (örn. 'tasarlanmıştır' -> 'hazırladık', 'sunulmaktadır' -> 'sunar').",
        pattern=re.compile(r"\b(?:tasarlanmıştır|geliştirilmiştir|sunulmaktadır|hazırlanmıştır|hedeflenmektedir|amaçlanmaktadır|gerçekleştirilmektedir|gerçekleştirilmiştir|sağlanmaktadır|sağlanmıştır)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="TARAFINDAN_PASSIVE",
        category="translationese",
        severity="warning",
        penalty=7,
        message="'... tarafından [edilgen fiil]' düz çeviri kalıbı.",
        suggestion="Özneyi başa alıp etken cümle kur ('Sistem tarafından silindi' -> 'Sistem sildi').",
        pattern=re.compile(r"\btarafından\s+[a-zçğıöşü]{3,}(?:ıldı|ildi|uldu|üldü|ılmıştır|ilmiştir|ulmuştur|ülmüştür|ılmaktadır|ilmektedir|ılan|ilen|ulan|ülen)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="DOUBLE_APPROXIMATION",
        category="translationese",
        severity="error",
        penalty=8,
        message="Anlatım bozukluğu: 'yaklaşık' ve 'civarında/kadar' birlikte kullanılmış.",
        suggestion="İkisinden yalnızca birini kullan ('yaklaşık 5 dakika' veya '5 dakika kadar').",
        pattern=re.compile(r"\byaklaşık\s+[^.!?\n]{1,30}\b(?:civarında|dolaylarında|kadar)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="SELF_ANSWERED_RHETORIC",
        category="structure",
        severity="warning",
        penalty=8,
        message="Kendi kendine sorulan yapay retorik kalıp ('Peki neden? Çünkü...').",
        suggestion="Soruyu kesip doğrudan nedeni tek cümlede yaz.",
        pattern=re.compile(r"\bpeki\s+(?:bu\s+)?neden(?:\s+önemli)?\s*\?\s*(?:çünkü|cevap\s+basit)\b"),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="SOCIAL_CLICKBAIT_HOOK",
        category="context_rule",
        severity="error",
        penalty=11,
        message="Sosyal medya AI kanca klişesi tespit edildi.",
        suggestion="Yapay merak tuzağını sil; ilk cümlede doğrudan somut deneyimi veya veriyi paylaş.",
        pattern=re.compile(r"(?:bunu\s+kimse\s+konuşmuyor|işte\s+bilmeniz\s+gereken|çoğu\s+kişinin\s+kaçırdığı|kimsenin\s+söylemediği|sonuna\s+kadar\s+okuyun)"),
        rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        contexts=("sosyal", "blog", "pazarlama"),
    ),
    RegexRule(
        code="UI_BLAMING_ERROR",
        category="context_rule",
        severity="error",
        penalty=12,
        message="UI hata mesajında kullanıcıyı suçlayan dil tespit edildi.",
        suggestion="Suçlama yerine çözümü göster (örn. 'Geçersiz şifre girdiniz' -> 'Şifre en az 8 karakter olmalı').",
        pattern=re.compile(r"\b(?:geçersiz\s+\w+\s+girdiniz|hatalı\s+giriş\s+yaptınız|yanlış\s+\w+\s+girdiniz|lütfen\s+doğru\s+\w+\s+giriniz)\b"),
        rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        contexts=("ui",),
    ),
    RegexRule(
        code="UI_DOUBLE_NEGATIVE",
        category="context_rule",
        severity="error",
        penalty=12,
        message="Arayüz metninde kafa karıştıran çift olumsuzluk tespit edildi.",
        suggestion="Olumlu ve tek anlamlı bir ifade kur ('Bildirimleri açık tut').",
        pattern=re.compile(r"\b\w+(?:mamayı|memeyi)\s+(?:kapat|iptal|devre\s+dışı|etme|istemiyor)\w*"),
        rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        contexts=("ui",),
    ),
    RegexRule(
        code="CORPORATE_OLD_BUREAUCRACY",
        category="context_rule",
        severity="warning",
        penalty=8,
        message="Eski bürokratik kalıp; metni soğuk ve ağırlaştırıyor.",
        suggestion="Duru, etken ve net bir kurumsal Türkçe seç.",
        pattern=re.compile(r"\b(?:hususunda\s+gereğini|bilgilerinize\s+arz\s+olunur|tarafımızca\s+değerlendirilmeye|işbu\s+belge)\b"),
        rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        contexts=("kurumsal", "genel"),
    ),
    RegexRule(
        code="COMPRESSED_NOUN_STACK",
        category="translationese",
        severity="warning",
        penalty=5,
        message="Sıkışık kısaltma tamlaması anlam kayması yaratabilir (örn. 'TDK yazım hataları').",
        suggestion="Kurum veya standartla ilişkiyi açık kur ('TDK kurallarına göre yazım hataları' veya 'TDK'ye aykırı yazım hataları').",
        pattern=re.compile(
            r"\b(?:tdk|gdpr|kvkk|iso|w3c|wcag)\s+(?:yazım|imla|noktalama|uyum|erişilebilirlik|güvenlik)\s+hata"
        ),
        rule_ref="docs/ai-slop-arastirma-en-tr.md",
    ),
    RegexRule(
        code="FORMAL_FILLER_CONNECTOR",
        category="translationese",
        severity="info",
        penalty=4,
        message="Resmi/rapor tonu veren ağır bağlama sözcüğü tespit edildi.",
        suggestion="Daha hafif ve doğrudan bir Türkçe karşılık seç ('çerçevesinde/doğrultusunda' -> 'göre', 'bazında' -> sadeleştir).",
        pattern=re.compile(
            r"\b(?:çerçevesinde(?:ki)?|doğrultusunda(?:ki)?|nezdinde(?:ki)?|mahiyetinde(?:ki)?|bazında(?:ki)?)\b"
        ),
        rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        contexts=("ui", "pazarlama", "sosyal", "blog", "teknik"),
    ),
)

ROBOTIC_TRANSITION_OPENERS: frozenset[str] = frozenset({
    "ayrıca",
    "bununla",
    "öte",
    "ek",
    "dahası",
    "sonuç",
    "dolayısıyla",
    "nihayetinde",
    "özetle",
    "özetlemek",
})


# ==============================================================================
# 4. TDK YAZIM KURALLARI VE 12. BASKI SÖZLÜK TABLOSU
# ==============================================================================

TDK_SPELLING_RULES: tuple[SpellingRule, ...] = (
    # Kesin bağlaç / ek / ayrı-bitişik yazım hataları
    SpellingRule("yada", "ya da", "error", 10, "'ya da' bağlacı her zaman ayrı yazılır."),
    SpellingRule("hemde", "hem de", "error", 10, "'hem de' bağlacı her zaman ayrı yazılır."),
    SpellingRule("herşey", "her şey", "error", 10, "'şey' sözcüğü her zaman ayrı yazılır."),
    SpellingRule("herşeyi", "her şeyi", "error", 10, "'şey' sözcüğü her zaman ayrı yazılır."),
    SpellingRule("herşeyin", "her şeyin", "error", 10, "'şey' sözcüğü her zaman ayrı yazılır."),
    SpellingRule("herşeyde", "her şeyde", "error", 10, "'şey' sözcüğü her zaman ayrı yazılır."),
    SpellingRule("hiç bir", "hiçbir", "error", 10, "'hiçbir' her zaman bitişik yazılır."),
    SpellingRule("bir çok", "birçok", "error", 9, "'birçok' her zaman bitişik yazılır."),
    SpellingRule("bir kaç", "birkaç", "error", 9, "'birkaç' her zaman bitişik yazılır."),
    SpellingRule("pekçok", "pek çok", "error", 9, "'pek çok' her zaman ayrı yazılır."),
    SpellingRule("artarda", "art arda", "error", 9, "'art arda' ikilemesi ayrı yazılır."),
    SpellingRule("ard arda", "art arda", "error", 9, "TDK doğru yazımı 'art arda'dır."),
    SpellingRule("yanısıra", "yanı sıra", "error", 9, "'yanı sıra' ayrı yazılır."),
    SpellingRule("işbirliği", "iş birliği", "error", 8, "TDK'ye göre 'iş birliği' ayrı yazılır."),
    SpellingRule("haftasonu", "hafta sonu", "error", 8, "TDK'ye göre 'hafta sonu' ayrı yazılır."),
    SpellingRule("haftaiçi", "hafta içi", "error", 8, "TDK'ye göre 'hafta içi' ayrı yazılır."),
    SpellingRule("anasayfa", "ana sayfa", "warning", 6, "TDK'ye göre 'ana sayfa' ayrı yazılır."),
    SpellingRule("çevrimiçi", "çevrim içi", "warning", 6, "TDK'ye göre 'çevrim içi' ayrı yazılır."),
    SpellingRule("çevrimdışı", "çevrim dışı", "warning", 6, "TDK'ye göre 'çevrim dışı' ayrı yazılır."),
    SpellingRule("alış veriş", "alışveriş", "error", 8, "'alışveriş' bitişik yazılır."),
    SpellingRule("hoşçakal", "hoşça kal", "error", 8, "'hoşça kal' ayrı yazılır."),
    SpellingRule("hoşgeldin", "hoş geldin", "error", 8, "'hoş geldin' ayrı yazılır."),
    SpellingRule("hoşgeldiniz", "hoş geldiniz", "error", 8, "'hoş geldiniz' ayrı yazılır."),
    SpellingRule("sağol", "sağ ol", "error", 8, "'sağ ol' ayrı yazılır."),
    SpellingRule("farketmek", "fark etmek", "error", 9, "Ses olayı olmadığı için 'fark etmek' ayrı yazılır."),
    SpellingRule("farketti", "fark etti", "error", 9, "'fark etti' ayrı yazılır."),
    SpellingRule("farkettim", "fark ettim", "error", 9, "'fark ettim' ayrı yazılır."),
    SpellingRule("terketmek", "terk etmek", "error", 9, "'terk etmek' ayrı yazılır."),
    SpellingRule("haketmek", "hak etmek", "error", 9, "'hak etmek' ayrı yazılır."),
    SpellingRule("vaadetmek", "vaat etmek", "error", 9, "'vaat etmek' ayrı yazılır."),
    SpellingRule("arzetmek", "arz etmek", "error", 9, "'arz etmek' ayrı yazılır."),
    # Soru eki bitişik yazım hataları
    SpellingRule("değilmi", "değil mi", "error", 10, "Soru eki 'mi' her zaman ayrı yazılır."),
    SpellingRule("varmı", "var mı", "error", 10, "Soru eki 'mı' her zaman ayrı yazılır."),
    SpellingRule("yokmu", "yok mu", "error", 10, "Soru eki 'mu' her zaman ayrı yazılır."),
    SpellingRule("öylemi", "öyle mi", "error", 10, "Soru eki 'mi' her zaman ayrı yazılır."),
    SpellingRule("hazırmısın", "hazır mısın", "error", 10, "Soru eki 'mısın' ayrı yazılır."),
    SpellingRule("hazırmısınız", "hazır mısınız", "error", 10, "Soru eki 'mısınız' ayrı yazılır."),
    SpellingRule("istermisin", "ister misin", "error", 10, "Soru eki 'misin' ayrı yazılır."),
    SpellingRule("istermisiniz", "ister misiniz", "error", 10, "Soru eki 'misiniz' ayrı yazılır."),
    SpellingRule("biliyormusun", "biliyor musun", "error", 10, "Soru eki 'musun' ayrı yazılır."),
    SpellingRule("olurmu", "olur mu", "error", 10, "Soru eki 'mu' ayrı yazılır."),
    # Kalıplaşmış bitişik ki hataları
    SpellingRule("çünki", "çünkü", "error", 9, "TDK doğru yazımı 'çünkü'dür."),
    SpellingRule("halbüki", "halbuki", "error", 9, "TDK doğru yazımı 'halbuki'dir."),
    SpellingRule("oysa ki", "oysaki", "error", 8, "Kalıplaşmış 'oysaki' bitişik yazılır."),
    SpellingRule("madem ki", "mademki", "error", 8, "Kalıplaşmış 'mademki' bitişik yazılır."),
    SpellingRule("san ki", "sanki", "error", 8, "Kalıplaşmış 'sanki' bitişik yazılır."),
    SpellingRule("illa ki", "illaki", "error", 8, "Kalıplaşmış 'illaki' bitişik yazılır."),
    SpellingRule("meğer ki", "meğerki", "error", 8, "Kalıplaşmış 'meğerki' bitişik yazılır."),
    # Sık yapılan sözcük imla hataları
    SpellingRule("herkez", "herkes", "error", 10, "Doğru yazım 'herkes'tir."),
    SpellingRule("yanlız", "yalnız", "error", 10, "'yalın' kökünden türediği için 'yalnız' yazılır."),
    SpellingRule("yalnış", "yanlış", "error", 10, "'yanıl-' kökünden türediği için 'yanlış' yazılır."),
    SpellingRule("şarz", "şarj", "error", 9, "Doğru yazım 'şarj'dır."),
    SpellingRule("orjinal", "orijinal", "error", 9, "Doğru yazım 'orijinal'dir."),
    SpellingRule("süpriz", "sürpriz", "error", 9, "Doğru yazım 'sürpriz'dir."),
    SpellingRule("insiyatif", "inisiyatif", "error", 9, "Doğru yazım 'inisiyatif'tir."),
    SpellingRule("döküman", "doküman", "error", 8, "TDK doğru yazımı 'doküman'dır."),
    SpellingRule("şöför", "şoför", "error", 9, "Doğru yazım 'şoför'dür."),
    SpellingRule("malesef", "maalesef", "error", 9, "Doğru yazım 'maalesef'tir."),
    SpellingRule("tesbit", "tespit", "error", 8, "Doğru yazım 'tespit'tir."),
    SpellingRule("egsoz", "egzoz", "error", 8, "Doğru yazım 'egzoz'dur."),
    SpellingRule("eksoz", "egzoz", "error", 8, "Doğru yazım 'egzoz'dur."),
    SpellingRule("stajer", "stajyer", "error", 8, "Doğru yazım 'stajyer'dir."),
    SpellingRule("klavuz", "kılavuz", "error", 8, "Doğru yazım 'kılavuz'dur."),
    SpellingRule("traş", "tıraş", "error", 8, "Doğru yazım 'tıraş'tır."),
    SpellingRule("meyva", "meyve", "error", 8, "Doğru yazım 'meyve'dir."),
    SpellingRule("entellektüel", "entelektüel", "error", 8, "Tek 'l' ile 'entelektüel' yazılır."),
    SpellingRule("kollektif", "kolektif", "error", 8, "Tek 'l' ile 'kolektif' yazılır."),
    SpellingRule("proğram", "program", "error", 9, "Doğru yazım 'program'dır."),
    SpellingRule("makina", "makine", "warning", 5, "TDK güncel yazımı 'makine'dir."),
    # Kesme işareti ve kısaltma ek hataları
    SpellingRule("türkçe'nin", "Türkçenin", "error", 9, "Yapım ekli özel adlara gelen ek kesmeyle ayrılmaz ('Türkçenin')."),
    SpellingRule("türkçe'de", "Türkçede", "error", 9, "Yapım ekli özel adlara gelen ek kesmeyle ayrılmaz ('Türkçede')."),
    SpellingRule("türkçe'ye", "Türkçeye", "error", 9, "Yapım ekli özel adlara gelen ek kesmeyle ayrılmaz ('Türkçeye')."),
    SpellingRule("türkçe'yi", "Türkçeyi", "error", 9, "Yapım ekli özel adlara gelen ek kesmeyle ayrılmaz ('Türkçeyi')."),
    SpellingRule("türkçe'den", "Türkçeden", "error", 9, "Yapım ekli özel adlara gelen ek kesmeyle ayrılmaz ('Türkçeden')."),
    SpellingRule("ingilizce'nin", "İngilizcenin", "error", 9, "Yapım ekli dil adına gelen ek kesmeyle ayrılmaz ('İngilizcenin')."),
    SpellingRule("ingilizce'de", "İngilizcede", "error", 9, "Yapım ekli dil adına gelen ek kesmeyle ayrılmaz ('İngilizcede')."),
    SpellingRule("ingilizce'den", "İngilizceden", "error", 9, "Yapım ekli dil adına gelen ek kesmeyle ayrılmaz ('İngilizceden')."),
    SpellingRule("tdk'nın", "TDK'nin", "error", 9, "Kısaltmanın son harfi 'ke' okunur; doğru yazım 'TDK'nin'dir."),
    SpellingRule("tdk'ya", "TDK'ye", "error", 9, "Kısaltmanın son harfi 'ke' okunur; doğru yazım 'TDK'ye'dir."),
    SpellingRule("tdk'dan", "TDK'den", "error", 9, "Kısaltmanın son harfi 'ke' okunur; doğru yazım 'TDK'den'dir."),
    SpellingRule("türk dil kurumu'na", "Türk Dil Kurumuna", "error", 9, "Kurum adlarına gelen ekler kesme işaretiyle ayrılmaz."),
    SpellingRule("türk dil kurumu'nun", "Türk Dil Kurumunun", "error", 9, "Kurum adlarına gelen ekler kesme işaretiyle ayrılmaz."),
    # TDK 12. Baskı Güncel Sözlük Değişiklikleri (uyarı düzeyinde)
    SpellingRule("unvan", "ünvan", "warning", 5, "TDK 12. baskı güncellemesi: 'unvan' artık 'ünvan' olarak yazılır.", auto_fixable=True),
    SpellingRule("unvanı", "ünvanı", "warning", 5, "TDK 12. baskı güncellemesi: 'ünvanı' yazılır.", auto_fixable=True),
    SpellingRule("çiğ börek", "çi börek", "warning", 5, "TDK 12. baskı güncellemesi: 'çi börek' yazılır.", auto_fixable=True),
    SpellingRule("yeşilzeytin", "yeşil zeytin", "warning", 5, "TDK 12. baskı güncellemesi: 'yeşil zeytin' ayrı yazılır.", auto_fixable=True),
    SpellingRule("yeşilbiber", "yeşil biber", "warning", 5, "TDK 12. baskı güncellemesi: 'yeşil biber' ayrı yazılır.", auto_fixable=True),
    SpellingRule("yeşilsoğan", "yeşil soğan", "warning", 5, "TDK 12. baskı güncellemesi: 'yeşil soğan' ayrı yazılır.", auto_fixable=True),
    SpellingRule("hasıraltı", "hasır altı", "warning", 5, "TDK 12. baskı güncellemesi: 'hasır altı' ayrı yazılır.", auto_fixable=True),
    SpellingRule("kayyum", "kayyım", "warning", 5, "TDK 12. baskı güncellemesi: 'kayyım' yazılır.", auto_fixable=True),
    SpellingRule("doğubeyazıt", "Doğubayazıt", "warning", 5, "TDK 12. baskı güncellemesi: 'Doğubayazıt' yazılır.", auto_fixable=True),
    SpellingRule("yakan top", "yakantop", "warning", 5, "TDK 12. baskı güncellemesi: 'yakantop' bitişik yazılır.", auto_fixable=True),
    SpellingRule("pilili", "pileli", "warning", 5, "TDK 12. baskı güncellemesi: 'pileli' yazılır.", auto_fixable=True),
)

# Hitap tutarlılığı desenleri (tr_lower üzerinde çalışır)
SEN_TONE_RE = re.compile(
    r"\b(?:sen|seni|senin|sana|sende|senden|kendini|hesabını|şifreni|sepetini|dosyanı|desteni|hazır\s+mısın|ister\s+misin|biliyor\s+musun)\b"
)
SIZ_TONE_RE = re.compile(
    r"\b(?:siz|sizi|sizin|size|sizde|sizden|kendinizi|hesabınızı|şifrenizi|sepetinizi|dosyanızı|işleminiz|tarafınıza|hazır\s+mısınız|ister\s+misiniz|biliyor\s+musunuz|giriniz|tıklayınız|seçiniz)\b"
)
