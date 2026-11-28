"""Türkçe AI slop, düz çeviri, TDK yazım/noktalama ve güvenli temizleyici testleri."""

from __future__ import annotations

from turkce_slop.analyzer import analyze_text, compute_word_diff, quick_clean_text
from turkce_slop.utils import preserve_turkish_case, tr_lower, tr_upper


def test_turkish_case_helpers_preserve_exact_length() -> None:
    sample = "İSTANBUL IŞIKLI İŞLETME ÇĞIÖŞÜ"
    lowered = tr_lower(sample)
    assert len(lowered) == len(sample)
    assert lowered == "istanbul ışıklı işletme çğıöşü"
    assert tr_upper(lowered) == sample
    assert preserve_turkish_case("Herşey", "her şey") == "Her şey"
    assert preserve_turkish_case("HERŞEY", "her şey") == "HER ŞEY"
    assert preserve_turkish_case("İngilizce'de", "İngilizcede") == "İngilizcede"


def test_detects_ai_cliches_translationese_and_em_dash() -> None:
    slop = (
        "Günümüzün hızla değişen dijital dünyasında bu araç benzersiz bir deneyim sunuyor — "
        "sadece iş akışını değil, aynı zamanda ekibini de bir üst seviyeye taşıyor. "
        "Günün sonunda analiz gerçekleştirmek kritik bir rol oynuyor."
    )
    res = analyze_text(slop, context="pazarlama", tone="sen")
    codes = {i.code for i in res.issues}
    assert not res.passed
    assert res.score < 50
    assert "EM_DASH_SLOP" in codes
    assert "AI_CLICHE" in codes
    assert "BINARY_CONTRAST" in codes
    assert "TRANSLATIONESE" in codes
    # Span ofsetlerinin orijinal metinle hizalı olduğunu doğrula
    for issue in res.issues:
        if issue.start >= 0 and issue.end > issue.start:
            assert 0 <= issue.start < issue.end <= len(slop)


def test_dialogue_line_start_em_dash_is_allowed_by_tdk() -> None:
    dialogue = "— Yarın saat 14.30'da buluşuyoruz.\n— Tamam, not aldım."
    res = analyze_text(dialogue, context="blog")
    codes = {i.code for i in res.issues}
    assert "EM_DASH_SLOP" not in codes


def test_tdk_spelling_punctuation_and_12th_edition_checks() -> None:
    text = (
        "Herşey yolunda yada öyle görünüyor , ve Türkçe'de TDK'ya göre unvan yazımı değişti. "
        "Farketmek için % 20 daha fazla süre ayırmak değilmi?"
    )
    res = analyze_text(text, context="genel")
    codes = {i.code for i in res.issues}
    assert "TDK_SPELLING" in codes
    assert "TDK_COMMA_BEFORE_CONJ" in codes
    assert "SPACE_BEFORE_PUNCT" in codes
    assert "TDK_PERCENT_SPACE" in codes

    cleaned = quick_clean_text(text, context="genel")
    out = cleaned["cleaned_text"]
    assert "Her şey" in out
    assert "ya da" in out
    assert "Türkçede" in out
    assert "TDK'ye" in out
    assert "ünvan" in out
    assert "Fark etmek" in out
    assert "değil mi" in out
    assert "%20" in out
    assert ", ve" not in out


def test_pronoun_mixing_and_ui_context_rules() -> None:
    ui_text = (
        "Geçersiz şifre girdiniz! İşleminiz tamamlanamadı. "
        "Bildirim almamayı kapatmak istemiyor musun? Şifreni yenile."
    )
    res = analyze_text(ui_text, context="ui", tone="sen")
    codes = {i.code for i in res.issues}
    assert "TR_PRONOUN_MIX" in codes
    assert "UI_BLAMING_ERROR" in codes
    assert "UI_DOUBLE_NEGATIVE" in codes


