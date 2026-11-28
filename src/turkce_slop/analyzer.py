"""Türkçe AI Slop, Düz Çeviri ve TDK Yazım/Noktalama analiz motoru + güvenli mekanik temizleyici."""

from __future__ import annotations

import difflib
import re
import statistics
from typing import Any

from .config import CONTEXT_PROFILES, normalize_context, normalize_tone
from .models import AnalysisMetrics, AnalysisResult, Issue
from .rules_tr import (
    AI_CLICHE_RULES,
    DIRECTION_ORDER_RULES,
    ROBOTIC_TRANSITION_OPENERS,
    SEN_TONE_RE,
    SIZ_TONE_RE,
    STRONG_AI_TRANSITION_RE,
    STRUCTURAL_REGEX_RULES,
    TDK_SPELLING_RULES,
    TRANSLATIONESE_RULES,
)
from .utils import mask_code_and_urls, preserve_turkish_case, tr_lower

_WORD_RE = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_PRO_DROP_OPENER_RE = re.compile(r"^(?:sen|siz|biz|o)\b")
_ILLEGAL_COMMA_CONJ_RE = re.compile(r",\s+(ve|veya|yahut|ya\s+da)\b")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"[^\s\n]([ \t]+)([,.;:!?])")
_PERCENT_SPACE_RE = re.compile(r"%\s+(\d)")
_COLON_HOUR_RE = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
_MULTI_PUNCT_RE = re.compile(r"(!{2,}|\?{2,})")
_BOLD_BULLET_LINE_RE = re.compile(r"^\s*[-*•]\s+\*\*[^*\n]{2,60}\*\*\s*[:\-]?")
_EMOJI_HEADING_RE = re.compile(r"^\s*#{1,4}\s+[^\n]*[\U0001F300-\U0001FAFF\u2600-\u27BF]")
_TR_TITLE_SMALL_WORDS: frozenset[str] = frozenset({"ve", "ile", "ya", "da", "de", "mi", "mı", "mu", "mü", "veya", "ki"})
_TR_PROPER_BRANDS: frozenset[str] = frozenset({
    "claude", "code", "cursor", "codex", "github", "copilot", "antigravity",
    "google", "openai", "anthropic", "python", "windows", "macos", "linux",
    "wikipedia", "chrome", "firefox", "notion", "lex", "redline", "docker",
    "mcp", "cli", "api", "tdk", "seo", "aso", "hitl", "html", "css", "json", "readme",
})
_TR_ASCII_WORDS: frozenset[str] = frozenset({
    "tek", "her", "bir", "ve", "ile", "komut", "kullan", "projeden", "proje",
    "dosya", "klasor", "metin", "ekran", "sayfa", "hemen", "yerel", "canli",
    "fark", "yeni", "eski", "ana", "son", "ilk", "kisa", "uzun", "kolay", "sade",
    "temiz", "ton", "dil", "kod", "kelime", "buton", "arama", "kurulum", "destek",
    "icin", "olan", "gibi", "kadar", "sonra", "once", "daha", "en", "az", "tam",
    "varsayilan", "otomatik", "manuel", "kilitli", "koruma", "uyumlu",
})
_ECHO_STOPWORDS: frozenset[str] = frozenset({
    "olarak", "kadar", "sonra", "önce", "diğer", "bütün", "kendi", "ancak",
    "fakat", "çünkü", "ayrıca", "değil", "vardır", "sağlar", "bulunur", "karşı",
    "doğru", "yanlış", "sadece", "yalnızca", "birlikte", "şekilde", "tarafından",
    "herkes", "birçok", "hiçbir", "olmadan", "yerine", "örneğin", "mesela",
    "artık", "henüz", "zaten", "belki", "mutlaka", "böylece", "üzerinde",
    "üzerinden", "içinde", "arasında", "küçük", "büyük", "yüksek", "düşük",
    "farklı", "birer", "kendi", "ister", "hemen", "şimdi", "bugün", "yarın",
})
_HTML_ENTITY_SEMI_RE = re.compile(r"&[A-Za-z0-9#]{1,12};")
_TR_PARTICIPLE_RE = re.compile(r"\b[a-zçğıöşü]{4,}(?:yan|yen|an|en|dığı|diği|duğu|düğü|tığı|tiği|tuğu|tüğü)\b")
# Parantez içinde İngilizce çeviri/terim çiftlemesi: (*burstiness*), (search intent), (Rule of Three)
_EN_GLOSS_RE = re.compile(r"\(\s*\*?([A-Za-z][A-Za-z\-]{2,}(?:\s+[A-Za-z][A-Za-z\-]{1,}){0,3})\*?\s*\)")
_EN_GLOSS_IGNORE: frozenset[str] = frozenset({
    "api", "cli", "mcp", "csp", "tdk", "seo", "aso", "url", "ssl", "tls", "sql",
    "json", "html", "css", "xml", "csv", "pdf", "png", "svg", "gif", "mp4",
    "utf", "http", "https", "csrf", "xss", "ssrf", "mit", "gpl", "bsd", "cc0",
    "pass", "fail", "diff", "ui", "ux", "b2b", "b2c", "saas", "llm", "hitl",
    "windows", "macos", "linux", "powershell", "python", "github", "docker",
    "enter", "esc", "tab", "ctrl", "alt", "shift", "get", "post", "put", "delete",
    "sen", "siz", "oto", "blog", "genel", "teknik", "kurumsal", "sosyal", "pazarlama",
    "turkce", "english", "rephrase", "audit", "detect", "edit", "lock", "verify",
    "studio", "bubblemenu", "git-ignored", "long-tail", "stuffing",
})


