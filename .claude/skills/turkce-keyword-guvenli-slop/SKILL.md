---
name: turkce-keyword-guvenli-slop
description: >
  Keyword temizlemeden ve bozmadan Türkçe AI slop temizleyici (%100 Keyword-Lock). SEO, ASO veya
  marka anahtar kelimelerini tek harf kaybetmeden korurken metindeki yapay zeka klişelerini, düz
  çeviri ifadelerini, uzun tireleri ve TDK yazım/noktalama hatalarını temizler; sıfırdan anahtar
  kelime odaklı doğal Türkçe metin yazar. Tek başına kurulabilir modüler skill.
---

# Keyword Temizlemeden Türkçe AI Slop Temizleyici (%100 Keyword-Lock)

Bu skill iki zorlu hedefi aynı anda çözer: **metni yapay zeka şablonlarından tamamen arındırmak** ve **hedef SEO/ASO/marka anahtar kelimelerini %100 korumak**.

Referanslar:
- Anahtar kelime kilidi protokolü: [references/keyword-lock-protokolu.md](references/keyword-lock-protokolu.md)
- Ayrıntılı SEO ve Keyword-Safe rehberi: `docs/turkce-seo-keyword-rehberi.md`
- TDK yazım/noktalama ve AI slop kaynakları: `docs/turkce-dil-ve-noktalama-kurallari.md`, `docs/ai-slop-arastirma-en-tr.md`

---

## Değişmez 5 Kural

1. **%100 Anahtar Kelime Kilidi (`Keyword-Lock`):**
   - Kullanıcının veya anahtar kelime araştırmasının verdiği `locked_keywords` listesi kutsaldır.
   - Doğallaştırma, kısaltma veya yeniden ifade (rephrase) sırasında hiçbir kilitli kelime **silinmez, eş anlamlısıyla değiştirilmez veya bölünmez**.
   - Sondan eklemeli Türkçe ekleri (`-i, -e, -de, -den, -nin`) ve ünsüz yumuşaması doğal kabul edilir; kök öbeği korunur.
2. **Çakışma Kuralı (Kilit Her Zaman Kazanır):**
   - Kilitli bir SEO terimi, yasaklı bir AI klişesiyle kısmen örtüşse bile kilitli terimi silme; çevresindeki dolgu sıfatları, uzun tireyi (`—`) ve çeviri sözdizimini temizle.
3. **Sıfır AI Slop, Sıfır Düz Çeviri, TDK Uyumu:**
   - `benzersiz bir deneyim`, `günümüzün hızla değişen`, `bir üst seviyeye taşı`, `sadece X değil, aynı zamanda Y`, `günün sonunda`, `analiz gerçekleştirmek`, cümle içi uzun tire (`—`), `herşey/yada/değilmi`, `, ve` ve `sen/siz` hitap karışımını tamamen çıkar.
4. **Doğal Yerleştirme (Stuffing Yok):**
   - Kilitli kelimeyi cümle sonuna yapıştırma; fiilin doğrudan öznesi veya nesnesi yap.
   - Yoğunluğu **%3.0** altında tut; peş peşe yapay tekrar yapma.
5. **Çifte Doğrulama Kapısı (Doğallık + Koruma = PASS):**
   - Temizlik bittiğinde hem **AI Slop / TDK PASS (85+)** hem de **%100 Keyword Retention (0 kayıp, 0 stuffing)** almadan metni teslim etme.

---

## Zorunlu 4 Adımlı Çalışma Akışı

1. **Kilitle (`LOCK`):** Kullanıcıdan gelen veya `research_turkish_keywords` ile bulunan ana ve ikincil anahtar kelimeleri `LOCKED_KEYWORDS` listesine al. Bağlamı (`blog`, `pazarlama`, `ui`, `teknik`...) ve hitap dilini (`sen`/`siz`) sabitle.
2. **Ön Analiz (`AUDIT`):**
   ```powershell
   .\.venv\Scripts\python.exe -m turkce_slop.cli optimize-keywords --primary "<ana>" --secondary "<ikincil1,ikincil2>" --context pazarlama --file eski.txt
   ```
   *(MCP bağlıysa `optimize_turkish_keywords` çağır.)*
3. **Temizle veya Sıfırdan Yaz (`REWRITE`):**
   - Tüm AI klişelerini, düz çeviri ifadelerini, gereksiz zamirleri, edilgen yüklemleri ve TDK hatalarını temizle.
   - Kilitli her anahtar kelimeyi somut, doğal bir Türkçe cümlenin içine doğal ekleriyle yerleştir.
4. **Korumayı Doğrula (`VERIFY`):**
   ```powershell
   .\.venv\Scripts\python.exe -m turkce_slop.cli verify-keywords --before eski.txt --after yeni.txt --keywords "<ana>,<ikincil1>,<ikincil2>" --context pazarlama --strict
   ```
   *(MCP bağlıysa `verify_keyword_safe_cleanup` çağır.)*
   Yalnızca `%100` anahtar kelime koruması ve `PASS` doğallık sonucu alındığında teslim et; teslimatın altına kısa bir **"Korunan Anahtar Kelimeler ve Değişiklik Özeti"** ekle.