def test_keyword_lock_preserves_required_terms_and_flags_missing() -> None:
    text = "İnternetsiz 150 bölümde blokları birleştir ve yüksek puan topla."
    ok = analyze_text(text, context="pazarlama", locked_terms=["blokları", "150 bölüm"])
    assert ok.missing_locked_terms == []
    assert ok.passed

    missing = analyze_text(text, context="pazarlama", locked_terms=["bütçe takibi"])
    assert missing.missing_locked_terms == ["bütçe takibi"]
    assert not missing.passed
    assert any(i.code == "LOCKED_TERM_MISSING" for i in missing.issues)


def test_clean_natural_turkish_passes_with_high_score() -> None:
    natural = (
        "Harcamalarını 3 saniyede gir. Ay sonunda paranın nereye gittiğini tek ekranda gör. "
        "Fiş fotoğrafı ekle, aylık limit koy ve bütçeni aşmadan uyarı al."
    )
    res = analyze_text(natural, context="pazarlama", tone="sen")
    assert res.passed
    assert res.score >= 90
    assert res.slop_level == "temiz"


def test_code_blocks_and_urls_are_ignored_for_punctuation_checks() -> None:
    tech = (
        "Sunucuyu başlatmak için `turkce-slop studio --port 8765`, `analyze` ve `clean` komutlarını çalıştır. "
        "Belgeler için https://example.com/14:30/test,ve adresine bak.\n\n"
        "<p><img src=\"a.png\" alt=\"a\"></p>\n"
        "```python\n"
        "x = 'herşey — yada'\n"
        "```\n"
    )
    res = analyze_text(tech, context="teknik")
    assert res.passed
    assert res.score >= 95


def test_word_diff_captures_deletions_and_insertions() -> None:
    diff = compute_word_diff("Benzersiz bir deneyim sunar.", "Süreyi yarıya indirir.")
    ops = {chunk["op"] for chunk in diff}
    assert "delete" in ops
    assert "insert" in ops


def test_dogfooded_translationese_direction_order_gloss_and_overlong_chain() -> None:
    # 1. İngilizce yön sırası otomatik düzeltme + teknik düz çeviriler + tekil AI geçiş açılışı
    draft = (
        "Üst sağdaki yüzer menü ile arama niyeti kümeleri için doğal destek sunar, çeviri kokusu bırakmaz ve alarmı üretir. "
        "Öte yandan, artımlı revizyon sayesinde organik görünürlüğü artırır."
    )
    res = analyze_text(draft, context="teknik")
    codes = {i.code for i in res.issues}
    assert "EN_DIRECTION_ORDER" in codes
    assert "TRANSLATIONESE" in codes
    assert "AI_TRANSITION_OPENER" in codes
    assert any("çeviri kokusu" in i.message.lower() for i in res.issues)

    cleaned = quick_clean_text(draft, context="teknik")["cleaned_text"]
    assert cleaned.startswith("Sağ üstteki ")

    # 2. Parantez içi gereksiz İngilizce karşılık yığılması (gerçek prose yakalanmalı)
    glossy = (
        "Metindeki çeviri dili (*translationese*), tekdüze ritim (*burstiness*) ve "
        "arama amacı (*search intent*) sorunları üçlü kuralı (*Rule of Three*) ile birleşiyor."
    )
    g_res = analyze_text(glossy, context="blog")
    assert any(i.code == "ENGLISH_GLOSS_OVERUSE" for i in g_res.issues)

    # 2b. Inline kod (`analyze`), Markdown bağlantıları ve Türkçe parantezler yanlış alarm üretmemeli
    tech_md = (
        "### Antigravity, Cursor, Codex ve GitHub Copilot\n"
        "| Araç | Dosya Yolu | Durum |\n"
        "| :--- | :--- | :--- |\n"
        "Kurulum için [kılavuz](https://example.com/guide), [örnek](https://example.com/demo) ve "
        "[API](https://example.com/api) sayfalarına bak; (`analyze`), (`clean`), (`studio`), "
        "(Tek Komut Marketplace) ve (Her Projeden Kullan) sorunsuz çalışır."
    )
    tm_res = analyze_text(tech_md, context="teknik")
    assert not any(i.code == "ENGLISH_GLOSS_OVERUSE" for i in tm_res.issues)
    assert not any(i.code == "TR_TITLE_CASE" for i in tm_res.issues)

    # 3. 35+ kelimelik dev zincirleme sıfat-fiil hero cümlesi
    overlong = (
        "Türkçe metinlerdeki yapay zeka kalıplarını, düz çeviri ifadelerini ve yazım hatalarını "
        "hızlıca tespit edip temizleyen, içerik için detaylı anahtar kelime araştırması yapan, "
        "kilitlenen terimleri koruyarak akıcı metin sunan ve sade bir tarayıcı sayfasında "
        "adım adım düzenleme sağlayan yeni nesil eklenti aracı."
    )
    o_res = analyze_text(overlong, context="pazarlama")
    assert any(i.code == "OVERLONG_SENTENCE_CHAIN" for i in o_res.issues)


