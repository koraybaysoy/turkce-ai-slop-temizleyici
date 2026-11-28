"""Türkçe AI Slop Temizleyici yerel stdio MCP sunucusu."""

from __future__ import annotations

from typing import Any

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer  # type: ignore[no-redef]

from .analyzer import analyze_text, quick_clean_text
from .config import CONTEXT_PROFILES, DEFAULT_SESSIONS_DIR, REPHRASE_STYLES, normalize_context
from .keywords import optimize_keywords, research_keywords, verify_keyword_preservation
from .session import SessionStore
from .studio_html import export_static_studio_html

mcp = _MCPServer("turkce-ai-slop-temizleyici")


@mcp.tool()
def analyze_turkish_text(
    text: str,
    context: str = "genel",
    tone: str = "oto",
    locked_terms: list[str] | None = None,
) -> dict[str, Any]:
    """Türkçe metni AI slop klişeleri, düz çeviri kalıpları, TDK yazım/noktalama, ritim ve hitap tutarlılığı açısından denetler."""
    return analyze_text(text, context=context, tone=tone, locked_terms=locked_terms).to_dict()


@mcp.tool()
def quick_clean_turkish_text(
    text: str,
    context: str = "genel",
    locked_terms: list[str] | None = None,
) -> dict[str, Any]:
    """Yazarın anlamını değiştirmeden yalnızca deterministik TDK yazım ve mekanik noktalama düzeltmelerini uygular."""
    return quick_clean_text(text, context=context, locked_terms=locked_terms)


@mcp.tool()
def create_review_session(
    title: str,
    blocks: list[dict[str, Any]],
    default_context: str = "genel",
    default_tone: str = "oto",
    session_id: str = "",
    sessions_dir: str = str(DEFAULT_SESSIONS_DIR),
) -> dict[str, Any]:
    """Tek veya çoklu Türkçe metin bloğu için Human-in-the-Loop inceleme oturumu ve statik review.html oluşturur."""
    store = SessionStore(sessions_dir)
    session = store.create_session(
        title=title,
        blocks=blocks,
        default_context=default_context,
        default_tone=default_tone,
        session_id=session_id,
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    return {
        "session_id": session.session_id,
        "session_json": str(store.session_json_path(session.session_id)),
        "review_html": str(html_path),
        "studio_command": f"turkce-slop studio --session-id {session.session_id} --open",
        "blocks": [
            {
                "block_id": b.block_id,
                "label": b.label,
                "context": b.context,
                "score": payload["analyses"][b.block_id]["score"],
                "issue_count": len(payload["analyses"][b.block_id]["issues"]),
            }
            for b in session.blocks
        ],
    }


@mcp.tool()
def read_session_feedback(
    session_id: str,
    sessions_dir: str = str(DEFAULT_SESSIONS_DIR),
) -> dict[str, Any]:
    """Kullanıcının HTML Stüdyosunda seçili metinlere bıraktığı açık yorumları ve rephrase taleplerini okur."""
    store = SessionStore(sessions_dir)
    session = store.load(session_id)
    return store.build_feedback_brief(session)


@mcp.tool()
def apply_incremental_revision(
    session_id: str,
    block_id: str,
    new_text: str,
    summary: str = "Adım adım düzeltme",
    resolved_comment_ids: list[str] | None = None,
    agent_note: str = "",
    sessions_dir: str = str(DEFAULT_SESSIONS_DIR),
) -> dict[str, Any]:
    """Ajanın düzelttiği metni yeni sürüm (v2, v3...) olarak işler, yorumları çözüldü yapar ve review.html dosyasını günceller."""
    store = SessionStore(sessions_dir)
    session = store.load(session_id)
    rev = store.apply_revision(
        session=session,
        block_id=block_id,
        new_text=new_text,
        author="agent",
        summary=summary,
        resolved_comment_ids=resolved_comment_ids,
        agent_note=agent_note,
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    rev["review_html"] = str(html_path)
    return rev


@mcp.tool()
def propose_rephrase_variants(
    session_id: str,
    block_id: str,
    candidates: list[dict[str, str]],
    start: int = 0,
    end: int = 0,
    original_span: str = "",
    sessions_dir: str = str(DEFAULT_SESSIONS_DIR),
) -> dict[str, Any]:
    """Seçili bir cümle veya tüm blok için 2-4 yeniden ifade (rephrase) alternatifini HTML Stüdyosuna ekler."""
    store = SessionStore(sessions_dir)
    session = store.load(session_id)
    added = store.add_rephrase_candidates(
        session=session,
        block_id=block_id,
        start=start,
        end=end,
        candidates=candidates,
        original_span=original_span,
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    return {
        "session_id": session.session_id,
        "block_id": block_id,
        "added_count": len(added),
        "candidates": [c.to_dict() for c in added],
        "review_html": str(html_path),
    }


@mcp.tool()
def list_review_sessions(
    sessions_dir: str = str(DEFAULT_SESSIONS_DIR),
) -> list[dict[str, Any]]:
    """Kayıtlı tüm HITL inceleme oturumlarını listeler."""
    return SessionStore(sessions_dir).list_sessions()


@mcp.tool()
def get_turkish_style_guide(context: str = "genel") -> dict[str, Any]:
    """Belirli bir bağlam (ui, blog, pazarlama, kurumsal, sosyal, teknik, genel) için Türkçe yazım kurallarını ve rephrase stillerini döndürür."""
    ctx = normalize_context(context)
    profile = CONTEXT_PROFILES[ctx]
    return {
        "context": profile.id,
        "label_tr": profile.label_tr,
        "description_tr": profile.description_tr,
        "default_tone": profile.default_tone,
        "ideal_avg_words": list(profile.ideal_avg_words),
        "guidance_tr": list(profile.guidance_tr),
        "rephrase_styles": REPHRASE_STYLES,
    }


@mcp.tool()
def research_turkish_keywords(
    topic: str,
    context: str = "blog",
    limit: int = 20,
    live: bool = True,
) -> dict[str, Any]:
    """Türkçe içerik için anahtar kelime araştırması yapar; Google TR Suggest, Wikipedia TR ve Türkçe arama amacına göre gruplanmış ana, ikincil ve uzun kuyruk kelime listesi önerir."""
    return research_keywords(topic=topic, context=context, limit=limit, live=live)


@mcp.tool()
def optimize_turkish_keywords(
    text: str,
    primary_keyword: str = "",
    secondary_keywords: list[str] | None = None,
    locked_terms: list[str] | None = None,
    context: str = "blog",
    tone: str = "oto",
) -> dict[str, Any]:
    """Metni hem Türkçe SEO anahtar kelime yerleşimi/yoğunluğu/stuffing riski hem de AI slop + TDK kurallarına göre birlikte denetler."""
    return optimize_keywords(
        text=text,
        primary_keyword=primary_keyword,
        secondary_keywords=secondary_keywords,
        locked_terms=locked_terms,
        context=context,
        tone=tone,
    )


@mcp.tool()
def verify_keyword_safe_cleanup(
    before_text: str,
    after_text: str,
    locked_keywords: list[str],
    context: str = "pazarlama",
    tone: str = "oto",
) -> dict[str, Any]:
    """AI slop temizliği öncesi ve sonrası metni kıyaslayarak kilitli anahtar kelimelerin %100 korunduğunu, stuffing olmadığını ve doğallık puanının arttığını doğrular."""
    return verify_keyword_preservation(
        before_text=before_text,
        after_text=after_text,
        locked_keywords=locked_keywords,
        context=context,
        tone=tone,
    )


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
