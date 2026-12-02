"""Türkçe içerik için anahtar kelime araştırması, SEO optimizasyon denetimi ve %100 Keyword-Lock doğrulaması."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from typing import Any

from .analyzer import analyze_text
from .config import normalize_context, normalize_tone
from .utils import mask_code_and_urls, tr_lower

# Güvenlik: Canlı öneri istekleri yalnızca izinli açık HTTPS uç noktalarına gider (SSRF korumalı)
_ALLOWED_SUGGEST_HOSTS: frozenset[str] = frozenset({
    "suggestqueries.google.com",
    "tr.wikipedia.org",
})
_MAX_HTTP_BYTES = 256 * 1024  # 256 KiB üst sınır
_HTTP_TIMEOUT_SEC = 6.0

_WORD_RE = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+")
_HEADING_RE = re.compile(r"^\s*(#{1,3})\s+(.+?)\s*$", re.MULTILINE)

# Türkçe arama niyeti (search intent) kalıpları
_INTENT_MODIFIERS: dict[str, tuple[tuple[str, str], ...]] = {
    "bilgilendirici": (
        ("{seed} nedir", "bilgilendirici"),
        ("{seed} nasıl yapılır", "bilgilendirici"),
        ("{seed} örnekleri", "bilgilendirici"),
        ("{seed} rehberi", "bilgilendirici"),
        ("{seed} kuralları", "bilgilendirici"),
        ("{seed} ipuçları", "bilgilendirici"),
    ),
    "ticari": (
        ("en iyi {seed}", "ticari"),
        ("{seed} karşılaştırma", "ticari"),
        ("{seed} alternatifleri", "ticari"),
        ("{seed} avantajları", "ticari"),
        ("{seed} önerileri", "ticari"),
    ),
    "islemsel": (
        ("ücretsiz {seed}", "islemsel"),
        ("{seed} aracı", "islemsel"),
        ("{seed} fiyatları", "islemsel"),
        ("online {seed}", "islemsel"),
        ("{seed} şablonu", "islemsel"),
    ),
    "baglamsal": (
        ("türkçe {seed}", "baglamsal"),
        ("yeni başlayanlar için {seed}", "baglamsal"),
        ("{seed} kontrol listesi", "baglamsal"),
        ("{seed} hataları", "baglamsal"),
    ),
}

_CONTEXT_MODIFIERS: dict[str, tuple[str, ...]] = {
    "blog": ("nedir", "nasıl yapılır", "rehberi", "örnekleri", "hataları", "kontrol listesi"),
    "pazarlama": ("en iyi", "ücretsiz", "fiyatları", "karşılaştırma", "alternatifleri", "aracı"),
    "ui": ("mikro metin", "arayüz metinleri", "ux writing", "hata mesajı", "örnekleri"),
    "kurumsal": ("şablonu", "örneği", "rehberi", "yazım kuralları", "formatı"),
    "sosyal": ("fikirleri", "içerik takvimi", "örnekleri", "ipuçları"),
    "teknik": ("dokümantasyon", "kurulumu", "api", "cli", "örnekleri", "rehberi"),
    "genel": ("nedir", "nasıl yapılır", "örnekleri", "en iyi", "rehberi"),
}

_INTENT_DETECT_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("islemsel", ("fiyat", "satın al", "ücretsiz", "indir", "abonelik", "paket", "aracı", "online", "şablon")),
    ("ticari", ("en iyi", "karşılaştırma", "alternatif", "yorum", "inceleme", "avantaj", "öneri", "vs")),
    ("bilgilendirici", ("nedir", "nasıl", "neden", "ne zaman", "kim", "örnek", "rehber", "kural", "ipucu", "hata")),
)


@dataclass
class KeywordIdea:
    """Araştırma sonucunda önerilen tekil Türkçe anahtar kelime."""

    keyword: str
    intent: str  # bilgilendirici | ticari | islemsel | baglamsal
    source: str  # google_tr_suggest | wikipedia_tr | tr_intent_expansion
    word_count: int
    tier: str  # ana | ikincil | uzun_kuyruk
    suggested_placement: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class KeywordOccurrence:
    """Metindeki tekil anahtar kelime eşleşme, yoğunluk ve yerleşim ölçümü."""

    keyword: str
    role: str  # primary | secondary | locked
    count: int
    density_pct: float
    in_title_or_h1: bool
    in_subheadings: bool
    in_first_100_words: bool
    status: str  # optimal | eksik | zayif | stuffing_riski
    positions: list[tuple[int, int]] = field(default_factory=list)
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["positions"] = [[s, e] for s, e in self.positions]
        return data


def classify_turkish_intent(keyword: str) -> str:
    """Türkçe bir anahtar kelimenin arama niyetini sınıflandırır."""
    low = tr_lower(keyword or "")
    for intent, hints in _INTENT_DETECT_RULES:
        if any(h in low for h in hints):
            return intent
    return "baglamsal"


def _stem_variants(term: str) -> list[str]:
    """Türkçede ünsüz yumuşaması ve basit ek uyumu için güvenli kök varyantları üretir.

    Örnek: 'bütçe takibi' -> ['bütçe takibi', 'bütçe takip'], 'kitap' -> ['kitap', 'kitab'].
    """
    low = tr_lower(term.strip())
    if not low:
        return []
    variants = [low]
    words = low.split()
    last = words[-1]
    softening = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}
    if len(last) >= 4 and last[-1] in softening:
        soft_last = last[:-1] + softening[last[-1]]
        variants.append(" ".join(words[:-1] + [soft_last]))
    # Son kelimenin sonundaki 3. tekil iyelik (-ı/-i/-u/-ü) düşerse kök + sertleşme varyantını da ekle
    unsoften = {"b": "p", "c": "ç", "d": "t", "ğ": "k"}
    if len(last) >= 5 and last[-1] in "ıiuü" and len(words) >= 2:
        trimmed = last[:-1]
        variants.append(" ".join(words[:-1] + [trimmed]))
        if trimmed[-1] in unsoften:
            variants.append(" ".join(words[:-1] + [trimmed[:-1] + unsoften[trimmed[-1]]]))
    # Tekil tekrarları kaldır
    seen: set[str] = set()
    uniq: list[str] = []
    for v in variants:
        if v not in seen:
            seen.add(v)
            uniq.append(v)
    return uniq


# Keyword-Lock'ta serbest bırakılan ekler yalnızca çekim ekleridir (çoğul, iyelik, hal, -ki, ek-fiil).
# Yapım ekleri (-çi, -lik, -sız, -la...) kelimenin anlamını değiştirdiği için kabul edilmez:
# 'bütçe takipçisi' artık 'bütçe takibi' sayılmaz, 'ara' da 'araba' ile eşleşmez.
_INFLECTIONAL_SUFFIXES: tuple[str, ...] = (
    # çoğul
    "lar", "ler",
    # iyelik
    "ımız", "imiz", "umuz", "ümüz", "mız", "miz", "muz", "müz",
    "ınız", "iniz", "unuz", "ünüz", "nız", "niz", "nuz", "nüz",
    "ları", "leri", "sı", "si", "su", "sü",
    "ım", "im", "um", "üm", "ın", "in", "un", "ün", "m", "n",
    "ı", "i", "u", "ü",
    # hal ekleri ve kaynaştırma ünsüzlü biçimleri
    "nın", "nin", "nun", "nün",
    "yı", "yi", "yu", "yü", "nı", "ni", "nu", "nü",
    "ya", "ye", "na", "ne", "a", "e",
    "nda", "nde", "da", "de", "ta", "te",
    "ndan", "nden", "dan", "den", "tan", "ten",
    "yla", "yle", "la", "le",
    # -ki ve ek-fiil
    "ndaki", "ndeki", "daki", "deki", "taki", "teki", "ki",
    "dır", "dir", "dur", "dür", "tır", "tir", "tur", "tür",
)
_SUFFIX_CHAIN = "(?:" + "|".join(sorted(_INFLECTIONAL_SUFFIXES, key=len, reverse=True)) + ")*"
_WORD_CHARS = "A-Za-zÇĞİÖŞÜçğıöşüâîûÂÎÛ0-9"
# Düzeltme işaretli harfler (zekâ, millî) aynı kelime sayılır; 1:1 dönüşüm ofsetleri korur
_CIRCUMFLEX_TABLE = str.maketrans("âîûÂÎÛ", "aiuaiu")


def find_keyword_matches(text: str, keyword: str) -> list[tuple[int, int]]:
    """Sondan eklemeli Türkçe metinde anahtar kelimenin tüm karakter aralıklarını döndürür.

    Kelimeden sonra yalnızca çekim ekleri (isteğe bağlı kesme işaretiyle) kabul edilir.
    """
    if not text or not keyword or not keyword.strip():
        return []
    text_low = tr_lower(text).translate(_CIRCUMFLEX_TABLE)
    keyword = keyword.translate(_CIRCUMFLEX_TABLE)
    matches: list[tuple[int, int]] = []
    seen_starts: set[int] = set()

    for variant in _stem_variants(keyword):
        escaped = re.escape(variant)
        pat = re.compile(
            rf"(?<![{_WORD_CHARS}]){escaped}(?:['’]?{_SUFFIX_CHAIN})(?![{_WORD_CHARS}])"
        )
        for m in pat.finditer(text_low):
            if m.start() not in seen_starts:
                seen_starts.add(m.start())
                matches.append((m.start(), m.end()))

    matches.sort(key=lambda pair: pair[0])
    return matches


def _fetch_allowed_json(url: str) -> Any:
    """Yalnızca izinli HTTPS öneri uç noktalarından boyut ve süre sınırlı JSON okur."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in _ALLOWED_SUGGEST_HOSTS:
        raise ValueError(f"İzin verilmeyen öneri uç noktası: {url}")
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "turkce-ai-slop-temizleyici/1.0 (+https://github.com/koraybaysoy/turkce-ai-slop-temizleyici)",
            "Accept": "application/json, text/plain;q=0.9",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=_HTTP_TIMEOUT_SEC) as resp:
        raw = resp.read(_MAX_HTTP_BYTES)
    return json.loads(raw.decode("utf-8", errors="replace"))