def _excerpt(text: str, start: int, end: int, pad: int = 18) -> str:
    lo = max(0, start - pad)
    hi = min(len(text), end + pad)
    return text[lo:hi].replace("\n", " ").strip()


def _is_locked(phrase_low: str, locked_low: set[str]) -> bool:
    if not locked_low:
        return False
    return phrase_low in locked_low or any(
        phrase_low in lk or lk in phrase_low for lk in locked_low if len(lk) >= 4
    )


def _count_locked_term(text_low: str, term: str) -> int:
    """Türkçenin sondan eklemeli ve yumuşamalı yapısına uygun kilitli terim kök eşleşmesi."""
    term_low = tr_lower(term.strip())
    if not term_low:
        return 0
    variants = [term_low]
    parts = term_low.split()
    last = parts[-1]
    soft = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}
    if len(last) >= 4 and last[-1] in soft:
        variants.append(" ".join(parts[:-1] + [last[:-1] + soft[last[-1]]]))
    unsoft = {"b": "p", "c": "ç", "d": "t", "ğ": "k"}
    if len(last) >= 5 and last[-1] in "ıiuü" and len(parts) >= 2:
        trimmed = last[:-1]
        variants.append(" ".join(parts[:-1] + [trimmed]))
        if trimmed[-1] in unsoft:
            variants.append(" ".join(parts[:-1] + [trimmed[:-1] + unsoft[trimmed[-1]]]))
    seen_starts: set[int] = set()
    for variant in variants:
        escaped = re.escape(variant)
        pattern = re.compile(rf"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9]){escaped}[a-zçğıöşü']*")
        for m in pattern.finditer(text_low):
            seen_starts.add(m.start())
    return len(seen_starts)


def _split_sentences(masked_text: str) -> list[str]:
    stripped = masked_text.strip()
    if not stripped:
        return []
    raw_parts = _SENTENCE_SPLIT_RE.split(stripped)
    return [part.strip() for part in raw_parts if len(_WORD_RE.findall(part)) >= 2]


def _check_title_case_lines(raw_text: str, masked_text: str, issues: list[Issue], next_id: list[int]) -> int:
    """Türkçe başlık/UI satırlarında İngilizce tarzı Her Kelime Büyük tuzağını yakalar."""
    penalty = 0
    offset = 0
    for line in masked_text.splitlines(keepends=True):
        stripped = line.strip()
        line_len = len(line)
        # Markdown tablo satırlarını (`| Sütun 1 | Sütun 2 |`) Title Case sayma
        if stripped.startswith("|"):
            offset += line_len
            continue
        is_heading = stripped.startswith("#")
        clean_line = stripped.lstrip("# ").strip()
        words = _WORD_RE.findall(clean_line)
        if len(words) >= 4 and not clean_line.isupper():
            alpha_words = [w for w in words if any(ch.isalpha() for ch in w)]
            check_words = [
                w for w in alpha_words
                if tr_lower(w) not in _TR_TITLE_SMALL_WORDS
                and tr_lower(w) not in _TR_PROPER_BRANDS
            ]
            if len(check_words) >= 4 and all(w[0].isupper() and not w.isupper() for w in check_words):
                # Only flag headings or short standalone UI/marketing lines
                if is_heading or len(words) <= 10:
                    start = offset + line.find(stripped)
                    end = start + len(stripped)
                    next_id[0] += 1
                    issues.append(
                        Issue(
                            id=f"ISS-{next_id[0]:03d}",
                            severity="warning",
                            category="punctuation",
                            code="TR_TITLE_CASE",
                            message="İngilizce tarzı 'Her Kelime Büyük' (Title Case) yazımı tespit edildi.",
                            suggestion="Türkçe başlık ve arayüz etiketlerinde TDK cümle düzeni kullan (yalnızca ilk kelime ve özel adlar büyük).",
                            start=start,
                            end=end,
                            excerpt=raw_text[start:end][:90],
                            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
                        )
                    )
                    penalty += 6
        offset += line_len
    return penalty


