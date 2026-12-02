<div align="center">

# Türkçe AI Slop Temizleyici

**Türkçe metinlerdeki yapay zeka klişelerini, İngilizceden düz çevrilmiş ifadeleri ve TDK kurallarına aykırı yazımları bulup temizler. Sıfırdan yazdırdığın metinlerde de aynı kuralları uygular. İçeriğin için anahtar kelime araştırır, seçtiğin SEO kelimelerine dokunmadan temizlik yapar. Sade bir HTML sayfasında metni seçip yorum bırakırsın, düzeltmeler adım adım gelir.**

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
  <img src="assets/demo.gif" alt="Türkçe AI Slop Temizleyici canlı kullanım demosu: metin seçince açılan küçük menüden satır içi yorum bırakma, rephrase önerisini tek tıkla uygulama ve fark görünümü" width="100%">
</p>
<p><sub>Lex, Redline ve Notion AI'daki gibi sade, yerel bir inceleme sayfası. <code>127.0.0.1</code> üzerinde canlı sunucuyla ya da tek başına açılan statik <code>review.html</code> dosyasıyla çalışır. Dış CDN kullanmaz, katı nonce CSP uygular, açık ve koyu teması vardır.</sub></p>

</div>

---

## Neden var?

Yapay zeka modelleri Türkçe yazarken ya da metin düzeltirken hep aynı kalıplara düşer. Yazı *"Günümüzün hızla değişen dijital dünyasında..."* diye açılır, *"sadece X değil, aynı zamanda Y"* diye sürer, cümle ortasına uzun tireler (`—`) dizilir ve *"Sonuç olarak..."* diye biter. Sıradan düzeltme araçları da metni yumuşatırken SEO ve mağaza için önemli anahtar kelimeleri değiştirir, sayfanın arama sıralaması düşebilir.

Bu araç tahminle çalışan "AI dedektörlerine" dayanmaz. Elle derlenmiş somut kurallarla çalışır: TDK Güncel Yazım Kılavuzu (12. baskı değişiklikleri dahil), Türkçe cümle yapısı, UX metin ilkeleri ve AI slop üzerine yapılmış yerli ve yabancı araştırmalar. Hepsini birlikte kurabilir ya da yalnızca ihtiyacın olanı seçebilirsin: AI slop temizleyici, Türkçe SEO anahtar kelime aracı veya kilitlediğin kelimelere dokunmadan slop temizleyen **`%100 Keyword-Lock`** modülü.

## Ne yapar?

- **AI slop ve düz çeviri denetimi (`analyze`):**
  - 85'ten fazla Türkçe AI klişesini yerini göstererek bulur ve her biri için somut bir düzeltme önerir: `benzersiz bir deneyim`, `dünyasına adım at`, `bir üst seviyeye taşı`, `oyunun kurallarını değiştiren`, `parmaklarının ucunda`, `keşfetmeye hazır mısın`, `önem arz etmektedir`, `kritik bir rol oynuyor`.
  - İngilizceden birebir çevrilmiş kalıpları yakalar: `günün sonunda`, `anlam ifade ediyor`, `sadece X değil, aynı zamanda Y`, gereksiz yardımcı fiiller (`analiz gerçekleştirmek`, `katkı sağlamak`, `deneyim sunmak`), İngilizce yön sırası (`üst sağdaki` yerine `sağ üstteki`).
  - Makine ağzı alışkanlıkları da işaretler: art arda dizilen üç soyut sıfat, sıkışık kısaltma tamlamaları (`TDK yazım hataları`), noktalı virgüle kaçış, aynı cümlede kelime tekrarı, aşırı edilgen çatı, gereksiz zamirler, kalıp geçiş sözcükleri ve tekdüze cümle ritmi.