def _fetch_google_tr_suggestions(query: str) -> list[str]:
    """Google Autocomplete (hl=tr, gl=tr) üzerinden canlı Türkçe arama önerileri çeker."""
    encoded = urllib.parse.quote_plus(query.strip())
    url = f"https://suggestqueries.google.com/complete/search?client=firefox&hl=tr&gl=tr&q={encoded}"
    data = _fetch_allowed_json(url)
    if isinstance(data, list) and len(data) >= 2 and isinstance(data[1], list):
        return [str(item).strip() for item in data[1] if isinstance(item, str) and item.strip()]
    return []


def _fetch_wikipedia_tr_topics(query: str) -> list[str]:
    """Türkçe Wikipedia OpenSearch API'si üzerinden anlamsal konu başlıkları çeker."""
    encoded = urllib.parse.quote_plus(query.strip())
    url = f"https://tr.wikipedia.org/w/api.php?action=opensearch&search={encoded}&limit=8&namespace=0&format=json"
    data = _fetch_allowed_json(url)
    if isinstance(data, list) and len(data) >= 2 and isinstance(data[1], list):
        return [str(item).strip() for item in data[1] if isinstance(item, str) and item.strip()]
    return []


def research_keywords(
    topic: str,
    context: str = "blog",
    limit: int = 20,
    live: bool = True,
) -> dict[str, Any]:
    """Verilen konu için Türkçe anahtar kelime havuzu, arama amacına göre gruplanmış öneriler ve kilitli liste üretir.

    live=True olduğunda izinli Google TR Suggest ve Wikipedia TR OpenSearch API'sini dener;
    ağ kapalıysa veya live=False ise yerel Türkçe niyet ve uzun kuyruk genişletmesine düşer.
    """
    seed = (topic or "").strip()
    if not seed:
        raise ValueError("Anahtar kelime araştırması için bir konu (topic) gereklidir.")

    ctx = normalize_context(context)
    max_items = max(5, min(int(limit), 50))
    seed_low = tr_lower(seed)

    ideas: list[KeywordIdea] = []
    seen_low: set[str] = set()
    sources_used: list[str] = []
    warnings: list[str] = []

    def add_idea(kw: str, source: str, forced_intent: str = "", forced_tier: str = "") -> None:
        clean = re.sub(r"\s+", " ", (kw or "").strip())
        if not clean:
            return
        low = tr_lower(clean)
        if low in seen_low:
            return
        seen_low.add(low)
        wc = len(_WORD_RE.findall(clean))
        intent = forced_intent or classify_turkish_intent(clean)
        if forced_tier:
            tier = forced_tier
        elif low == seed_low:
            tier = "ana"
        elif wc <= 3:
            tier = "ikincil"
        else:
            tier = "uzun_kuyruk"

        if tier == "ana":
            placement = "H1 başlık, ilk 100 kelime, 1 alt başlık ve doğal gövde"
        elif tier == "ikincil":
            placement = "H2/H3 alt başlıklar ve giriş/özellik paragrafları"
        else:
            placement = "SSS, alt başlık sorusu veya somut örnek cümlesi"

        ideas.append(
            KeywordIdea(
                keyword=clean,
                intent=intent,
                source=source,
                word_count=wc,
                tier=tier,
                suggested_placement=placement,
            )
        )

    # 1. Ana tohum terim
    add_idea(seed, "tohum", forced_tier="ana")

    # 2. Canlı Türkçe öneriler (izinli HTTPS uç noktaları)
    if live:
        try:
            g_hits = _fetch_google_tr_suggestions(seed)
            if g_hits:
                sources_used.append("google_tr_suggest")
                for h in g_hits[:10]:
                    add_idea(h, "google_tr_suggest")
            # Bağlama uygun 2 Türkçe niyet sorgusu daha dene
            for mod in _CONTEXT_MODIFIERS.get(ctx, ("nedir", "nasıl yapılır"))[:2]:
                q = f"{mod} {seed}" if mod in ("en iyi", "ücretsiz", "online") else f"{seed} {mod}"
                for h in _fetch_google_tr_suggestions(q)[:4]:
                    add_idea(h, "google_tr_suggest")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            warnings.append(f"Google TR canlı öneri alınamadı (yerel modla devam edildi): {type(exc).__name__}")

        try:
            w_hits = _fetch_wikipedia_tr_topics(seed)
            if w_hits:
                sources_used.append("wikipedia_tr")
                for h in w_hits[:6]:
                    add_idea(h, "wikipedia_tr")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            warnings.append(f"Wikipedia TR konu önerisi alınamadı: {type(exc).__name__}")

    # 3. Deterministik Türkçe bağlam & arama niyeti genişletmesi (her zaman çalışır)
    sources_used.append("tr_intent_expansion")
    for mod in _CONTEXT_MODIFIERS.get(ctx, ("nedir", "nasıl yapılır", "örnekleri")):
        phrase = f"{mod} {seed}" if mod in ("en iyi", "ücretsiz", "online") else f"{seed} {mod}"
        add_idea(phrase, "tr_intent_expansion")

    for group_items in _INTENT_MODIFIERS.values():
        for template, intent in group_items:
            if len(ideas) >= max_items:
                break
            add_idea(template.format(seed=seed), "tr_intent_expansion", forced_intent=intent)

    ideas = ideas[:max_items]

    # Niyete göre kümele
    clusters: dict[str, list[str]] = {
        "bilgilendirici": [],
        "ticari": [],
        "islemsel": [],
        "baglamsal": [],
    }
    for item in ideas:
        clusters.setdefault(item.intent, []).append(item.keyword)

    recommended_primary = ideas[0].keyword
    recommended_secondary = [i.keyword for i in ideas[1:6]]
    recommended_long_tail = [i.keyword for i in ideas if i.tier == "uzun_kuyruk"][:8]
    recommended_locked = [recommended_primary] + recommended_secondary[:4]

    return {
        "topic": seed,
        "context": ctx,
        "live_enabled": live,
        "sources_used": sorted(set(sources_used)),
        "warnings": warnings,
        "recommended_primary": recommended_primary,
        "recommended_secondary": recommended_secondary,
        "recommended_long_tail": recommended_long_tail,
        "recommended_locked_terms": recommended_locked,
        "intent_clusters": clusters,
        "keywords": [i.to_dict() for i in ideas],
    }


