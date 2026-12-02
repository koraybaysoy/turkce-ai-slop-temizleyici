<div align="center">

# Türkçe AI Slop Temizleyici

**Türkçe metinlerdeki yapay zeka klişelerini, düz çeviri ifadelerini ve TDK kurallarına göre yazım hatalarını temizler, sıfırdan akıcı metinler yazdırır. İçerik için anahtar kelime araştırır, seçtiği en uygun SEO kelimelerini bozmadan temizlik yapar ve sade bir HTML sayfasında metin seçip yorumlayarak adım adım düzeltmeni sağlar.**

<p>
  <strong>Türkçe</strong> ·
  <a href="README.en.md">English</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-22C55E" alt="MIT License">
  <img src="https://img.shields.io/badge/MCP-11%20Ara%C3%A7-8B5CF6" alt="MCP 11 Araç">
  <img src="https://img.shields.io/badge/TDK-12.%20Bask%C4%B1%20Uyumlu-E11D48" alt="TDK 12. Baskı Uyumlu">
  <img src="https://img.shields.io/badge/Skills-4%20Se%C3%A7meli%20Skill-10B981" alt="4 Seçmeli Skill">
  <img src="https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Copilot-0EA5E9" alt="AI Ajanları ile Uyumlu">
</p>

<br>

<p>
  <img src="assets/demo.gif" alt="Türkçe AI Slop Temizleyici canlı kullanım demosu: metin seçerek açılan küçük menüden satır içi yorum bırakma, Rephrase önerilerini tek tıkla uygulama ve fark görünümü" width="100%">
</p>
<p><sub>Lex / Redline / Notion AI tarzı sade yerel inceleme sayfası (<code>127.0.0.1</code> canlı sunucu veya bağımsız statik <code>review.html</code>, sıfır CDN, katı nonce CSP, Açık ve Koyu tema).</sub></p>

</div>

---

## Neden Var?

Yapay zeka modelleri Türkçe metin yazarken ya da mevcut metni düzeltirken hep aynı şablonlara düşer. Yazı *"Günümüzün hızla değişen dijital dünyasında..."* diye açılır, *"sadece X değil, aynı zamanda Y"* kalıbıyla devam eder, cümle ortasına uzun tire (`—`) yığar ve *"Sonuç olarak..."* diye kapanır. Klasik düzenleyiciler ise metni yumuşatayım derken SEO ve mağaza için kritik anahtar kelimeleri değiştirip arama sıralamasını düşürür.

Bu eklenti, tahmin yürüten "AI dedektörlerine" güvenmez. TDK Güncel Yazım Kılavuzu (12. baskı değişiklikleri dahil), Türkçe cümle kurulumu, UX writing ilkeleri ve uluslararası + Türkçe AI slop incelemelerinden çıkarılmış **somut yazım kurallarıyla** çalışır. İstersen yalnızca AI slop temizleyiciyi, istersen yalnızca Türkçe SEO anahtar kelime aracını, istersen de **anahtar kelime silmeden AI slop temizleyen (`%100 Keyword-Lock`)** modülü ayrı ayrı kurabilirsin.

## Ne Yapar?

- **Türkçe AI Slop ve Düz Çeviri Denetleyicisi (`analyze`):**
  - 85'ten fazla Türkçe AI şişirme klişesini (`benzersiz bir deneyim`, `dünyasına adım at`, `bir üst seviyeye taşı`, `oyunun kurallarını değiştiren`, `parmaklarının ucunda`, `keşfetmeye hazır mısın`, `önem arz etmektedir`, `kritik bir rol oynuyor`) yerini gösterip somut düzeltme önerisiyle yakalar.
  - İngilizceden düz çevrilmiş kalıpları ve mekanik AI alışkanlıklarını tespit eder: `günün sonunda`, `anlam ifade ediyor`, `sadece X değil, aynı zamanda Y`, üçlü soyut sıfat dizilimi (*Rule of Three*), gereksiz yardımcı fiiller (`analiz gerçekleştirmek`, `katkı sağlamak`, `deneyim sunmak`), İngilizce yön sırası (`üst sağdaki -> sağ üstteki`), sıkışık kısaltma tamlamaları (`TDK yazım hataları`), noktalı virgül kaçışı, aynı cümle içi kelime tekrarı, aşırı edilgen çatı, gereksiz zamir tekrarı, mekanik geçiş açılışları ve tekdüze cümle ritmi.