def analyze_text(
    text: str,
    context: str = "genel",
    tone: str = "oto",
    locked_terms: list[str] | None = None,
) -> AnalysisResult:
    """Türkçe metni AI slop, düz çeviri, TDK yazım/noktalama, ritim ve bağlam kurallarına göre analiz eder."""
    raw = text or ""
    ctx = normalize_context(context)
    profile = CONTEXT_PROFILES[ctx]
    eff_tone = normalize_tone(tone)
    if eff_tone == "oto":
        eff_tone = profile.default_tone

    locked = [t.strip() for t in (locked_terms or []) if t and t.strip()]
    locked_low = {tr_lower(t) for t in locked}

    masked = mask_code_and_urls(raw)
    masked_low = tr_lower(masked)
    raw_low = tr_lower(raw)

    issues: list[Issue] = []
    next_id = [0]
    penalty = 0

    def add_issue(
        severity: str,
        category: str,
        code: str,
        message: str,
        suggestion: str,
        issue_penalty: int,
        start: int = -1,
        end: int = -1,
        excerpt_val: str = "",
        rule_ref: str = "",
        auto_fixable: bool = False,
        replacement: str = "",
    ) -> None:
        nonlocal penalty
        next_id[0] += 1
        issues.append(
            Issue(
                id=f"ISS-{next_id[0]:03d}",
                severity=severity,
                category=category,
                code=code,
                message=message,
                suggestion=suggestion,
                start=start,
                end=end,
                excerpt=excerpt_val or (_excerpt(raw, start, end) if start >= 0 and end > start else ""),
                rule_ref=rule_ref,
                auto_fixable=auto_fixable,
                replacement=replacement,
            )
        )
        penalty += issue_penalty

    # 1. Uzun Tire (—) ve Orta Tire (–) Kontrolü (Satır başı konuşma çizgisi hariç!)
    for m in re.finditer(r"\u2014", masked):
        idx = m.start()
        line_start = masked.rfind("\n", 0, idx) + 1
        prefix = masked[line_start:idx]
        if prefix.strip() == "":
            # TDK'ye göre satır başındaki uzun çizgi konuşma çizgisidir; izin ver.
            continue
        add_issue(
            severity="error",
            category="punctuation",
            code="EM_DASH_SLOP",
            message="Cümle içi uzun tire (—) kullanımı tespit edildi. Türkçede uzun çizgi yalnızca satır başı konuşma çizgisidir.",
            suggestion="Ara cümle yerine virgül, nokta (iki kısa cümle) veya parantez kullan.",
            issue_penalty=14,
            start=idx,
            end=idx + 1,
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement=",",
        )

    for m in re.finditer(r"\u2013", masked):
        add_issue(
            severity="warning",
            category="punctuation",
            code="EN_DASH_STYLE",
            message="Orta tire (–) kullanımı tespit edildi.",
            suggestion="Aralıklar ve ilişkiler için standart kısa çizgi (-) veya virgül kullan.",
            issue_penalty=6,
            start=m.start(),
            end=m.end(),
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement="-",
        )

    # 2. Kilitli Terim (Keyword-Lock) Kontrolü
    missing_locked: list[str] = []
    for term in locked:
        if _count_locked_term(raw_low, term) == 0:
            missing_locked.append(term)
            add_issue(
                severity="error",
                category="keyword_lock",
                code="LOCKED_TERM_MISSING",
                message=f"Kilitli terim metinde bulunamadı: '{term}'.",
                suggestion=f"'{term}' terimini bozmadan cümlenin doğal bir parçası olarak geri ekle.",
                issue_penalty=20,
                excerpt_val=term,
                rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
            )

    # 3. Türkçe AI Slop Klişeleri & Düz Çeviri Sözlüğü
    cliche_count = 0
    translationese_count = 0
    for rule in AI_CLICHE_RULES + TRANSLATIONESE_RULES:
        if _is_locked(rule.phrase, locked_low):
            continue
        pat = re.compile(rf"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9]){re.escape(rule.phrase)}")
        for m in pat.finditer(masked_low):
            if rule.category == "ai_cliche":
                cliche_count += 1
            else:
                translationese_count += 1
            add_issue(
                severity=rule.severity,
                category=rule.category,
                code="AI_CLICHE" if rule.category == "ai_cliche" else "TRANSLATIONESE",
                message=(
                    f"AI klişesi tespit edildi: '{raw[m.start():m.end()]}'."
                    if rule.category == "ai_cliche"
                    else f"Düz çeviri / zayıf kalıp tespit edildi: '{raw[m.start():m.end()]}'."
                ),
                suggestion=rule.suggestion,
                issue_penalty=rule.penalty,
                start=m.start(),
                end=m.end(),
                rule_ref=rule.rule_ref,
            )

    # 4. Yapısal ve Bağlamsal Regex Kuralları
    passive_hits = 0
    for rrule in STRUCTURAL_REGEX_RULES:
        if rrule.contexts and ctx not in rrule.contexts:
            continue
        for m in rrule.pattern.finditer(masked_low):
            if rrule.code in ("BUREAUCRATIC_PASSIVE", "TARAFINDAN_PASSIVE"):
                passive_hits += 1
                translationese_count += 1
            add_issue(
                severity=rrule.severity,
                category=rrule.category,
                code=rrule.code,
                message=rrule.message,
                suggestion=rrule.suggestion,
                issue_penalty=rrule.penalty,
                start=m.start(),
                end=m.end(),
                rule_ref=rrule.rule_ref,
            )

    # 5. TDK Yazım, 12. Baskı Sözlük ve İngilizce Yön Sırası Kontrolleri
    tdk_issue_count = 0
    for srule in TDK_SPELLING_RULES:
        if _is_locked(srule.wrong, locked_low):
            continue
        pat = re.compile(
            rf"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9']){re.escape(srule.wrong)}(?![A-Za-zÇĞİÖŞÜçğıöşü0-9'])"
        )
        for m in pat.finditer(masked_low):
            tdk_issue_count += 1
            orig = raw[m.start():m.end()]
            rep = preserve_turkish_case(orig, srule.correct)
            add_issue(
                severity=srule.severity,
                category="tdk_spelling",
                code="TDK_SPELLING",
                message=f"TDK yazım uyarısı: '{orig}' -> '{rep}'. {srule.reason}",
                suggestion=f"'{rep}' olarak düzelt.",
                issue_penalty=srule.penalty,
                start=m.start(),
                end=m.end(),
                rule_ref=srule.rule_ref,
                auto_fixable=srule.auto_fixable,
                replacement=rep,
            )

    # 5b. İngilizce yön sırası düz çevirisi ('üst sağdaki' -> 'sağ üstteki')
    dir_occupied: list[tuple[int, int]] = []
    for drule in DIRECTION_ORDER_RULES:
        if _is_locked(drule.wrong, locked_low):
            continue
        pat = re.compile(
            rf"(?<![A-Za-zÇĞİÖŞÜçğıöşü0-9']){re.escape(drule.wrong)}(?![A-Za-zÇĞİÖŞÜçğıöşü0-9'])"
        )
        for m in pat.finditer(masked_low):
            if any(not (m.end() <= s or m.start() >= e) for s, e in dir_occupied):
                continue
            dir_occupied.append((m.start(), m.end()))
            translationese_count += 1
            orig = raw[m.start():m.end()]
            rep = preserve_turkish_case(orig, drule.correct)
            add_issue(
                severity=drule.severity,
                category="translationese",
                code="EN_DIRECTION_ORDER",
                message=f"İngilizce yön sırası düz çevirisi: '{orig}' -> '{rep}'. {drule.reason}",
                suggestion=f"'{rep}' olarak düzelt.",
                issue_penalty=drule.penalty,
                start=m.start(),
                end=m.end(),
                rule_ref="docs/ai-slop-arastirma-en-tr.md",
                auto_fixable=True,
                replacement=rep,
            )

    # 5c. Tekil güçlü AI geçiş açılışlarını tam karakter aralığıyla vurgula ('Öte yandan,', 'Bununla birlikte,' vb.)
    for m in STRONG_AI_TRANSITION_RE.finditer(masked_low):
        phrase_start = m.start(1)
        phrase_end = m.end(1)
        if _is_locked(masked_low[phrase_start:phrase_end], locked_low):
            continue
        orig_phrase = raw[phrase_start:phrase_end]
        add_issue(
            severity="warning",
            category="rhythm",
            code="AI_TRANSITION_OPENER",
            message=f"Yapay zeka geçiş açılışı tespit edildi: '{orig_phrase}'.",
            suggestion="Cümleyi bağlaçsız aç veya doğal Türkçe geçiş kullan ('ama', 'oysa', 'yine de', 'fakat').",
            issue_penalty=5,
            start=phrase_start,
            end=phrase_end,
            rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        )

    # 5d. Parantez içi gereksiz İngilizce karşılık yığılması: (*burstiness*), (search intent)
    gloss_matches: list[tuple[int, int, str]] = []
    for m in _EN_GLOSS_RE.finditer(masked):
        # Markdown bağlantı hedeflerini (`[metin](...)`) ve maskelenmiş kod/URL dilimlerini atla
        if m.start() > 0 and raw[m.start() - 1] == "]":
            continue
        if raw[m.start():m.end()] != m.group(0):
            continue
        term = m.group(1).strip()
        term_low = term.lower()
        # Tümü büyük kısaltmalar (API, TDK) veya tek kısa bilinen teknik kelimeler hariç
        if term.isupper() or term_low in _EN_GLOSS_IGNORE:
            continue
        # Türkçe karakter veya yaygın Türkçe ASCII kelime içeren parantezleri (örn. '(Her Projeden Kullan)') atla
        if re.search(r"[çğıöşüÇĞİÖŞÜ]", term):
            continue
        tokens = [t for t in re.split(r"[\s\-]+", term_low) if t]
        if any(tok in _TR_ASCII_WORDS for tok in tokens):
            continue
        gloss_matches.append((m.start(), m.end(), term))
    if len(gloss_matches) >= 3:
        first_s, first_e, _ = gloss_matches[0]
        examples = ", ".join(f"({g[2]})" for g in gloss_matches[:4])
        add_issue(
            severity="warning",
            category="translationese",
            code="ENGLISH_GLOSS_OVERUSE",
            message=f"Metinde {len(gloss_matches)} kez parantez içinde İngilizce karşılık kullanılmış: {examples}.",
            suggestion="Türkçe karşılığı zaten açıksa parantez içi İngilizce tekrarları sil; yalnızca zorunlu teknik terimleri bırak.",
            issue_penalty=6,
            start=first_s,
            end=first_e,
            rule_ref="docs/ai-slop-arastirma-en-tr.md",
        )

    # 5e. Aşırı uzun ve zincirleme sıfat-fiil cümlesi (LLM'lerin tek cümlede 35+ kelime yığması)
    sent_cursor = 0
    for seg in re.finditer(r"[^.!?\n]+[.!?]?", masked):
        chunk = seg.group(0).strip()
        if not chunk or chunk.startswith("#") or chunk.startswith("|"):
            continue
        c_words = _WORD_RE.findall(chunk)
        wc = len(c_words)
        participles = _TR_PARTICIPLE_RE.findall(tr_lower(chunk))
        max_words = 34 if ctx in ("ui", "pazarlama", "sosyal", "teknik") else 42
        if wc >= max_words and len(participles) >= 3:
            add_issue(
                severity="warning",
                category="structure",
                code="OVERLONG_SENTENCE_CHAIN",
                message=f"Tek cümlede {wc} kelime ve zincirleme sıfat-fiil yapısı var ({len(participles)} ortaç).",
                suggestion="Nefes kesen uzun cümleyi 2 veya 3 kısa, net Türkçe cümleye böl.",
                issue_penalty=7,
                start=seg.start(),
                end=min(seg.end(), seg.start() + 90),
                rule_ref="docs/ai-slop-arastirma-en-tr.md",
            )
            sent_cursor += 1
            if sent_cursor >= 2:
                break

    # 6. TDK Noktalama Kontrolleri
    punct_issue_count = 0

    # 6a. Bağlaçlardan önce virgül (TDK: ve, veya, yahut, ya da öncesi virgül yasak)
    for m in _ILLEGAL_COMMA_CONJ_RE.finditer(masked_low):
        punct_issue_count += 1
        conj = raw[m.start(1):m.end(1)]
        add_issue(
            severity="error",
            category="punctuation",
            code="TDK_COMMA_BEFORE_CONJ",
            message=f"TDK kuralı: '{conj}' bağlacından önce virgül konmaz.",
            suggestion=f"Virgülü kaldır: ' {conj}'.",
            issue_penalty=7,
            start=m.start(),
            end=m.end(),
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement=f" {conj}",
        )

    # 6b. Noktalama işaretinden önce gereksiz boşluk
    for m in _SPACE_BEFORE_PUNCT_RE.finditer(masked):
        punct_issue_count += 1
        punct = m.group(2)
        add_issue(
            severity="warning",
            category="punctuation",
            code="SPACE_BEFORE_PUNCT",
            message=f"'{punct}' işaretinden önce gereksiz boşluk bırakılmış.",
            suggestion=f"İşareti önceki kelimeye bitişik yaz: '{punct}'.",
            issue_penalty=4,
            start=m.start(1),
            end=m.end(2),
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement=punct,
        )

    # 6c. Yüzde işareti sonrası boşluk (% 25 -> %25)
    for m in _PERCENT_SPACE_RE.finditer(masked):
        punct_issue_count += 1
        add_issue(
            severity="warning",
            category="punctuation",
            code="TDK_PERCENT_SPACE",
            message="TDK kuralı: Yüzde işareti (%) ile sayı arasında boşluk bırakılmaz.",
            suggestion=f"'%{m.group(1)}' şeklinde bitişik yaz.",
            issue_penalty=4,
            start=m.start(),
            end=m.end(),
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement=f"%{m.group(1)}",
        )

    # 6d. Saat yazımında iki nokta yerine nokta (blog / kurumsal modda uyarı)
    if profile.strict_tdk_hours:
        for m in _COLON_HOUR_RE.finditer(masked):
            punct_issue_count += 1
            hh, mm = m.group(1), m.group(2)
            add_issue(
                severity="info",
                category="punctuation",
                code="TDK_HOUR_DOT",
                message=f"TDK kuralı: Saat ve dakika arasına iki nokta değil nokta konur ('{hh}:{mm}' -> '{hh}.{mm}').",
                suggestion=f"Düz metinde '{hh}.{mm}' kullan.",
                issue_penalty=2,
                start=m.start(),
                end=m.end(),
                rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
                auto_fixable=True,
                replacement=f"{hh}.{mm}",
            )

    # 6e. Çift/çoklu ünlem veya soru işareti
    for m in _MULTI_PUNCT_RE.finditer(masked):
        punct_issue_count += 1
        single = m.group(1)[0]
        add_issue(
            severity="warning",
            category="punctuation",
            code="REPEATED_PUNCTUATION",
            message=f"Tekrarlı noktalama işareti ('{m.group(1)}') metni yapay ve amatör gösterir.",
            suggestion=f"Tek '{single}' kullan veya kaldır.",
            issue_penalty=5,
            start=m.start(),
            end=m.end(),
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
            auto_fixable=True,
            replacement=single,
        )

    # 6f. Başlık / UI Title Case kontrolü
    if profile.strict_title_case_check or "#" in masked:
        tc_penalty = _check_title_case_lines(raw, masked, issues, next_id)
        if tc_penalty:
            punct_issue_count += 1
            penalty += tc_penalty

    # 6g. Noktalı virgül (;) kaçışı (AI'ın uzun tire yasağı sonrası soğuk ';' bağlama refleksi)
    entity_semi_positions = {m.end() - 1 for m in _HTML_ENTITY_SEMI_RE.finditer(raw)}
    semi_positions: list[int] = []
    short_splice_pos: int | None = None
    for seg in re.finditer(r"[^.!?\n]+[.!?]?", masked):
        chunk = seg.group(0)
        stripped_chunk = chunk.strip()
        if not stripped_chunk or stripped_chunk.startswith("|") or stripped_chunk.startswith("#"):
            continue
        seg_semis = [
            seg.start() + m.start()
            for m in re.finditer(r";", chunk)
            if (seg.start() + m.start()) not in entity_semi_positions
        ]
        if not seg_semis:
            continue
        semi_positions.extend(seg_semis)
        # TDK'ye göre virgüllü grupları ayırmayan kısa cümle içi ';' kaçışı (özellikle tanıtım/teknik metinlerde)
        if short_splice_pos is None and len(seg_semis) == 1 and ctx in ("pazarlama", "teknik", "genel"):
            rel_idx = seg_semis[0] - seg.start()
            right_part = chunk[rel_idx + 1:]
            if len(_WORD_RE.findall(chunk)) <= 28 and "," not in right_part:
                short_splice_pos = seg_semis[0]

    raw_sent_est = max(1, len(_split_sentences(masked)))
    if semi_positions and (
        ctx in ("ui", "sosyal")
        or (len(semi_positions) >= 2 and len(semi_positions) / raw_sent_est >= 0.35)
        or short_splice_pos is not None
    ):
        flag_pos = short_splice_pos if short_splice_pos is not None else semi_positions[0]
        punct_issue_count += 1
        add_issue(
            severity="warning",
            category="punctuation",
            code="SEMICOLON_ESCAPE",
            message=(
                f"Noktalı virgül (;) kaçışı tespit edildi ({len(semi_positions)} adet); "
                "akışı soğuklaştırıyor."
            ),
            suggestion="Noktalı virgülü kaldır; akışa göre 've', virgül veya nokta ile iki net cümle kur.",
            issue_penalty=5,
            start=flag_pos,
            end=flag_pos + 1,
            rule_ref="docs/ai-slop-arastirma-en-tr.md",
        )

    # 7. Cümle Ritim (Burstiness), Mekanik Geçişler ve Gizli Özne Analizi
    sentences = _split_sentences(masked)
    words = _WORD_RE.findall(masked)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", raw.strip()) if p.strip()]
    word_count = len(words)
    sentence_count = len(sentences)
    paragraph_count = len(paragraphs)

    sent_lengths = [len(_WORD_RE.findall(s)) for s in sentences]
    avg_words = round(statistics.mean(sent_lengths), 1) if sent_lengths else 0.0
    stdev_words = round(statistics.pstdev(sent_lengths), 1) if len(sent_lengths) >= 2 else 0.0

    if sentence_count < 4:
        burstiness_label = "yetersiz_veri"
    elif avg_words >= 10 and stdev_words < 2.4:
        burstiness_label = "monoton"
        add_issue(
            severity="warning",
            category="rhythm",
            code="LOW_BURSTINESS",
            message=f"Cümle uzunlukları çok monoton (ort. {avg_words} kelime, std sapma {stdev_words}).",
            suggestion="Kısa ve vurucu cümlelerle (4-8 kelime) açıklamalı cümleleri (14-22 kelime) karıştır.",
            issue_penalty=8,
            rule_ref="docs/ai-slop-arastirma-en-tr.md",
        )
    elif avg_words < 5 and ctx in ("blog", "kurumsal"):
        burstiness_label = "cok_kisa"
    else:
        burstiness_label = "dengeli"

    # Mekanik geçiş ve tekrarlı cümle başlangıçları
    first_words: list[str] = []
    robotic_opener_count = 0
    pro_drop_opener_count = 0
    for sent in sentences:
        toks = _WORD_RE.findall(tr_lower(sent))
        if not toks:
            continue
        fw = toks[0]
        first_words.append(fw)
        if fw in ROBOTIC_TRANSITION_OPENERS:
            robotic_opener_count += 1
        if _PRO_DROP_OPENER_RE.match(fw):
            pro_drop_opener_count += 1

    if robotic_opener_count >= 2:
        add_issue(
            severity="warning",
            category="rhythm",
            code="ROBOTIC_TRANSITIONS",
            message=f"{robotic_opener_count} cümle mekanik AI geçiş bağlacıyla başlıyor (Ayrıca, Bununla birlikte, Öte yandan vb.).",
            suggestion="Geçişleri azalt; 'ama, oysa, çünkü, üstelik' ile çeşitlendir veya bağlaçsız akış kur.",
            issue_penalty=10,
            rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        )

    for i in range(len(first_words) - 2):
        if first_words[i] == first_words[i + 1] == first_words[i + 2]:
            add_issue(
                severity="warning",
                category="rhythm",
                code="REPEATED_SENTENCE_OPENERS",
                message=f"Üst üste 3 cümle '{first_words[i]}' kelimesiyle başlıyor.",
                suggestion="Cümle girişlerini çeşitlendir.",
                issue_penalty=7,
                rule_ref="docs/ai-slop-arastirma-en-tr.md",
            )
            break

    if pro_drop_opener_count >= 3:
        add_issue(
            severity="warning",
            category="translationese",
            code="PRO_DROP_PRONOUN_OVERUSE",
            message=f"{pro_drop_opener_count} cümle açık kişi zamiriyle (Sen/Siz/Biz/O) başlıyor.",
            suggestion="Türkçede fiil çekimi özneyi zaten verir; gereksiz zamirleri at (gizli özne kullan).",
            issue_penalty=8,
            rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        )

    # 7b. Aynı cümlede gereksiz kelime/sıfat tekrarı (örn. 'Türkçe metinlerdeki ... akıcı Türkçe metin')
    echo_hits = 0
    for seg in re.finditer(r"[^.!?\n]+[.!?]?", masked):
        chunk = seg.group(0)
        stripped_chunk = chunk.strip()
        if (
            not stripped_chunk
            or stripped_chunk.startswith("#")
            or stripped_chunk.startswith("|")
            or "->" in stripped_chunk
        ):
            continue
        tok_matches = list(_WORD_RE.finditer(chunk))
        seen_pos: dict[str, int] = {}
        for idx, tm in enumerate(tok_matches):
            w_low = tr_lower(tm.group(0))
            if (
                len(w_low) < 5
                or not w_low.isalpha()
                or set(w_low) == {"x"}
                or w_low in _ECHO_STOPWORDS
                or _is_locked(w_low, locked_low)
            ):
                continue
            prev_idx = seen_pos.get(w_low)
            if prev_idx is not None and 2 <= (idx - prev_idx) <= 18:
                orig_word = raw[seg.start() + tm.start():seg.start() + tm.end()]
                add_issue(
                    severity="warning",
                    category="rhythm",
                    code="SAME_SENTENCE_WORD_ECHO",
                    message=f"Aynı cümlede '{orig_word}' sözcüğü gereksiz yere tekrarlanmış.",
                    suggestion=f"Bağlam zaten belli olduğu için ikinci '{orig_word}' tekrarını çıkar veya cümleyi sadeleştir.",
                    issue_penalty=5,
                    start=seg.start() + tm.start(),
                    end=seg.start() + tm.end(),
                    rule_ref="docs/ai-slop-arastirma-en-tr.md",
                )
                echo_hits += 1
                break
            seen_pos[w_low] = idx
        if echo_hits >= 2:
            break

    # 8. Hitap Tutarlılığı (Sen vs Siz)
    sen_matches = list(SEN_TONE_RE.finditer(masked_low))
    siz_matches = list(SIZ_TONE_RE.finditer(masked_low))
    if sen_matches and siz_matches:
        pronoun_profile = "karisik"
        first_mix = siz_matches[0] if eff_tone == "sen" else sen_matches[0]
        add_issue(
            severity="error",
            category="tone",
            code="TR_PRONOUN_MIX",
            message="Aynı metinde hem 'sen' hem 'siz' hitabı karışmış.",
            suggestion="Bağlama uygun tek bir hitap dili seç ve metnin tamamında koru.",
            issue_penalty=15,
            start=first_mix.start(),
            end=first_mix.end(),
            rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        )
    elif sen_matches:
        pronoun_profile = "sen"
        if eff_tone == "siz":
            add_issue(
                severity="warning",
                category="tone",
                code="TONE_MISMATCH_SIZ_EXPECTED",
                message=f"Seçili '{profile.label_tr}' / 'siz' profili için metinde 'sen' hitabı kullanılmış.",
                suggestion="Hitabı tutarlı 'siz' diline çevir veya ton profilini 'sen' olarak güncelle.",
                issue_penalty=8,
                start=sen_matches[0].start(),
                end=sen_matches[0].end(),
                rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
            )
    elif siz_matches:
        pronoun_profile = "siz"
        if eff_tone == "sen" and tone != "oto":
            add_issue(
                severity="warning",
                category="tone",
                code="TONE_MISMATCH_SEN_EXPECTED",
                message="Hedef 'sen' tonu için metinde 'siz' hitabı kullanılmış.",
                suggestion="Hitabı samimi ve tutarlı 'sen' diline uyarla.",
                issue_penalty=8,
                start=siz_matches[0].start(),
                end=siz_matches[0].end(),
                rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
            )
    else:
        pronoun_profile = "notr"

    # 9. Biçimlendirme Slop'u (Kalın-ilk madde yığını, başlıklarda emoji, ünlem enflasyonu)
    bold_bullet_run = 0
    max_bold_bullet_run = 0
    for line in raw.splitlines():
        if _BOLD_BULLET_LINE_RE.match(line):
            bold_bullet_run += 1
            max_bold_bullet_run = max(max_bold_bullet_run, bold_bullet_run)
        else:
            bold_bullet_run = 0
    if max_bold_bullet_run >= 4 and ctx in ("blog", "kurumsal", "sosyal", "genel"):
        add_issue(
            severity="warning",
            category="formatting",
            code="BOLD_BULLET_OVERKILL",
            message=f"Üst üste {max_bold_bullet_run} adet '- **Kalın Başlık:** ...' yapay zeka şablon maddesi var.",
            suggestion="Düz paragraf akışı kurulabilecek yerlerde madde şablonunu azalt.",
            issue_penalty=7,
            rule_ref="docs/ai-slop-arastirma-en-tr.md",
        )

    for m in _EMOJI_HEADING_RE.finditer(raw):
        if ctx in ("kurumsal", "teknik", "blog"):
            add_issue(
                severity="warning",
                category="formatting",
                code="EMOJI_IN_HEADING",
                message="Başlık içinde dekoratif emoji kullanımı tespit edildi.",
                suggestion="Başlıkları sade ve temiz metin olarak bırak.",
                issue_penalty=5,
                start=m.start(),
                end=m.end(),
                rule_ref="docs/ai-slop-arastirma-en-tr.md",
            )

    excl_count = masked.count("!")
    allowed_excl = max(1, paragraph_count) * profile.allow_exclamations_per_paragraph
    if excl_count > allowed_excl and excl_count >= 2:
        add_issue(
            severity="warning",
            category="punctuation",
            code="EXCLAMATION_OVERLOAD",
            message=f"'{profile.label_tr}' bağlamı için fazla ünlem işareti var ({excl_count} adet).",
            suggestion="Coşkuyu ünlemle değil, somut bilgiyle ver; ünlemleri azalt.",
            issue_penalty=6,
            rule_ref="docs/turkce-dil-ve-noktalama-kurallari.md",
        )

    # 10. UI uzunluk kontrolü
    if ctx == "ui" and sentence_count == 1 and word_count > 18:
        add_issue(
            severity="warning",
            category="context_rule",
            code="UI_MICROCOPY_TOO_LONG",
            message=f"UI mikro-metni fazla uzun ({word_count} kelime).",
            suggestion="Arayüz mesajını 10-12 kelime altına indir; yalnızca kullanıcı aksiyonuna odaklan.",
            issue_penalty=8,
            rule_ref="docs/yazim-stilleri-ve-baglamlar.md",
        )

    # Skor ve seviye hesabı
    score = max(0, min(100, 100 - penalty))
    if score >= 90 and not any(i.severity == "error" for i in issues):
        slop_level = "temiz"
    elif score >= 75:
        slop_level = "hafif"
    elif score >= 50:
        slop_level = "orta"
    else:
        slop_level = "yogun"

    has_errors = any(i.severity == "error" for i in issues)
    passed = (not has_errors) and (not missing_locked) and score >= 85

    # Span sırasına göre sırala
    issues.sort(key=lambda item: (item.start if item.start >= 0 else 10**9, item.id))

    metrics = AnalysisMetrics(
        char_count=len(raw),
        word_count=word_count,
        sentence_count=sentence_count,
        paragraph_count=paragraph_count,
        avg_sentence_words=avg_words,
        sentence_length_stdev=stdev_words,
        burstiness_label=burstiness_label,
        passive_verb_hits=passive_hits,
        cliche_count=cliche_count,
        translationese_count=translationese_count,
        tdk_issue_count=tdk_issue_count,
        punctuation_issue_count=punct_issue_count,
        pronoun_profile=pronoun_profile,
    )

    return AnalysisResult(
        score=score,
        slop_level=slop_level,
        passed=passed,
        context=ctx,
        tone=eff_tone,
        metrics=metrics,
        issues=issues,
        locked_terms_checked=locked,
        missing_locked_terms=missing_locked,
        rephrase_guidance=list(profile.guidance_tr),
    )