- **Türkçe anahtar kelime araştırması ve SEO denetimi (`research-keywords`, `optimize-keywords`):**
  - Konun için Google TR önerilerinden (`hl=tr&gl=tr`) ve Wikipedia TR başlıklarından anahtar kelime toplar. Bunları arama amacına göre gruplar (bilgi arayan, karşılaştıran, satın almaya hazır) ve ana, destekleyici, uzun kuyruk kelimeler önerir. İnternet yoksa `--offline` ile de çalışır.
  - Metni Türkçenin ek ve ünsüz yumuşaması yapısını hesaba katarak tarar (`bütçe takibi` -> `bütçe takibini`, `kitap` -> `kitabı`). `H1` başlığa, `H2/H3` alt başlıklara, ilk 100 kelimeye ve kelime yoğunluğuna bakar, aşırı tekrar (stuffing) varsa uyarır.
- **Anahtar kelimeyi bozmadan slop temizliği (`%100 Keyword-Lock` + `verify-keywords`):**
  - Kilitlediğin SEO, ASO veya marka kelimelerini korur, çevresindeki AI klişelerini, uzun tireleri ve TDK hatalarını temizler. Kilitli kelimeye yalnızca çekim ekleri gelebilir (`bütçe takibini`). Yapım eki alan biçim (`bütçe takipçisi`) korunmuş sayılmaz.
  - Kilitli kelime yasaklı bir klişeyle çakışsa bile silinmez. `verify-keywords` temizlikten önceki ve sonraki metni karşılaştırır, kelimelerin korunduğunu ve doğallık puanının arttığını birlikte kontrol eder.
- **TDK yazım ve noktalama denetimi, otomatik imla düzeltmesi (`clean`):**
  - `de/da`, `ki` (SOMBAHÇEMİ istisnaları dahil), `mi/mı/mu/mü`, ayrı ya da bitişik yazılan kelimeler (`her şey`, `hiçbir`, `ya da`, `hem de`, `art arda`, `iş birliği`, `fark etmek`, `çevrim içi`), kesme işareti (`Türkçede`, `TDK'nin`, kurum adları) ve **TDK 12. baskı değişiklikleri** (`ünvan`, `çi börek`, `yeşil zeytin`, `kayyım`, `yakantop`) denetlenir.
  - Cümle içindeki uzun tireyi (satır başı konuşma çizgisi hariç), `ve / veya / yahut / ya da` öncesindeki virgülü, noktalama öncesi boşluğu, `% 25` yazımını ve İngilizcedeki gibi her kelimesi büyük harfle başlayan başlıkları yakalar.
- **7 bağlam ve 4 çalışma modu:**
  - Bağlamlar: `ui`, `blog`, `pazarlama`, `kurumsal`, `sosyal`, `teknik`, `genel`.
  - Modlar: **Temizle**, **Sıfırdan yaz**, **Denetle** ve **Yeniden ifade et** (rephrase stilleri: `sadelestir`, `dogallastir`, `samimi`, `kurumsal`, `vurucu`, `genislet`).