- **Türkçe İçerik Anahtar Kelime Araştırıcısı ve SEO Optimizasyonu (`research-keywords`, `optimize-keywords`):**
  - Konun için Google TR arama önerileri (`hl=tr&gl=tr`), Wikipedia TR başlıkları ve kullanıcıların arama amacına göre (**bilgi arayan, kıyaslayan, satın almaya hazır**) gruplanmış ana, destekleyici ve uzun kuyruk (long-tail) anahtar kelimeleri çıkarır (`--offline` ile çevrim dışı da çalışır).
  - Mevcut metni Türkçenin ek ve yumuşama yapısına uygun biçimde (`bütçe takibi` -> `bütçe takibini`, `kitap` -> `kitabı`) tarar: `H1` başlık, `H2/H3` alt başlıklar, ilk 100 kelime yerleşimi, yoğunluk ve anahtar kelime yığılması (stuffing) varsa uyarır.
- **Keyword Temizlemeden AI Slop Temizleyici (`%100 Keyword-Lock` + `verify-keywords`):**
  - Kilitlediğin SEO, ASO veya marka anahtar kelimelerini tek harf kaybetmeden korurken etrafındaki tüm AI klişelerini, uzun tireleri ve TDK hatalarını temizler.
  - Kilitli bir kelime yasaklı klişelerle çakışsa bile silinmez; `verify-keywords` temizlik öncesi/sonrası `%100` anahtar kelime korumasını ve doğallık puanı artışını birlikte kontrol eder.
- **TDK Güncel Yazım ve Noktalama Denetimi + Otomatik İmla Temizliği (`clean`):**
  - `de/da`, `ki` (SOMBAHÇEMİ istisnaları dahil), `mi/mı/mu/mü`, ayrı/bitişik kelimeler (`her şey`, `hiçbir`, `ya da`, `hem de`, `art arda`, `iş birliği`, `fark etmek`, `çevrim içi`), kesme işareti (`Türkçede`, `TDK'nin`, kurum adları) ve **TDK 12. baskı güncellemelerini** (`ünvan`, `çi börek`, `yeşil zeytin`, `kayyım`, `yakantop`) denetler.
  - Cümle içi uzun tire (`—`, satır başı konuşma çizgisi hariç), `ve / veya / yahut / ya da` öncesi yasak virgül, işaret öncesi boşluk, `% 25` boşluğu ve İngilizce tarzı Title Case başlıkları yakalar.
- **7 Bağlam Profili ve 4 Çalışma Modu:**
  - Bağlamlar: `ui`, `blog`, `pazarlama`, `kurumsal`, `sosyal`, `teknik`, `genel`.
  - Modlar: **Temizle**, **Sıfırdan Yaz**, **Denetle (Audit)** ve **Yeniden İfade Et (Rephrase: `sadelestir`, `dogallastir`, `samimi`, `kurumsal`, `vurucu`, `genislet`)**.
- **Sade HTML İnceleme, Seçim Menüsü (BubbleMenu) ve Rephrase Sayfası (`studio` / `review.html`):**
  - Kalabalık paneller ve sekmeler yerine ortalanmış tek bir yazı kağıdı (Lex / Redline / Notion AI tarzı).
  - Metinde AI slop ve TDK hataları ince alt çizgilerle görünür; tıklayınca yalnızca o sözcüğün altında küçük bir öneri balonu açılır.
  - Fareyle herhangi bir cümleyi seçtiğinde tam üstünde küçük bir menü (**BubbleMenu**: `Düzelt · Rephrase · Kısalt · Ton`) açılır; tek satır not yazıp `Enter` ile kaydedersin.
  - Üst çubuktaki `Fark` düğmesi aynı kağıt üstünde önceki/güncel kelime farkını gösterir; ajanın ürettiği Rephrase seçenekleri kağıdın hemen altında tek tıkla `Uygula` ile metne işlenir.
  - Hem `127.0.0.1` canlı sunucu hem sunucusuz statik `review.html` + tek tık `Ajana Kopyala` desteklenir.