def optimize_keywords(
    text: str,
    primary_keyword: str = "",
    secondary_keywords: list[str] | None = None,
    locked_terms: list[str] | None = None,
    context: str = "blog",
    tone: str = "oto",
) -> dict[str, Any]:
    """Bir Türkçe metni hem SEO anahtar kelime yerleşimi/yoğunluğu hem de AI slop + TDK açısından birlikte denetler."""
    raw = text or ""
    ctx = normalize_context(context)
    masked = mask_code_and_urls(raw)
    words = _WORD_RE.findall(masked)
    total_words = len(words)

    # Başlık (H1 / ilk satır), alt başlıklar (H2/H3) ve ilk 100 kelime dilimlerini çıkar
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    h1_texts: list[str] = []
    sub_texts: list[str] = []
    for m in _HEADING_RE.finditer(raw):
        level = len(m.group(1))
        if level == 1:
            h1_texts.append(m.group(2))
        else:
            sub_texts.append(m.group(2))
    if not h1_texts and lines:
        h1_texts.append(lines[0])

    h1_joined = "\n".join(h1_texts)
    sub_joined = "\n".join(sub_texts)
    first_100_words_str = " ".join(words[:100])

    # İncelenecek benzersiz terim listesini oluştur
    targets: list[tuple[str, str]] = []
    seen_low: set[str] = set()

    def push_target(kw: str, role: str) -> None:
        clean = (kw or "").strip()
        if not clean:
            return
        low = tr_lower(clean)
        if low in seen_low:
            return
        seen_low.add(low)
        targets.append((clean, role))

    if primary_keyword:
        push_target(primary_keyword, "primary")
    for kw in (secondary_keywords or []):
        push_target(kw, "secondary")
    for kw in (locked_terms or []):
        push_target(kw, "locked")

    all_locked = [kw for kw, _ in targets]
    slop_report = analyze_text(raw, context=ctx, tone=normalize_tone(tone), locked_terms=all_locked)

    occurrences: list[KeywordOccurrence] = []
    recommendations: list[str] = []
    stuffing_alerts: list[str] = []
    missing_keywords: list[str] = []
    seo_penalty = 0

    for kw, role in targets:
        positions = find_keyword_matches(masked, kw)
        count = len(positions)
        kw_words = max(1, len(_WORD_RE.findall(kw)))
        density = round(((count * kw_words) / total_words) * 100.0, 2) if total_words > 0 else 0.0
        in_h1 = bool(find_keyword_matches(h1_joined, kw))
        in_sub = bool(find_keyword_matches(sub_joined, kw))
        in_intro = bool(find_keyword_matches(first_100_words_str, kw))

        # Yakın tekrar (keyword stuffing) kontrolü: 45 karakter içinde aynı öbek arka arkaya 2+ kez
        close_repeat = any((positions[i + 1][0] - positions[i][1]) < 45 for i in range(len(positions) - 1))

        if count == 0:
            status = "eksik"
            note = "Metinde hiç geçmiyor. Doğal bir cümlenin öznesi veya nesnesi olarak ekle."
            missing_keywords.append(kw)
            seo_penalty += 25 if role == "primary" else 14
            recommendations.append(f"Eksik anahtar kelime '{kw}': cümle sonuna yapıştırmadan doğal akışa yerleştir.")
        elif (count >= 3 and total_words >= 40 and density > 3.0) or (count >= 2 and close_repeat):
            status = "stuffing_riski"
            note = f"Aşırı tekrar / stuffing riski (%{density}, {count} kez). Bazı kullanımları sadeleştir veya doğal zamir/ikincil terim kullan."
            stuffing_alerts.append(kw)
            seo_penalty += 15
            recommendations.append(f"'{kw}' için aşırı doldurma riski (%{density}): peş peşe tekrarları seyrelt.")
        elif role == "primary" and total_words >= 80 and (not in_h1 or not in_intro):
            status = "zayif"
            missing_spots = []
            if not in_h1:
                missing_spots.append("H1 / başlık")
            if not in_intro:
                missing_spots.append("ilk 100 kelime")
            note = f"Metinde geçiyor ({count}x) ancak şu kritik konumlarda yok: {', '.join(missing_spots)}."
            seo_penalty += 10
            recommendations.append(f"Ana anahtar kelime '{kw}' terimini {', '.join(missing_spots)} bölümüne doğal biçimde yerleştir.")
        else:
            status = "optimal"
            note = f"Doğal ve dengeli kullanım ({count}x, %{density})."

        occurrences.append(
            KeywordOccurrence(
                keyword=kw,
                role=role,
                count=count,
                density_pct=density,
                in_title_or_h1=in_h1,
                in_subheadings=in_sub,
                in_first_100_words=in_intro,
                status=status,
                positions=positions,
                note=note,
            )
        )

    seo_score = max(0, min(100, 100 - seo_penalty)) if targets else 100
    combined_score = round((slop_report.score * 0.55) + (seo_score * 0.45)) if targets else slop_report.score
    passed_both = slop_report.passed and (not missing_keywords) and (not stuffing_alerts) and seo_score >= 80

    return {
        "context": ctx,
        "word_count": total_words,
        "seo_score": seo_score,
        "naturalness_score": slop_report.score,
        "combined_score": combined_score,
        "passed": passed_both,
        "retention_pct": round(((len(targets) - len(missing_keywords)) / len(targets)) * 100.0, 1) if targets else 100.0,
        "missing_keywords": missing_keywords,
        "stuffing_alerts": stuffing_alerts,
        "keywords": [o.to_dict() for o in occurrences],
        "recommendations": recommendations,
        "slop_analysis": slop_report.to_dict(),
    }


