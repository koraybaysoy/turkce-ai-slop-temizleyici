"""Türkçe SEO anahtar kelime araştırması, optimizasyonu ve %100 Keyword-Lock doğrulama testleri."""

from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

import pytest

from turkce_slop.cli import main as cli_main
from turkce_slop.keywords import (
    _fetch_allowed_json,
    classify_turkish_intent,
    find_keyword_matches,
    optimize_keywords,
    research_keywords,
    verify_keyword_preservation,
)
from turkce_slop.mcp_server import (
    optimize_turkish_keywords,
    research_turkish_keywords,
    verify_keyword_safe_cleanup,
)
from turkce_slop.server import create_studio_server
from turkce_slop.session import SessionStore


def test_turkish_morphological_keyword_matching_and_softening() -> None:
    text = (
        "Bütçe takibini çevrim dışı yapmak kolay. "
        "Günlük bütçe takip alışkanlığı kazanınca ay sonunda kitabın kapağını kapatır gibi hesabı kapatırsın."
    )
    hits_bt = find_keyword_matches(text, "bütçe takibi")
    assert len(hits_bt) == 2  # 'Bütçe takibini' ve 'bütçe takip'
    hits_cd = find_keyword_matches(text, "çevrim dışı")
    assert len(hits_cd) == 1
    hits_kitap = find_keyword_matches(text, "kitap")
    assert len(hits_kitap) == 1  # 'kitabın' yumuşama eşleşmesi


def test_keyword_lock_accepts_only_inflectional_suffixes() -> None:
    # Yapım ekiyle (-çi, -lik) kelimenin kendisi değişir: korunmuş sayılmamalı
    assert find_keyword_matches("Bütçe takipçisi uygulaması.", "bütçe takibi") == []
    assert find_keyword_matches("Kitaplık dolu.", "kitap") == []
    # Kısa kelime başka bir kelimenin önekiyle eşleşmemeli
    assert find_keyword_matches("Yeni araba aldım.", "ara") == []
    # Çekim ekleri, kaynaştırma ünsüzü ve kesme işareti serbest
    text = (
        "Bütçe takibinde, bütçe takibiyle ve bütçe takiplerini konuştuk. "
        "Kitaplarımızdan, API'ye ve API’den gelen veriler."
    )
    assert len(find_keyword_matches(text, "bütçe takibi")) == 3
    assert len(find_keyword_matches(text, "kitap")) == 1
    assert len(find_keyword_matches(text, "API")) == 2
    # Düzeltme işareti (â, î, û) aynı kelime sayılır ve ofsetler korunur
    hits = find_keyword_matches("Yapay zekânın etkisi.", "yapay zeka")
    assert hits == [(0, len("Yapay zekânın"))]


def test_verify_keyword_preservation_reports_count_drops() -> None:
    before = "Bütçe takibi kolay. Bütçe takibi hızlı. Bütçe takibi ücretsiz."
    after = "Bütçe takibi kolay, hızlı ve ücretsiz."
    out = verify_keyword_preservation(before, after, ["bütçe takibi"], context="pazarlama")
    assert out["retention_pct"] == 100.0
    assert out["count_drops"] == ["bütçe takibi"]
    assert out["per_keyword"][0]["count_dropped"] is True

    changed = verify_keyword_preservation(
        before, "Bütçe takipçisi kolay ve hızlı.", ["bütçe takibi"], context="pazarlama"
    )
    assert changed["lost_keywords"] == ["bütçe takibi"]
    assert changed["passed"] is False


def test_offline_keyword_research_produces_intent_clusters_and_locked_list() -> None:
    data = research_keywords("bütçe takibi uygulaması", context="pazarlama", limit=18, live=False)
    assert data["recommended_primary"] == "bütçe takibi uygulaması"
    assert len(data["keywords"]) == 18
    assert len(data["recommended_locked_terms"]) >= 3
    assert classify_turkish_intent("bütçe takibi nedir") == "bilgilendirici"
    assert classify_turkish_intent("en iyi bütçe takibi") == "ticari"
    assert classify_turkish_intent("ücretsiz bütçe takibi aracı") == "islemsel"
    assert sum(len(v) for v in data["intent_clusters"].values()) == 18


def test_allowed_host_ssrf_guard_rejects_arbitrary_urls() -> None:
    with pytest.raises(ValueError):
        _fetch_allowed_json("http://127.0.0.1:8080/internal")
    with pytest.raises(ValueError):
        _fetch_allowed_json("https://evil.example.com/suggest")