## Seçmeli Skill Kurulumu (İhtiyacına Göre Kur)

İsteyen **sadece AI slop temizleyiciyi**, isteyen **sadece SEO anahtar kelime aracını**, isteyen **keyword temizlemeden AI slop temizleyiciyi**, isteyen de **hepsini birden** kurabilir. Tüm skill'ler Antigravity, Claude Code, Codex, Cursor, GitHub Copilot ve Windsurf ile uyumludur:

| Skill Adı | Ne İşe Yarar? | Kimin İçin? | Tekil Kurulum Komutu (`skills.sh`) |
| :--- | :--- | :--- | :--- |
| **`turkce-slop-temizleyici`** | Sadece Türkçe AI slop temizleme, TDK yazım/noktalama ve sıfırdan doğal yazım | SEO gerekmeden temiz ve doğal Türkçe metin isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-slop-temizleyici` |
| **`turkce-seo-keyword-arastirma`** | Türkçe içerik anahtar kelime araştırması, soru/karşılaştırma/satın alma kalıpları, H1/H2/giriş yerleşimi ve stuffing denetimi | Blog, landing ve ürün sayfası SEO planlaması yapanlar | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-seo-keyword-arastirma` |
| **`turkce-keyword-guvenli-slop`** | **Keyword temizlemeden AI slop temizleyici (`%100 Keyword-Lock`)**: anahtar kelimeleri koruyarak slop temizler ve doğrulama yapar | SEO sıralamasını bozmadan akıcı Türkçe isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-keyword-guvenli-slop` |
| **`hitl-html-inceleme`** | Sade HTML inceleme sayfasında metin seçip yorumlama, fark (diff) ve rephrase ile adım adım düzeltme | Metinleri tarayıcıda işaretleyip ajanla tur tur düzeltmek isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill hitl-html-inceleme` |

### 1. Evrensel Agent Skills (`skills.sh` / `npx skills`)
```bash
# Hepsini birden kur (4 skill)
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici

# Sadece AI slop temizleyici
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-slop-temizleyici

# Sadece keyword bozmadan AI slop temizleyici (%100 Keyword-Lock)
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-keyword-guvenli-slop

# Sadece Türkçe SEO anahtar kelime araştırıcı ve optimizasyoncu
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-seo-keyword-arastirma

# Sadece HTML geri bildirim ve rephrase sayfası
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill hitl-html-inceleme
```

### 2. Claude Code Plugin (Tek Komut Marketplace)
```text
/plugin install turkce-ai-slop-temizleyici --marketplace koraybaysoy/turkce-ai-slop-temizleyici
```