def verify_keyword_preservation(
    before_text: str,
    after_text: str,
    locked_keywords: list[str],
    context: str = "pazarlama",
    tone: str = "oto",
) -> dict[str, Any]:
    """AI slop temizliği öncesi ve sonrası metni kıyaslayarak %100 Keyword-Lock ve doğallık artışını doğrular."""
    locked = [k.strip() for k in locked_keywords if k and k.strip()]
    before_slop = analyze_text(before_text, context=context, tone=tone, locked_terms=locked)
    after_opt = optimize_keywords(
        after_text,
        primary_keyword=locked[0] if locked else "",
        secondary_keywords=locked[1:] if len(locked) > 1 else [],
        context=context,
        tone=tone,
    )

    per_keyword: list[dict[str, Any]] = []
    lost: list[str] = []
    count_drops: list[str] = []
    for kw in locked:
        b_cnt = len(find_keyword_matches(mask_code_and_urls(before_text), kw))
        a_cnt = len(find_keyword_matches(mask_code_and_urls(after_text), kw))
        preserved = a_cnt > 0
        # Tekrarın azalması stuffing temizliği olabilir; PASS'i bozmaz ama kullanıcıya bildirilir
        count_dropped = preserved and a_cnt < b_cnt
        if not preserved:
            lost.append(kw)
        if count_dropped:
            count_drops.append(kw)
        per_keyword.append({
            "keyword": kw,
            "before_count": b_cnt,
            "after_count": a_cnt,
            "preserved": preserved,
            "count_dropped": count_dropped,
        })

    retention_pct = round(((len(locked) - len(lost)) / len(locked)) * 100.0, 1) if locked else 100.0
    passed = (len(lost) == 0) and after_opt["slop_analysis"]["passed"] and (not after_opt["stuffing_alerts"])

    return {
        "passed": passed,
        "retention_pct": retention_pct,
        "locked_count": len(locked),
        "preserved_count": len(locked) - len(lost),
        "lost_keywords": lost,
        "count_drops": count_drops,
        "stuffing_alerts": after_opt["stuffing_alerts"],
        "before_naturalness_score": before_slop.score,
        "after_naturalness_score": after_opt["naturalness_score"],
        "naturalness_delta": after_opt["naturalness_score"] - before_slop.score,
        "after_seo_score": after_opt["seo_score"],
        "per_keyword": per_keyword,
        "remaining_slop_issues": after_opt["slop_analysis"]["issues"],
    }
