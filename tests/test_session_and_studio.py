"""HITL oturum yönetimi, satır içi yorumlar, artımlı revizyon, rephrase ve HTML Stüdyo testleri."""

from __future__ import annotations

from pathlib import Path

from turkce_slop.cli import main as cli_main
from turkce_slop.mcp_server import (
    analyze_turkish_text,
    apply_incremental_revision,
    create_review_session,
    get_turkish_style_guide,
    mcp,
    propose_rephrase_variants,
    read_session_feedback,
)
from turkce_slop.session import SessionStore
from turkce_slop.studio_html import export_static_studio_html, render_studio_html


def test_full_hitl_incremental_revision_and_rephrase_workflow(tmp_path: Path) -> None:
    store = SessionStore(tmp_path)
    session = store.create_session(
        title="Ürün Sayfası Revizyonu",
        default_context="pazarlama",
        blocks=[
            {
                "label": "Hero Alanı",
                "context": "pazarlama",
                "tone": "sen",
                "locked_terms": ["çevrim dışı"],
                "text": "Günümüzün hızla değişen dünyasında çevrim dışı çalışan benzersiz bir deneyim sunuyor — herşey hazır!",
            },
            {
                "label": "Buton ve Hata",
                "context": "ui",
                "tone": "sen",
                "text": "Geçersiz şifre girdiniz! Tekrar denemek istermisin?",
            },
        ],
    )
    assert len(session.blocks) == 2
    hero = session.blocks[0]
    initial_score = hero.revisions[0].score
    assert initial_score < 60

    # 1. Kullanıcı metinden bir aralık seçip yorum ve rephrase isteği bırakır
    span = "benzersiz bir deneyim sunuyor"
    start = hero.current_text.find(span)
    comment = store.add_comment(
        session,
        block_id=hero.block_id,
        start=start,
        end=start + len(span),
        selected_text=span,
        instruction="Klişeyi at, somut hız avantajını yaz.",
        action="rephrase",
        target_style="vurucu",
    )

    brief = store.build_feedback_brief(session)
    assert brief["open_comment_count"] == 1
    assert comment.comment_id in brief["markdown_prompt"]
    assert span in brief["markdown_prompt"]

    # 2. Ajan seçili aralık için 2 rephrase adayı önerir
    cands = store.add_rephrase_candidates(
        session,
        block_id=hero.block_id,
        start=start,
        end=start + len(span),
        original_span=span,
        candidates=[
            {"style": "vurucu", "text": "notlarını 2 saniyede kaydeder", "rationale": "Somut süre verir."},
            {"style": "sadelestir", "text": "notlarını güvenle saklar", "rationale": "Sade ve net."},
        ],
    )
    assert len(cands) == 2

    # 3. Kullanıcı ilk rephrase adayını onaylar -> otomatik v2 oluşur
    applied = store.apply_rephrase_candidate(session, cands[0].candidate_id, decision="accepted")
    assert applied["changed"] is True
    assert applied["revision"]["version"] == 2
    assert "notlarını 2 saniyede kaydeder" in store.load(session.session_id).blocks[0].current_text

    # 4. Ajan kalan klişeleri ve TDK hatalarını temizleyip v3 revizyonu kaydeder
    session = store.load(session.session_id)
    rev3 = store.apply_revision(
        session,
        block_id=hero.block_id,
        new_text="Notlarını çevrim dışı tut, 2 saniyede ara ve her şey elinin altında kalsın.",
        author="agent",
        summary="Giriş klişesi ve TDK hataları temizlendi",
        resolved_comment_ids=[comment.comment_id],
        agent_note="Kilitli 'çevrim dışı' terimi korundu.",
    )
    assert rev3["version"] == 3
    assert rev3["new_score"] >= 90
    assert rev3["passed"] is True

    reloaded = store.load(session.session_id)
    assert reloaded.comments[0].status == "resolved"
    assert reloaded.comments[0].resolved_in_revision == 3


def test_studio_html_has_strict_csp_and_zero_unsafe_dom_apis(tmp_path: Path) -> None:
    store = SessionStore(tmp_path)
    session = store.create_session(
        title='XSS Test </script><script>alert("xss")</script>',
        blocks=[{"label": "Blok 1", "text": "Normal metin <img src=x onerror=alert(1)>"}],
    )
    payload = store.build_session_payload(session)
    html_text, csp_header = render_studio_html(payload, live_mode=False)

    # Katı CSP: unsafe-inline / unsafe-eval / harici CDN kesinlikle yok
    assert "unsafe-inline" not in html_text
    assert "unsafe-eval" not in html_text
    assert "cdn.jsdelivr" not in html_text
    assert "unpkg.com" not in html_text
    assert "frame-ancestors 'none'" in csp_header

    # Yasaklı güvensiz DOM ve yerel pencere çağrıları yok
    for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "window.alert(", "confirm(", "prompt("):
        assert forbidden not in html_text

    # Script tag kırılması engellenmiş olmalı
    assert "</script><script>" not in html_text

    out_file = export_static_studio_html(payload, store.session_html_path(session.session_id))
    assert out_file.is_file()


def test_mcp_tools_and_cli_roundtrip(tmp_path: Path) -> None:
    assert mcp.name == "turkce-ai-slop-temizleyici"
    guide = get_turkish_style_guide("ui")
    assert guide["context"] == "ui"
    assert len(guide["guidance_tr"]) >= 3

    an = analyze_turkish_text("Herşey çok güzel — benzersiz bir deneyim.", context="blog")
    assert not an["passed"]

    created = create_review_session(
        title="MCP Test",
        blocks=[{"label": "Paragraf 1", "context": "blog", "text": "Günümüzün hızla değişen dünyasında herşey hızlı."}],
        sessions_dir=str(tmp_path),
    )
    sid = created["session_id"]
    bid = created["blocks"][0]["block_id"]
    assert Path(created["review_html"]).is_file()

    propose_rephrase_variants(
        session_id=sid,
        block_id=bid,
        candidates=[{"style": "sadelestir", "text": "Yazılım ekipleri her gün daha kısa döngülerle çalışıyor."}],
        sessions_dir=str(tmp_path),
    )
    rev = apply_incremental_revision(
        session_id=sid,
        block_id=bid,
        new_text="Yazılım ekipleri artık haftalık değil günlük sürümler çıkarıyor.",
        summary="Doğallaştırıldı",
        sessions_dir=str(tmp_path),
    )
    assert rev["passed"] is True

    fb = read_session_feedback(session_id=sid, sessions_dir=str(tmp_path))
    assert fb["session_id"] == sid

    # CLI duman testi
    rc = cli_main([
        "--sessions-dir",
        str(tmp_path),
        "analyze",
        "--context",
        "genel",
        "--text",
        "Kısa ve net bir Türkçe cümle.",
        "--strict",
    ])
    assert rc == 0