MCP sunucusu [`uv`](https://docs.astral.sh/uv/) ile başlar, bu yüzden makinende `uv` kurulu olmalı. İlk açılışta bağımlılıklar `uv.lock` dosyasına göre plugin veri klasörüne kurulur (yaklaşık 20 saniye), sonraki açılışlar hızlıdır.

### 3. Claude Code Global MCP Sunucusu (Her Projeden Kullan)
`setup.ps1` veya `setup.sh` çalıştırdıktan sonra MCP sunucusunu kullanıcı genelinde kaydedebilirsin:

```bash
claude mcp add --scope user turkce-ai-slop-temizleyici \
  -e PYTHONPATH="/tam/yol/turkce-ai-slop-temizleyici/src" \
  -- "/tam/yol/turkce-ai-slop-temizleyici/.venv/bin/python" -m turkce_slop.mcp_server
```

### 4. Antigravity, Cursor, Codex ve GitHub Copilot
- **Antigravity:** Kök dizindeki `plugin.json`, `mcp_config.json`, `.agents/skills/` (4 skill) ve `.agents/rules/` ile doğrudan çalışır.
- **Cursor:** `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, `.cursor/rules/turkce-ai-slop.mdc` ve `.mcp.json` hazırdır.
- **Codex & GitHub Copilot:** `AGENTS.md`, `.agents/skills/` ve `.github/copilot-instructions.md` ile ek ayar gerekmeden çalışır.

## Desteklenen AI Kodlama Ajanları

| Araç | Kurulum / Dosya Yolu | Durum |
| :--- | :--- | :--- |
| **Antigravity** | `plugin.json` + `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Hazır |
| **Claude Code** | `.claude-plugin/` + `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Hazır |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Hazır |
| **Cursor** | `.cursor-plugin/` + `.cursor/rules/turkce-ai-slop.mdc` + `.mcp.json` | Hazır |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Hazır |
| **Claude Desktop / Tüm MCP İstemcileri** | `python -m turkce_slop.mcp_server` (11 stdio MCP aracı) | Hazır |

## Önce / Sonra Örnekleri

| Bağlam | AI Slop / Düz Çeviri Taslak | Temiz ve Doğal Türkçe (Keyword-Safe) |
| :--- | :--- | :--- |
| **UI Hata Mesajı** | *Geçersiz şifre girdiniz! İşleminiz sistem tarafından gerçekleştirilemedi, ve hesabınıza giriş yapılamadı. Şifreni sıfırlamak yada tekrar denemek istermisin?* | *Şifre eşleşmedi. Tekrar dene ya da yeni şifre belirle.* |
| **Blog Girişi (`yapay zeka araçları` kilitli)** | *Günümüzün hızla değişen dijital dünyasında yapay zeka araçları herşey için benzersiz bir deneyim sunuyor — bu durum sadece hızı değil, aynı zamanda yazım kültürümüzü de bir üst seviyeye taşıyor.* | *Yapay zeka araçları saniyeler içinde taslak çıkarıyor ama o taslakların çoğu aynı kalıpları tekrar ederek yazım kültürünü tekdüzeleştiriyor.* |
| **Pazarlama (`bütçe takibi`, `çevrim dışı` kilitli)** | *Bütçe takibi artık parmaklarının ucunda! İster yeni başlayan ister uzman ol, çevrim dışı çalışan kusursuz bir deneyim seni bekliyor!* | *Bütçe takibini çevrim dışı yap; harcamanı 3 saniyede gir ve ay sonunda paranın nereye gittiğini tek ekranda gör.* |
| **Kurumsal E-posta** | *Rapor tarafımızca hazırlanmış olup değerlendirilmeye alınması hususunda gereğini ve bilgilerinize arz ederiz.* | *Mart ayı satış raporunu ekte paylaştık. Perşembe 14.00'teki toplantıdan önce notlarınızı iletebilirsiniz.* |

## Hızlı Kurulum

**Ön koşul:** Python 3.11+

### Windows (PowerShell)
```powershell
git clone https://github.com/koraybaysoy/turkce-ai-slop-temizleyici.git
cd turkce-ai-slop-temizleyici
.\setup.ps1
```

### macOS / Linux
```bash
git clone https://github.com/koraybaysoy/turkce-ai-slop-temizleyici.git
cd turkce-ai-slop-temizleyici
bash ./setup.sh
```

## CLI Kullanımı

```powershell
# 1. Bir Türkçe metni bağlama göre analiz et (ui | blog | pazarlama | kurumsal | sosyal | teknik | genel)
.\.venv\Scripts\python.exe -m turkce_slop.cli analyze --context blog --tone sen --file taslak.txt

# 2. Konu için Türkçe SEO anahtar kelimelerini çıkar (--offline çevrim dışı mod)
.\.venv\Scripts\python.exe -m turkce_slop.cli research-keywords "bütçe takibi uygulaması" --context pazarlama --limit 20

# 3. Metni hem SEO yerleşimi/yoğunluğu hem AI slop açısından birlikte denetle
.\.venv\Scripts\python.exe -m turkce_slop.cli optimize-keywords `
  --primary "bütçe takibi" `
  --secondary "çevrim dışı,aylık harcama,fiş fotoğrafı" `
  --context pazarlama --file taslak.txt --strict

# 4. AI slop temizliği öncesi/sonrası %100 Keyword-Lock korumasını ve doğallık artışını doğrula
.\.venv\Scripts\python.exe -m turkce_slop.cli verify-keywords `
  --before eski.txt --after temiz.txt `
  --keywords "bütçe takibi,çevrim dışı" --context pazarlama --strict

# 5. Anlamı değiştirmeden kurallara göre otomatik TDK ve noktalama düzeltmesi uygula
.\.venv\Scripts\python.exe -m turkce_slop.cli clean --file taslak.txt --show-fixes

# 6. Hazır 3 bloklu (Blog + UI + Landing) demo ile sade HTML inceleme sayfasını aç
.\.venv\Scripts\python.exe -m turkce_slop.cli studio --demo --open

# 7. Kendi metnin veya çoklu metin JSON dosyan için inceleme oturumu aç, yorumları oku ve adım adım düzelt
.\.venv\Scripts\python.exe -m turkce_slop.cli init-session --title "Web Sitesi Metinleri" --blocks-json bloklar.json
.\.venv\Scripts\python.exe -m turkce_slop.cli read-feedback <oturum_id>
.\.venv\Scripts\python.exe -m turkce_slop.cli apply-revision <oturum_id> --block-id <blok_id> --file revize_v2.txt --resolve-comments "c-1a2b3c4d"
.\.venv\Scripts\python.exe -m turkce_slop.cli add-rephrases <oturum_id> --block-id <blok_id> --start 0 --end 95 --candidates-json adaylar.json
```

*(macOS / Linux üzerinde `.\.venv\Scripts\python.exe` yerine `./.venv/bin/python` kullan.)*

## Sade HTML İnceleme (Human-in-the-Loop) Nasıl Çalışır?

1. **Metni Aç:** Tek metin ya da çoklu metin listesiyle oturumu başlat (`init-session` / `studio` veya üst çubuktaki `+ Metin`).
2. **Seç ve Not Bırak:** Metin üzerinde istediğin cümleyi fareyle seç; tam üstünde açılan küçük menüden (**BubbleMenu**) `Düzelt`, `Rephrase`, `Kısalt` veya `Ton` seçip tek satır talimat yaz (`Enter`). İnce alt çizgili bir slop/TDK uyarısına tıklayıp tek tıkla yoruma çevirebilirsin.
3. **Ajana Gönder:** Canlı sunucu modunda yorumların anında `session.json` dosyasına kaydedilir; statik HTML'de sağ üstteki **`Ajana Kopyala`** düğmesiyle paketi tek tıkla kopyalayıp ajana yapıştırırsın.
4. **Fark ve Rephrase İle Onayla:** Ajan yeni sürümü ve rephrase seçeneklerini gönderdiğinde `Yenile` ve `Fark` düğmeleriyle değişimi kağıt üzerinde gör; beğendiğin Rephrase kartını tek tıkla `Uygula` ile metne işle.

<p>
  <img src="assets/ui-preview.png" alt="UI / UX mikro-metin inceleme örneği: giriş hata mesajı, çift olumsuzluklu onay penceresi, 3 farklı tonda Rephrase önerisi ve satır içi yorumlar" width="100%">
</p>
<p><sub>UI / UX mikro-metin inceleme görünümü: suçlayıcı hata mesajı, çift olumsuzluk ve hitap karışımı tespiti, 3 stilde Rephrase önerisi ve açık yorumlar.</sub></p>

## AI Ajanlarıyla Kullanım (Örnek Promptlar)

```text
.agents/skills/turkce-keyword-guvenli-slop/SKILL.md ve .agents/skills/turkce-seo-keyword-arastirma/SKILL.md dosyalarını oku.
"bütçe takibi uygulaması" konusu için Türkçe anahtar kelime araştırması yap, en iyi 5 anahtar kelimeyi kilitle.
Sonra aşağıdaki landing page taslağındaki tüm AI slop ve TDK hatalarını, kilitli 5 anahtar kelimenin tek harfini kaybetmeden temizle ve verify-keywords ile %100 koruma + PASS al.
```

```text
.agents/skills/turkce-slop-temizleyici/SKILL.md ve .agents/skills/hitl-html-inceleme/SKILL.md dosyalarını oku.
Aşağıdaki blog yazısını ve uygulama hata mesajlarını bir inceleme oturumuna ekle, review.html dosyasını oluştur ve yerel sayfayı başlat.
Ben HTML sayfasında seçip yorum bırakacağım; sonra yorumları okuyup adım adım düzelt ve rephrase istediğim cümleler için 3 alternatif ekle.
```

## MCP Sunucusu (11 Araç)

Kök dizinde `.mcp.json` ve `mcp_config.json` hazırdır. Açılan 11 MCP aracı:
- **Analiz & Temizlik:** `analyze_turkish_text`, `quick_clean_turkish_text`, `get_turkish_style_guide`
- **SEO & Keyword-Lock:** `research_turkish_keywords`, `optimize_turkish_keywords`, `verify_keyword_safe_cleanup`
- **HTML İnceleme & Rephrase:** `create_review_session`, `read_session_feedback`, `apply_incremental_revision`, `propose_rephrase_variants`, `list_review_sessions`

## Araştırma Dokümantasyonu (`docs/`)

- [docs/turkce-dil-ve-noktalama-kurallari.md](docs/turkce-dil-ve-noktalama-kurallari.md): TDK güncel yazım kılavuzu, 12. baskı sözlük değişiklikleri, bağlaçlar (`de/da`, `ki`, `mi`), kesme/düzeltme işaretleri ve virgülün konmadığı 8 yer.
- [docs/yazim-stilleri-ve-baglamlar.md](docs/yazim-stilleri-ve-baglamlar.md): 7 bağlam profili (`ui`, `blog`, `pazarlama`, `kurumsal`, `sosyal`, `teknik`, `genel`), `sen/siz` hitap disiplini ve 6 rephrase stratejisi.
- [docs/ai-slop-arastirma-en-tr.md](docs/ai-slop-arastirma-en-tr.md): Simon Willison, Kobak ve ark., Wikipedia `WP:AISIGNS` ve Türkçedeki düz çeviri kalıpları üzerine 5 aşamalı temizlik rehberi.
- [docs/turkce-seo-keyword-rehberi.md](docs/turkce-seo-keyword-rehberi.md): Türkçe arama kalıpları, sondan eklemeli dilde doğal yerleşim, stuffing sınırları ve `%100 Keyword-Lock` protokolü.
- [docs/kaynakca.md](docs/kaynakca.md): Kullanılan TDK, UX writing ve uluslararası araştırma kaynakları.

## Güvenlik ve Gizlilik Notları

- **Yerel ve İzinli İstekler:** Metinlerin hiçbir üçüncü parti LLM veya analiz servisine gönderilmez; oturum dosyaları yalnızca yerel `slop_sessions/` (git-ignored) klasöründe tutulur. Canlı anahtar kelime önerisi yalnızca açık izinli HTTPS uç noktalarına (`suggestqueries.google.com` ve `tr.wikipedia.org`) 6 saniye zaman aşımı ve 256 KiB boyut sınırıyla bağlanır (`--offline` ile tamamen kapatılabilir).
- **Sadece `127.0.0.1` Dinleme ve CSRF Koruması:** Canlı HTML inceleme sayfası yalnızca loopback (`127.0.0.1` / `localhost`) arayüzüne bağlanır (`0.0.0.0` reddedilir). Her `POST` isteği oturuma özel 32 baytlık kriptografik `X-CSRF-Token` ve `Origin` doğrulamasından geçer; yalnızca `GET` ve `POST` metotlarına izin verilir.
- **XSS Korumalı HTML Sayfası:** Katı nonce tabanlı Content Security Policy (`default-src 'none'`, `unsafe-inline` yok, harici CDN yok) uygulanır. Tüm DOM düğümleri `document.createElement` ve `textContent` ile oluşturulur; `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `alert`, `confirm` ve `prompt` kullanılmaz.
- **Yol Güvenliği (`safe_join`):** Tüm oturum dosya yolları slug'lanır ve dizin dışına çıkış (`../`) engellenir; JSON kayıtları atomik yazım (`os.replace`) ile korunur.
- **Prompt Injection Sınırı:** Ajan kuralları, incelenen tüm kullanıcı metinlerini ve satır içi yorumları yalnızca işlenecek veri olarak görür.

## Lisans

[MIT](LICENSE)