def quick_clean_text(
    text: str,
    context: str = "genel",
    locked_terms: list[str] | None = None,
) -> dict[str, Any]:
    """Yalnızca anlamı değiştirmeyen %100 deterministik TDK ve noktalama düzeltmelerini uygular.

    Not: Klişe kaldırma, cümle kurgusu yenileme ve yeniden ifade (rephrase) anlam değişikliği
    gerektirdiği için tahminle bozulmaz; yapay zeka ajanı + insan geri bildirimi (HITL) ile yapılır.
    """
    original = text or ""
    if not original:
        return {
            "original_text": "",
            "cleaned_text": "",
            "applied_fixes": [],
            "diff": [],
        }

    cleaned = original
    applied: list[dict[str, Any]] = []

    # Çakışan mekanik düzeltmelerin (örn. ' , ve' -> ', ve' -> ' ve') yakınsaması için en fazla 3 geçiş
    for _pass in range(3):
        result = analyze_text(cleaned, context=context, locked_terms=locked_terms)
        fixable = [
            item
            for item in result.issues
            if item.auto_fixable and item.start >= 0 and item.end > item.start
        ]
        if not fixable:
            break

        # Çakışmayan düzeltmeleri soldan sağa seç (önce yüksek ciddiyet / uzun aralık)
        sev_rank = {"error": 0, "warning": 1, "info": 2}
        fixable.sort(key=lambda item: (item.start, sev_rank.get(item.severity, 3), -(item.end - item.start)))
        chosen: list[Issue] = []
        last_end = -1
        for item in fixable:
            if item.start >= last_end:
                chosen.append(item)
                last_end = item.end

        pieces: list[str] = []
        cursor = 0
        pass_changed = False
        for item in chosen:
            pieces.append(cleaned[cursor:item.start])
            before = cleaned[item.start:item.end]
            rep = item.replacement

            # Cümle içi ' — ' deseninde çevresindeki fazla boşlukları temizle
            if item.code == "EM_DASH_SLOP":
                if pieces and pieces[-1].endswith(" "):
                    pieces[-1] = pieces[-1][:-1]
                rep = ","
                if item.end < len(cleaned) and cleaned[item.end] != " ":
                    rep = ", "

            pieces.append(rep)
            cursor = item.end
            if before != rep:
                pass_changed = True
                applied.append({
                    "code": item.code,
                    "before": before,
                    "after": rep,
                    "reason": item.message,
                })
        pieces.append(cleaned[cursor:])
        next_text = "".join(pieces)
        next_text = re.sub(r"[ \t]{2,}", " ", next_text)
        next_text = re.sub(r" +([,.;:!?])", r"\1", next_text)
        if next_text == cleaned or not pass_changed:
            cleaned = next_text
            break
        cleaned = next_text

    return {
        "original_text": original,
        "cleaned_text": cleaned,
        "applied_fixes": applied,
        "diff": compute_word_diff(original, cleaned),
    }


def compute_word_diff(old_text: str, new_text: str) -> list[dict[str, str]]:
    """İki metin arasında kelime ve boşluk korunumlu diff blokları üretir."""
    token_re = re.compile(r"\S+|\s+")
    old_tokens = token_re.findall(old_text or "")
    new_tokens = token_re.findall(new_text or "")
    matcher = difflib.SequenceMatcher(a=old_tokens, b=new_tokens, autojunk=False)
    chunks: list[dict[str, str]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            chunks.append({"op": "equal", "text": "".join(old_tokens[i1:i2])})
        elif tag == "delete":
            chunks.append({"op": "delete", "text": "".join(old_tokens[i1:i2])})
        elif tag == "insert":
            chunks.append({"op": "insert", "text": "".join(new_tokens[j1:j2])})
        elif tag == "replace":
            chunks.append({"op": "delete", "text": "".join(old_tokens[i1:i2])})
            chunks.append({"op": "insert", "text": "".join(new_tokens[j1:j2])})
    return chunks