def test_optimize_keywords_checks_placement_density_and_stuffing() -> None:
    good_article = (
        "# Bütçe takibi uygulaması nasıl seçilir?\n\n"
        "Aylık gelir gider dengesini görmek için doğru bütçe takibi uygulamasını seçmek zaman kazandırır. "
        "Harcamalarını 3 saniyede girersin ve ay sonunda tüm kategorileri tek ekranda görürsün.\n\n"
        "## Çevrim dışı kullanım neden önemli?\n\n"
        "İnternet çekmediğinde bile fiş fotoğrafı ekleyebilir, çevrim dışı kayıt alıp sonra eşitleyebilirsin. "
        "Böylece aylık harcama planın hiç aksamaz."
    )
    ok = optimize_keywords(
        good_article,
        primary_keyword="bütçe takibi uygulaması",
        secondary_keywords=["çevrim dışı", "aylık harcama"],
        context="blog",
        tone="sen",
    )
    assert ok["passed"] is True
    assert ok["retention_pct"] == 100.0
    assert ok["missing_keywords"] == []
    assert ok["stuffing_alerts"] == []
    assert ok["keywords"][0]["in_title_or_h1"] is True
    assert ok["keywords"][0]["in_first_100_words"] is True

    stuffed = (
        "Bütçe takibi bütçe takibi bütçe takibi en hızlı bütçe takibi burada. "
        "Bütçe takibi yaparken bütçe takibi her yerde."
    )
    bad = optimize_keywords(stuffed, primary_keyword="bütçe takibi", context="pazarlama")
    assert "bütçe takibi" in bad["stuffing_alerts"]
    assert bad["passed"] is False


def test_verify_keyword_preservation_before_and_after_cleanup() -> None:
    before = (
        "Günümüzün hızla değişen dijital dünyasında bütçe takibi artık parmaklarının ucunda — "
        "çevrim dışı kusursuz bir deneyim seni bekliyor! Herşey çok kolay."
    )
    after_good = (
        "Bütçe takibini çevrim dışı yap; harcamanı 3 saniyede gir ve ay sonunda paranın nereye "
        "gittiğini tek ekranda gör. Her şey sade bir listede toplanır."
    )
    ok = verify_keyword_preservation(
        before_text=before,
        after_text=after_good,
        locked_keywords=["bütçe takibi", "çevrim dışı"],
        context="pazarlama",
        tone="sen",
    )
    assert ok["passed"] is True
    assert ok["retention_pct"] == 100.0
    assert ok["naturalness_delta"] > 40

    after_lost = "Harcamanı 3 saniyede gir ve ay sonunda paranın nereye gittiğini tek ekranda gör."
    lost = verify_keyword_preservation(
        before_text=before,
        after_text=after_lost,
        locked_keywords=["bütçe takibi", "çevrim dışı"],
        context="pazarlama",
        tone="sen",
    )
    assert lost["passed"] is False
    assert set(lost["lost_keywords"]) == {"bütçe takibi", "çevrim dışı"}


def test_keyword_mcp_cli_and_live_studio_endpoint(tmp_path: Path) -> None:
    # MCP araçları
    r_mcp = research_turkish_keywords("türkçe ux writing", context="ui", limit=10, live=False)
    assert len(r_mcp["keywords"]) == 10
    o_mcp = optimize_turkish_keywords(
        "Hata mesajlarında Türkçe UX writing kurallarını uygula ve net çözüm sun.",
        primary_keyword="türkçe ux writing",
        context="ui",
    )
    assert o_mcp["retention_pct"] == 100.0
    v_mcp = verify_keyword_safe_cleanup(
        before_text="Türkçe UX writing benzersiz bir deneyim sunar.",
        after_text="Türkçe UX writing kullanıcıya net bir sonraki adım verir.",
        locked_keywords=["türkçe ux writing"],
        context="ui",
    )
    assert v_mcp["passed"] is True

    # CLI duman testi
    rc = cli_main(["research-keywords", "türkçe blog", "--offline", "--limit", "8"])
    assert rc == 0

    # Canlı sunucu /api/keywords/research endpoint'i (CSRF korumalı)
    store = SessionStore(tmp_path)
    session = store.create_session(
        title="SEO Oturumu",
        blocks=[{
            "label": "Landing",
            "context": "pazarlama",
            "locked_terms": ["bütçe takibi", "çevrim dışı"],
            "text": "Bütçe takibini çevrim dışı yap ve 3 saniyede kaydet.",
        }],
    )
    payload = store.build_session_payload(session)
    assert session.blocks[0].block_id in payload["keyword_reports"]
    assert payload["keyword_reports"][session.blocks[0].block_id]["retention_pct"] == 100.0

    server = create_studio_server(store, session.session_id, host="127.0.0.1", port=0)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        req = urllib.request.Request(
            f"{base_url}/api/keywords/research",
            data=json.dumps({"topic": "bütçe takibi", "context": "pazarlama", "limit": 8, "live": False}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "X-CSRF-Token": server.csrf_token,
                "Origin": base_url,
            },
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            out = json.loads(resp.read().decode("utf-8"))
            assert len(out["keywords"]) == 8
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