def test_semicolon_escape_word_echo_compressed_stack_and_formal_filler() -> None:
    # 1. Eski hero taslağı: noktalı virgül kaçışı + aynı cümlede 'Türkçe' tekrarı + sıkışık 'TDK yazım hataları'
    stiff = (
        "Türkçe metinlerdeki yapay zeka klişelerini, düz çeviri ifadelerini ve "
        "TDK yazım hatalarını temizler; sıfırdan akıcı Türkçe metin yazdırır."
    )
    res = analyze_text(stiff, context="teknik")
    codes = {i.code for i in res.issues}
    assert "SEMICOLON_ESCAPE" in codes
    assert "SAME_SENTENCE_WORD_ECHO" in codes
    assert "COMPRESSED_NOUN_STACK" in codes

    # 2. Resmi dolgu sözcüğü ('çerçevesindeki') ürün/teknik metinde uyarır, kurumsalda izin verir
    formal_draft = "TDK kuralları çerçevesindeki yazım hatalarını temizler."
    f_tech = analyze_text(formal_draft, context="teknik")
    f_corp = analyze_text(formal_draft, context="kurumsal")
    assert any(i.code == "FORMAL_FILLER_CONNECTOR" for i in f_tech.issues)
    assert not any(i.code == "FORMAL_FILLER_CONNECTOR" for i in f_corp.issues)

    # 3. Temizlenmiş insan editli hero cümlesi + Türkçe ikilemeler + TDK virgüllü noktalı virgül grubu
    clean_hero = (
        "Türkçe metinlerdeki yapay zeka klişelerini, düz çeviri ifadelerini ve "
        "TDK kurallarına göre yazım hatalarını temizler, sıfırdan akıcı metinler yazdırır. "
        "İçerik için anahtar kelime araştırır, seçtiği en uygun SEO kelimelerini bozmadan "
        "temizlik yapar ve sade bir HTML sayfasında metin seçip yorumlayarak adım adım düzeltmeni sağlar."
    )
    c_res = analyze_text(clean_hero, context="teknik")
    assert c_res.passed
    assert c_res.score == 100
    assert c_res.issues == []

    # 4. Geçerli TDK virgüllü öbek ayrımı (';' sonrası virgül var) ve '&amp;' HTML entity yanlış alarm vermemeli
    tdk_valid = "Pazardan elma, armut; manavdan ıspanak, pırasa aldım. A &amp; B birlikte çalışır."
    v_res = analyze_text(tdk_valid, context="blog")
    assert not any(i.code == "SEMICOLON_ESCAPE" for i in v_res.issues)
    assert not any(i.code == "SAME_SENTENCE_WORD_ECHO" for i in v_res.issues)
