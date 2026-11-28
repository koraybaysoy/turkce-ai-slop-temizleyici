"""Bağlam profilleri, ton ayarları, rephrase stratejileri ve güvenlik sabitleri."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

DEFAULT_SESSIONS_DIR: Final[Path] = Path("slop_sessions")
SAFE_LOOPBACK_HOSTS: Final[frozenset[str]] = frozenset({"127.0.0.1", "localhost"})
DEFAULT_STUDIO_HOST: Final[str] = "127.0.0.1"
DEFAULT_STUDIO_PORT: Final[int] = 8765
MAX_REQUEST_BODY_BYTES: Final[int] = 2 * 1024 * 1024  # 2 MiB hard cap
MAX_TEXT_LENGTH: Final[int] = 250_000


@dataclass(frozen=True)
class ContextProfile:
    """Belirli bir yayın kanalı için Türkçe yazım ve denetim profili."""

    id: str
    label_tr: str
    label_en: str
    description_tr: str
    default_tone: str  # oto | sen | siz
    ideal_avg_words: tuple[int, int]
    allow_exclamations_per_paragraph: int
    strict_title_case_check: bool
    strict_tdk_hours: bool
    guidance_tr: tuple[str, ...]


CONTEXT_PROFILES: Final[dict[str, ContextProfile]] = {
    "genel": ContextProfile(
        id="genel",
        label_tr="Genel Metin",
        label_en="General Text",
        description_tr="Günlük metinler, notlar, özetler ve serbest yazılar.",
        default_tone="oto",
        ideal_avg_words=(8, 20),
        allow_exclamations_per_paragraph=1,
        strict_title_case_check=False,
        strict_tdk_hours=False,
        guidance_tr=(
            "Doğal Türkçe sözdizimini koru; gereksiz zamir ve edilgen yüklemleri sadeleştir.",
            "AI klişelerini ve çeviri kalıplarını çıkar; somut eylem fiilleri kullan.",
            "TDK bağlaç (de/da, ki, mi) ve noktalama kurallarına uy.",
        ),
    ),
    "ui": ContextProfile(
        id="ui",
        label_tr="UI / UX Mikro-Metin",
        label_en="UI / UX Microcopy",
        description_tr="Butonlar, hata mesajları, boş durumlar, form etiketleri ve bildirimler.",
        default_tone="oto",
        ideal_avg_words=(2, 12),
        allow_exclamations_per_paragraph=0,
        strict_title_case_check=True,
        strict_tdk_hours=False,
        guidance_tr=(
            "Butonları eylem odaklı ve 1-3 kelime tut ('Gönder' yerine 'Siparişi onayla').",
            "Hata mesajlarında kullanıcıyı suçlama; sorunu ve çözümü tek kısa cümlede ver.",
            "Çift olumsuzluk kurma; tüm arayüzde tek hitap (ya sen ya siz) kullan.",
            "Her kelimeyi büyük harfle başlatma; TDK cümle düzeni uygula.",
        ),
    ),
    "blog": ContextProfile(
        id="blog",
        label_tr="Blog / Makale / Bülten",
        label_en="Blog / Article / Newsletter",
        description_tr="Uzun okuma yazıları, köşe yazıları, denemeler ve e-posta bültenleri.",
        default_tone="sen",
        ideal_avg_words=(10, 22),
        allow_exclamations_per_paragraph=1,
        strict_title_case_check=False,
        strict_tdk_hours=True,
        guidance_tr=(
            "Isınma klişelerini ('Günümüzde...') kes; ilk cümlede doğrudan konuya veya hikayeye gir.",
            "Kısa (4-8 kelime) ve açıklamalı (14-22 kelime) cümleleri karıştırarak ritim kur.",
            "Yazarın sesini, mizahını ve keskin görüşlerini törpüleme; yalnızca AI dolgusunu temizle.",
            "'Sonuç olarak' özet paragrafı yazma; somut son düşünce veya eylemle bitir.",
        ),
    ),
    "pazarlama": ContextProfile(
        id="pazarlama",
        label_tr="Pazarlama / Mağaza / Landing",
        label_en="Marketing / Store / Landing",
        description_tr="Landing page, App Store / Google Play açıklamaları, ürün ve reklam metinleri.",
        default_tone="sen",
        ideal_avg_words=(6, 16),
        allow_exclamations_per_paragraph=1,
        strict_title_case_check=True,
        strict_tdk_hours=False,
        guidance_tr=(
            "Boş övgü sıfatları ('benzersiz', 'kusursuz', 'devrim niteliğinde') yerine somut sayı ve fayda yaz.",
            "Taşınabilirlik testi uygula: Rakip ürüne aynen yapışan cümleyi sil.",
            "Kilitli SEO/ASO terimlerini tek harf bozmadan cümlenin doğal nesnesi yap.",
            "Uzun tire (—) ve sahte retorik sorular ('Keşfetmeye hazır mısın?') kullanma.",
        ),
    ),
    "kurumsal": ContextProfile(
        id="kurumsal",
        label_tr="Kurumsal / E-posta / Rapor",
        label_en="Corporate / Email / Report",
        description_tr="B2B teklifler, müşteri yazışmaları, toplantı özetleri ve resmi belgeler.",
        default_tone="siz",
        ideal_avg_words=(9, 20),
        allow_exclamations_per_paragraph=0,
        strict_title_case_check=False,
        strict_tdk_hours=True,
        guidance_tr=(
            "Tutarlı ve saygılı 'siz' dili kullan; eski bürokrasi şişirmelerini ('önem arz etmektedir') sadeleştir.",
            "Etken çatı kullan: 'Tarafınıza iletilmiştir' yerine 'Ekte paylaştık'.",
            "İlk iki cümlede amacı ve beklenen adımı açıkça belirt.",
        ),
    ),
    "sosyal": ContextProfile(
        id="sosyal",
        label_tr="Sosyal Medya (LinkedIn / X / IG)",
        label_en="Social Media",
        description_tr="LinkedIn gönderileri, X/Twitter akışları, Instagram ve YouTube açıklamaları.",
        default_tone="sen",
        ideal_avg_words=(6, 15),
        allow_exclamations_per_paragraph=1,
        strict_title_case_check=False,
        strict_tdk_hours=False,
        guidance_tr=(
            "Tıklama tuzağı kancalarını ('Bunu kimse konuşmuyor', 'İşte 5 sır') çıkar; doğrudan fikirle başla.",
            "Her cümleyi emoji veya tek satırlık yapay vurguya bölme.",
            "Gerçek sayı, deneyim veya gözlem ekle.",
        ),
    ),
    "teknik": ContextProfile(
        id="teknik",
        label_tr="Teknik Dokümantasyon / README",
        label_en="Technical Docs / README",
        description_tr="README, API rehberi, kurulum belgesi, mimari not ve sürüm notları.",
        default_tone="oto",
        ideal_avg_words=(8, 18),
        allow_exclamations_per_paragraph=0,
        strict_title_case_check=False,
        strict_tdk_hours=False,
        guidance_tr=(
            "Pazarlama sıfatlarını sil; sınırları, ön koşulları ve komutları kesin dille yaz.",
            "Yerleşik teknik terimlere gelen Türkçe ekleri okunuşa göre doğru ayır (API'ye, commit'i, branch'te).",
            "Sürüm notlarında belirsiz özet yerine somut değişikliği yaz.",
        ),
    ),
}

REPHRASE_STYLES: Final[dict[str, dict[str, str]]] = {
    "sadelestir": {
        "label_tr": "Sadeleştir",
        "label_en": "Simplify",
        "desc_tr": "Uzun yan cümleleri böler, ağır yardımcı fiilleri yalın Türkçe fiillere indirger.",
    },
    "dogallastir": {
        "label_tr": "Doğallaştır",
        "label_en": "Naturalize",
        "desc_tr": "Düz çeviri ifadelerini, AI klişelerini ve mekanik geçişleri atıp akıcı Türkçe ritim kurar.",
    },
    "samimi": {
        "label_tr": "Samimi (Sen)",
        "label_en": "Friendly (Sen)",
        "desc_tr": "Sıcak ve doğrudan 'sen' diline taşır; laubali olmadan yakın bir ton kurar.",
    },
    "kurumsal": {
        "label_tr": "Duru Kurumsal (Siz)",
        "label_en": "Clear Formal (Siz)",
        "desc_tr": "Bürokrasi şişirmesi olmadan net, saygılı ve etken 'siz' diline çevirir.",
    },
    "vurucu": {
        "label_tr": "Kısa ve Vurucu",
        "label_en": "Punchy & Concise",
        "desc_tr": "Giriş dolgusunu ve boş sıfatları keser; somut faydayı doğrudan öne çıkarır.",
    },
    "genislet": {
        "label_tr": "Somutlaştırarak Aç",
        "label_en": "Expand Concretely",
        "desc_tr": "Boş laf eklemeden somut mekanizma, örnek veya adım ekleyerek netleştirir.",
    },
}

COMMENT_ACTIONS: Final[dict[str, str]] = {
    "duzelt": "Düzelt",
    "rephrase": "Yeniden İfade Et (Rephrase)",
    "kisalt": "Kısalt",
    "genislet": "Detaylandır",
    "ton_degistir": "Ton Değiştir",
    "koru": "Dokunma / Koru",
    "ozel": "Özel Talimat",
}


def normalize_context(context: str) -> str:
    """Geçerli bağlam anahtarını döndürür; bilinmiyorsa 'genel' verir."""
    key = (context or "genel").strip().lower()
    aliases = {
        "ux": "ui",
        "microcopy": "ui",
        "arayuz": "ui",
        "arayüz": "ui",
        "makale": "blog",
        "article": "blog",
        "marketing": "pazarlama",
        "store": "pazarlama",
        "landing": "pazarlama",
        "corporate": "kurumsal",
        "email": "kurumsal",
        "eposta": "kurumsal",
        "social": "sosyal",
        "docs": "teknik",
        "readme": "teknik",
        "technical": "teknik",
        "general": "genel",
    }
    key = aliases.get(key, key)
    return key if key in CONTEXT_PROFILES else "genel"


def normalize_tone(tone: str) -> str:
    """Geçerli hitap tonu döndürür: oto | sen | siz."""
    val = (tone or "oto").strip().lower()
    if val in ("auto", "oto", "otomatik", ""):
        return "oto"
    if val in ("sen", "informal", "samimi"):
        return "sen"
    if val in ("siz", "formal", "kurumsal"):
        return "siz"
    return "oto"