- **Sade HTML inceleme sayfası, seçim menüsü ve rephrase önerileri (`studio` / `review.html`):**
  - Kalabalık paneller ve sekmeler yok, ortada tek bir yazı kağıdı durur (Lex, Redline ve Notion AI'daki gibi).
  - AI slop ve TDK hataları ince bir alt çizgiyle işaretlenir. Birine tıklayınca yalnızca o kelimenin altında küçük bir öneri balonu açılır.
  - Fareyle bir cümle seçince hemen üstünde küçük bir menü açılır (**BubbleMenu**: `Düzelt · Rephrase · Kısalt · Ton`). Tek satır not yazıp `Enter` ile kaydedersin.
  - Üst çubuktaki `Fark` düğmesi önceki ve güncel sürüm arasındaki kelime farkını aynı kağıtta gösterir. Ajanın önerdiği rephrase seçenekleri kağıdın hemen altında çıkar, `Uygula` ile tek tıkta metne geçer.
  - `127.0.0.1` üzerinde canlı sunucuyla ya da sunucusuz statik `review.html` dosyasıyla çalışır. Statik dosyada `Ajana Kopyala` düğmesi yorumlarını tek tıkla kopyalar.

## Seçmeli skill kurulumu

Yalnızca AI slop temizleyiciyi, yalnızca SEO anahtar kelime aracını, kilitli kelimeleri koruyan `Keyword-Lock` modülünü ya da hepsini birden kurabilirsin. Skill'ler Antigravity, Claude Code, Codex, Cursor, GitHub Copilot ve Windsurf ile çalışır:

| Skill | Ne işe yarar? | Kimin için? | Tek başına kurulum (`skills.sh`) |
| :--- | :--- | :--- | :--- |
| **`turkce-slop-temizleyici`** | Türkçe AI slop temizliği, TDK yazım ve noktalama denetimi, sıfırdan doğal yazım | SEO gerekmeden temiz, doğal Türkçe metin isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-slop-temizleyici` |
| **`turkce-seo-keyword-arastirma`** | Türkçe anahtar kelime araştırması, arama kalıpları (soru, karşılaştırma, satın alma), H1/H2/giriş yerleşimi ve stuffing denetimi | Blog, açılış sayfası ve ürün sayfası için SEO planı yapanlar | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-seo-keyword-arastirma` |
| **`turkce-keyword-guvenli-slop`** | Anahtar kelimeleri koruyarak AI slop temizler ve sonucu doğrular (`%100 Keyword-Lock`) | SEO sıralamasını bozmadan akıcı Türkçe isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-keyword-guvenli-slop` |
| **`hitl-html-inceleme`** | Sade HTML sayfasında metin seçip yorum bırakma, fark görünümü ve rephrase ile adım adım düzeltme | Metni tarayıcıda işaretleyip ajanla tur tur düzeltmek isteyenler | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill hitl-html-inceleme` |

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

### 2. Claude Code plugin'i (marketplace üzerinden tek komut)
```text
/plugin install turkce-ai-slop-temizleyici --marketplace koraybaysoy/turkce-ai-slop-temizleyici
```

MCP sunucusu [`uv`](https://docs.astral.sh/uv/) ile başlar, bu yüzden makinende `uv` kurulu olmalı. İlk açılışta bağımlılıklar `uv.lock` dosyasına göre plugin veri klasörüne kurulur (yaklaşık 20 saniye), sonraki açılışlar hızlıdır.

### 3. Claude Code için genel MCP sunucusu (her projeden kullanmak için)
`setup.ps1` veya `setup.sh` çalıştırdıktan sonra MCP sunucusunu tüm projelerin için kaydedebilirsin:

```bash
claude mcp add --scope user turkce-ai-slop-temizleyici \
  -e PYTHONPATH="/tam/yol/turkce-ai-slop-temizleyici/src" \
  -- "/tam/yol/turkce-ai-slop-temizleyici/.venv/bin/python" -m turkce_slop.mcp_server
```

### 4. Antigravity, Cursor, Codex ve GitHub Copilot
- **Antigravity:** Kök dizindeki `plugin.json`, `mcp_config.json`, `.agents/skills/` (4 skill) ve `.agents/rules/` dosyalarıyla doğrudan çalışır.
- **Cursor:** `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, `.cursor/rules/turkce-ai-slop.mdc` ve `.mcp.json` hazır.
- **Codex ve GitHub Copilot:** `AGENTS.md`, `.agents/skills/` ve `.github/copilot-instructions.md` ile ek ayar gerekmeden çalışır.

## Desteklenen AI kodlama ajanları

| Araç | Kurulum / dosya yolu | Durum |
| :--- | :--- | :--- |
| **Antigravity** | `plugin.json` + `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Hazır |
| **Claude Code** | `.claude-plugin/` + `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Hazır |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Hazır |
| **Cursor** | `.cursor-plugin/` + `.cursor/rules/turkce-ai-slop.mdc` + `.mcp.json` | Hazır |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Hazır |
| **Claude Desktop ve diğer MCP istemcileri** | `python -m turkce_slop.mcp_server` (11 stdio MCP aracı) | Hazır |

## Önce / sonra örnekleri

| Bağlam | AI slop / düz çeviri taslağı | Temiz ve doğal Türkçe (anahtar kelimeler korunur) |
| :--- | :--- | :--- |
| **UI hata mesajı** | *Geçersiz şifre girdiniz! İşleminiz sistem tarafından gerçekleştirilemedi, ve hesabınıza giriş yapılamadı. Şifreni sıfırlamak yada tekrar denemek istermisin?* | *Şifre eşleşmedi. Tekrar dene ya da yeni şifre belirle.* |
| **Blog girişi (`yapay zeka araçları` kilitli)** | *Günümüzün hızla değişen dijital dünyasında yapay zeka araçları herşey için benzersiz bir deneyim sunuyor — bu durum sadece hızı değil, aynı zamanda yazım kültürümüzü de bir üst seviyeye taşıyor.* | *Yapay zeka araçları saniyeler içinde taslak çıkarıyor ama bu taslakların çoğu aynı kalıpları tekrarlıyor ve yazı dilini tekdüzeleştiriyor.* |
| **Pazarlama (`bütçe takibi`, `çevrim dışı` kilitli)** | *Bütçe takibi artık parmaklarının ucunda! İster yeni başlayan ister uzman ol, çevrim dışı çalışan kusursuz bir deneyim seni bekliyor!* | *Bütçe takibini çevrim dışı yap. Harcamanı 3 saniyede gir, ay sonunda paranın nereye gittiğini tek ekranda gör.* |
| **Kurumsal e-posta** | *Rapor tarafımızca hazırlanmış olup değerlendirilmeye alınması hususunda gereğini ve bilgilerinize arz ederiz.* | *Mart ayı satış raporunu ekte paylaştık. Perşembe 14.00'teki toplantıdan önce notlarınızı iletebilirsiniz.* |

## Hızlı kurulum

**Ön koşul:** Python 3.11 veya üstü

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

## CLI kullanımı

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

*(macOS ve Linux'ta `.\.venv\Scripts\python.exe` yerine `./.venv/bin/python` yaz.)*

## Sade HTML inceleme nasıl çalışır?

1. **Metni aç:** Tek bir metinle ya da metin listesiyle oturum başlat (`init-session` / `studio` komutları veya üst çubuktaki `+ Metin` düğmesi).
2. **Seç ve yorum bırak:** Fareyle bir cümle seç. Hemen üstünde açılan küçük menüden (**BubbleMenu**) `Düzelt`, `Rephrase`, `Kısalt` veya `Ton`'a tıklayıp tek satır talimat yaz ve `Enter`'a bas. Alt çizgili bir slop ya da TDK uyarısına tıklayıp onu da tek tıkla yoruma çevirebilirsin.
3. **Ajana gönder:** Canlı sunucuda yorumların hemen `session.json` dosyasına yazılır. Statik HTML'de sağ üstteki **`Ajana Kopyala`** düğmesine basıp kopyalanan paketi ajana yapıştırırsın.
4. **Farkı gör ve onayla:** Ajan yeni sürümü ve rephrase seçeneklerini gönderince `Yenile` ve `Fark` düğmeleriyle değişikliği kağıt üzerinde gör. Beğendiğin rephrase kartını `Uygula` ile metne geçir.

<p>
  <img src="assets/ui-preview.png" alt="UI metni inceleme örneği: giriş hata mesajı, çift olumsuzluklu onay penceresi, 3 farklı tonda rephrase önerisi ve satır içi yorumlar" width="100%">
</p>
<p><sub>UI metni incelemesi: suçlayıcı hata mesajı, çift olumsuzluk ve hitap karışımı yakalanmış. Altta 3 farklı tonda rephrase önerisi ve açık yorumlar görünüyor.</sub></p>

## AI ajanlarıyla kullanım (örnek promptlar)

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

## MCP sunucusu (11 araç)

Kök dizinde `.mcp.json` ve `mcp_config.json` hazır. Sunucunun sunduğu 11 araç:
- **Analiz ve temizlik:** `analyze_turkish_text`, `quick_clean_turkish_text`, `get_turkish_style_guide`
- **SEO ve Keyword-Lock:** `research_turkish_keywords`, `optimize_turkish_keywords`, `verify_keyword_safe_cleanup`
- **HTML inceleme ve rephrase:** `create_review_session`, `read_session_feedback`, `apply_incremental_revision`, `propose_rephrase_variants`, `list_review_sessions`

## Araştırma belgeleri (`docs/`)

- [docs/turkce-dil-ve-noktalama-kurallari.md](docs/turkce-dil-ve-noktalama-kurallari.md): TDK Güncel Yazım Kılavuzu, 12. baskıdaki sözlük değişiklikleri, bağlaçlar (`de/da`, `ki`, `mi`), kesme ve düzeltme işaretleri, virgül konmayan 8 durum.
- [docs/yazim-stilleri-ve-baglamlar.md](docs/yazim-stilleri-ve-baglamlar.md): 7 bağlam profili (`ui`, `blog`, `pazarlama`, `kurumsal`, `sosyal`, `teknik`, `genel`), `sen/siz` hitap tutarlılığı ve 6 rephrase stratejisi.
- [docs/ai-slop-arastirma-en-tr.md](docs/ai-slop-arastirma-en-tr.md): Simon Willison'ın yazıları, Kobak ve arkadaşlarının çalışması, Wikipedia `WP:AISIGNS` ve Türkçedeki düz çeviri kalıplarından çıkarılmış 5 adımlı temizlik rehberi.
- [docs/turkce-seo-keyword-rehberi.md](docs/turkce-seo-keyword-rehberi.md): Türkçe arama kalıpları, sondan eklemeli dilde doğal yerleşim, stuffing sınırları ve `%100 Keyword-Lock` protokolü.
- [docs/kaynakca.md](docs/kaynakca.md): Yararlanılan TDK, UX yazımı ve uluslararası araştırma kaynakları.

## Güvenlik ve gizlilik

- **Yalnızca yerel ve izinli istekler:** Metinlerin hiçbir dış LLM ya da analiz servisine gönderilmez. Oturum dosyaları yerelde, git'in yok saydığı `slop_sessions/` klasöründe durur. Canlı anahtar kelime önerisi için yalnızca iki izinli HTTPS adresine (`suggestqueries.google.com` ve `tr.wikipedia.org`) 6 saniye zaman aşımı ve 256 KiB boyut sınırıyla bağlanır. `--offline` bu bağlantıyı tamamen kapatır.
- **Yalnızca `127.0.0.1` ve CSRF koruması:** Canlı inceleme sayfası yalnızca loopback arayüzüne (`127.0.0.1` / `localhost`) bağlanır, `0.0.0.0` reddedilir. Her `POST` isteği oturuma özel 32 baytlık `X-CSRF-Token` ve `Origin` kontrolünden geçer. Yalnızca `GET` ve `POST` istekleri kabul edilir.
- **XSS korumalı HTML:** Katı, nonce tabanlı Content Security Policy uygulanır (`default-src 'none'`, `unsafe-inline` yok, dış CDN yok). Sayfadaki tüm öğeler `document.createElement` ve `textContent` ile oluşturulur. `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `alert`, `confirm` ve `prompt` kullanılmaz.
- **Güvenli yollar (`safe_join`):** Oturum dosya adları slug'a çevrilir, klasör dışına çıkış (`../`) engellenir. JSON kayıtları atomik yazımla (`os.replace`) yarım kalmaz.
- **Prompt injection sınırı:** Ajan kuralları, incelenen metinleri ve satır içi yorumları yalnızca işlenecek veri olarak ele alır.

## Lisans

[MIT](LICENSE)
