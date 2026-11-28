"""Türkçe harf duyarlı yardımcı işlevler, güvenli yol birleştirme ve atomik dosya yazımı."""

from __future__ import annotations

import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

# 1-to-1 character translation tables so len(tr_lower(s)) == len(s) ALWAYS holds!
# Standard Python str.lower() maps 'İ' (U+0130) to 'i\u0307' (2 code points),
# which breaks character offsets for span highlighting.
_TR_UPPER_CHARS = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWX"
_TR_LOWER_CHARS = "abcçdefgğhıijklmnoöprsştuüvyzqwx"
_TR_LOWER_TABLE = str.maketrans(_TR_UPPER_CHARS, _TR_LOWER_CHARS)
_TR_UPPER_TABLE = str.maketrans(_TR_LOWER_CHARS, _TR_UPPER_CHARS)


def tr_lower(text: str) -> str:
    """Türkçe I->ı, İ->i dönüşümünü 1:1 karakter uzunluğunu koruyarak uygular."""
    if not text:
        return ""
    # Strip combining dot above only if preceded by i? No, keep exact length by
    # translating single-codepoint Turkish uppercase letters first.
    return text.translate(_TR_LOWER_TABLE)


def tr_upper(text: str) -> str:
    """Türkçe ı->I, i->İ dönüşümünü 1:1 karakter uzunluğunu koruyarak uygular."""
    if not text:
        return ""
    return text.translate(_TR_UPPER_TABLE)


def preserve_turkish_case(original: str, replacement: str) -> str:
    """Orijinal ifadenin Türkçe büyük/küçük harf biçimini yeni metne uygular."""
    if not original or not replacement:
        return replacement
    letters = [ch for ch in original if ch.isalpha()]
    if not letters:
        return replacement
    if all(ch.isupper() for ch in letters):
        return tr_upper(replacement)
    if original[0].isupper():
        return tr_upper(replacement[0]) + replacement[1:]
    return replacement


def slugify(value: str, fallback: str = "oturum") -> str:
    """Dosya ve klasör adları için güvenli ASCII slug üretir."""
    low = tr_lower((value or "").strip())
    trans = str.maketrans("çğıöşü", "cgiosu")
    ascii_text = low.translate(trans)
    cleaned = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    return cleaned[:64] or fallback


def safe_join(base_dir: Path, *parts: str) -> Path:
    """Dizin dışına çıkış (path traversal) saldırılarını engelleyen güvenli yol birleştirici."""
    base_resolved = base_dir.resolve()
    current = base_resolved
    for part in parts:
        if not part or "\x00" in part:
            raise ValueError("Geçersiz veya boş yol parçası.")
        p = Path(part)
        if p.is_absolute():
            raise ValueError(f"Mutlak yol yasaktır: {part!r}")
        if ".." in p.parts:
            raise ValueError(f"Dizin dışına çıkış (..) yasaktır: {part!r}")
        current = current / p
    resolved = current.resolve()
    base_str = str(base_resolved)
    resolved_str = str(resolved)
    if resolved != base_resolved and not resolved_str.startswith(base_str + os.sep):
        raise ValueError(f"Hedef yol izin verilen dizin dışında: {resolved}")
    return resolved


def atomic_write_text(path: Path, content: str, encoding: str = "utf-8") -> None:
    """Dosyayı geçici dosya + atomik os.replace ile bozulma riski olmadan yazar."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="\n") as fh:
            fh.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def utc_now_iso() -> str:
    """ISO-8601 UTC zaman damgası üretir."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def mask_code_and_urls(text: str) -> str:
    """Kod bloklarını, HTML etiketlerini, satır içi kodları ve URL'leri aynı uzunlukta maskeler.

    - Blok düzeyindeki kodlar (```...```) ve HTML etiketleri (<...>) boşlukla maskelenir.
    - Satır içi kodlar (`...`) ve URL'ler noktalama öncesi yapay boşluk oluşturmamak için
      nötr 'x' karakteriyle maskelenir; böylece `` `foo`, `bar` `` yanlış boşluk uyarısı vermez.
    - Tüm karakter ofsetleri orijinal metinle birebir aynı kalır.
    """
    if not text:
        return ""
    chars = list(text)
    space_patterns = (
        re.compile(r"```[\s\S]*?```"),
        re.compile(r"^[ \t]*\|[\s:|\-]+\|[ \t]*$", re.MULTILINE),
    )
    for pat in space_patterns:
        for match in pat.finditer(text):
            for idx in range(match.start(), match.end()):
                if chars[idx] != "\n":
                    chars[idx] = " "

    token_patterns = (
        re.compile(r"`[^`\n]+`"),
        re.compile(r"<code>[^<\n]+</code>", re.IGNORECASE),
        re.compile(r"https?://[^\s)\]>\"']+"),
    )
    for pat in token_patterns:
        for match in pat.finditer(text):
            for idx in range(match.start(), match.end()):
                if chars[idx] != "\n":
                    chars[idx] = "x"

    # Kalan HTML etiketlerini (ör. <img>, <p>, </div>) boşlukla maskele
    for match in re.finditer(r"</?[a-zA-Z][^>\n]*>", text):
        for idx in range(match.start(), match.end()):
            if chars[idx] != "\n" and chars[idx] != "x":
                chars[idx] = " "
    return "".join(chars)
