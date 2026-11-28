"""Türkçe AI Slop Temizleyici komut satırı arayüzü (CLI)."""

from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from pathlib import Path
from typing import Any

from .analyzer import analyze_text, quick_clean_text
from .config import DEFAULT_SESSIONS_DIR, DEFAULT_STUDIO_HOST, DEFAULT_STUDIO_PORT
from .keywords import optimize_keywords, research_keywords, verify_keyword_preservation
from .server import create_studio_server
from .session import SessionStore
from .studio_html import export_static_studio_html


def _read_input_text(text_arg: str | None, file_arg: str | None) -> str:
    if text_arg is not None:
        return text_arg
    if file_arg:
        return Path(file_arg).read_text(encoding="utf-8")
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("Hata: --text, --file veya stdin üzerinden metin verilmelidir.")


def _parse_locked(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def _create_demo_session(store: SessionStore) -> str:
    """Gerçekçi çoklu metin örnekleriyle (UI + Blog + Pazarlama) demo oturumu oluşturur."""
    session = store.create_session(
        title="Örnek Türkçe AI Slop ve HITL İncelemesi",
        default_context="blog",
        blocks=[
            {
                "label": "Blog Giriş Paragrafı",
                "context": "blog",
                "tone": "sen",
                "locked_terms": ["yapay zeka araçları", "yazım kültürü"],
                "text": (
                    "Günümüzün hızla değişen dijital dünyasında yapay zeka araçları herşey için "
                    "benzersiz bir deneyim sunuyor — bu durum sadece iş süreçlerini değil, aynı zamanda "
                    "yazım kültürümüzü de bir üst seviyeye taşıyor. Ayrıca, üretkenliği artırmak söz konusu "
                    "olduğunda bu araçlar kritik bir rol oynuyor. Öte yandan, günün sonunda ortaya çıkan "
                    "metinler hızlı, güvenilir ve yenilikçi görünse de çoğu zaman Türkçe'de doğal durmuyor. "
                    "Sonuç olarak, siz de metinlerinizi gözden geçirmelisiniz ve kendi sesinizi korumalısınız."
                ),
            },
            {
                "label": "Uygulama UI Metinleri (Hata, Modal, Boş Durum)",
                "context": "ui",
                "tone": "sen",
                "text": (
                    "[Onboarding Başlık]\n"
                    "Finansal Özgürlüğe İlk Adımını Atmaya Hazır Mısın?\n"
                    "Hesabınızı oluşturun ve benzersiz bir deneyim ile harcamalarınızı yönetin.\n\n"
                    "[Hata Mesajı]\n"
                    "Geçersiz şifre girdiniz! İşleminiz sistem tarafından gerçekleştirilemedi, ve hesabınıza "
                    "giriş yapılamadı. Şifreni sıfırlamak yada tekrar denemek istermisin?\n\n"
                    "[Onay Penceresi]\n"
                    "Bildirim almamayı kapatmak istemediğinize emin misiniz?\n\n"
                    "[Boş Durum]\n"
                    "Henüz hiç bir kayıt bulunmamaktadır. İlk kaydınızı ekleyerek bütçenizi bir üst seviyeye taşıyın!"
                ),
            },
            {
                "label": "Landing Page Tanıtımı",
                "context": "pazarlama",
                "tone": "sen",
                "locked_terms": ["bütçe takibi", "çevrim dışı"],
                "text": (
                    "Finansal Özgürlüğün Kapılarını Aralamaya Hazır Mısın?\n"
                    "Bütçe takibi artık parmaklarının ucunda! İster yeni başlayan ister uzman ol, "
                    "çevrim dışı çalışan kusursuz bir deneyim seni bekliyor — daha önce hiç olmadığı gibi "
                    "harcamalarını yönet ve bütçeni bir üst seviyeye taşı!"
                ),
            },
        ],
    )
    # Örnek yorum ve rephrase adayları ekle
    first_block = session.blocks[0]
    span = "Günümüzün hızla değişen dijital dünyasında yapay zeka araçları herşey için benzersiz bir deneyim sunuyor"
    start = first_block.current_text.find(span)
    if start >= 0:
        store.add_comment(
            session,
            block_id=first_block.block_id,
            start=start,
            end=start + len(span),
            selected_text=span,
            instruction="Bu açılış çok yapay duruyor. Doğrudan somut bir gözlemle başla, 3 alternatif öner.",
            action="rephrase",
            target_style="dogallastir",
        )
        store.add_rephrase_candidates(
            session,
            block_id=first_block.block_id,
            start=start,
            end=start + len(span),
            original_span=span,
            candidates=[
                {
                    "style": "dogallastir",
                    "text": "Yapay zeka araçları saniyeler içinde taslak çıkarıyor ama o taslakların çoğu aynı kalıpları tekrar ediyor",
                    "rationale": "Isınma klişesini ('günümüzün hızla değişen') ve 'benzersiz bir deneyim' dolgusunu kaldırır; doğrudan gözlemle açar.",
                },
                {
                    "style": "vurucu",
                    "text": "Yapay zeka hız kazandırıyor; metnin ruhunu ise çoğu zaman düzleştiriyor",
                    "rationale": "Kısa, akıcı ve somut karşıtlık kurar.",
                },
                {
                    "style": "sadelestir",
                    "text": "Bugün pek çok ekip ilk taslağı yapay zekaya yazdırıyor",
                    "rationale": "Yalın, tek fikre odaklı başlangıç cümlesi.",
                },
            ],
        )

    ui_block = session.blocks[1]
    ui_err_span = (
        "Geçersiz şifre girdiniz! İşleminiz sistem tarafından gerçekleştirilemedi, ve hesabınıza "
        "giriş yapılamadı. Şifreni sıfırlamak yada tekrar denemek istermisin?"
    )
    ui_pos = ui_block.current_text.find(ui_err_span)
    if ui_pos >= 0:
        store.add_comment(
            session,
            block_id=ui_block.block_id,
            start=ui_pos,
            end=ui_pos + len(ui_err_span),
            selected_text=ui_err_span,
            instruction="Kullanıcıyı suçlamayan, tek kısa cümlede çözüm gösteren samimi 'sen' diliyle 3 UI seçeneği öner.",
            action="rephrase",
            target_style="samimi",
        )
        store.add_rephrase_candidates(
            session,
            block_id=ui_block.block_id,
            start=ui_pos,
            end=ui_pos + len(ui_err_span),
            original_span=ui_err_span,
            candidates=[
                {
                    "style": "samimi",
                    "text": "Şifre eşleşmedi. Tekrar dene ya da yeni şifre belirle.",
                    "rationale": "Suçlamaz, net çözüm verir ve tutarlı 'sen' dili kullanır.",
                },
                {
                    "style": "vurucu",
                    "text": "Şifre yanlış. Yeniden dene veya sıfırla.",
                    "rationale": "Dar mobil ekranlar için 6 kelimelik yalın hata mesajı.",
                },
                {
                    "style": "kurumsal",
                    "text": "Şifre eşleşmedi. Tekrar deneyebilir ya da şifrenizi sıfırlayabilirsiniz.",
                    "rationale": "Banka / B2B uygulamalar için duru ve etken 'siz' dili.",
                },
            ],
        )
    payload = store.build_session_payload(session)
    export_static_studio_html(payload, store.session_html_path(session.session_id))
    return session.session_id


def cmd_analyze(args: argparse.Namespace) -> int:
    text = _read_input_text(args.text, args.file)
    res = analyze_text(
        text,
        context=args.context,
        tone=args.tone,
        locked_terms=_parse_locked(args.locked),
    )
    if args.json:
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res.passed else "FAIL"
        print(f"[{status}] Skor: {res.score}/100 | Seviye: {res.slop_level} | Bağlam: {res.context} | Hitap: {res.metrics.pronoun_profile}")
        print(
            f"Metrikler: {res.metrics.word_count} kelime, {res.metrics.sentence_count} cümle, "
            f"ort. {res.metrics.avg_sentence_words} kelime/cümle, ritim: {res.metrics.burstiness_label}"
        )
        if not res.issues:
            print("Bulgu yok. Metin doğal Türkçe ve TDK kurallarına uygun görünüyor.")
        else:
            print(f"\nBulgular ({len(res.issues)}):")
            for iss in res.issues:
                loc = f" [{iss.start}:{iss.end}]" if iss.start >= 0 else ""
                print(f"  - [{iss.severity.upper()}] {iss.code}{loc}: {iss.message}")
                if iss.excerpt:
                    print(f"      Alıntı : {iss.excerpt}")
                print(f"      Öneri  : {iss.suggestion}")
    return 0 if (res.passed or not args.strict) else 1


def cmd_clean(args: argparse.Namespace) -> int:
    text = _read_input_text(args.text, args.file)
    out = quick_clean_text(text, context=args.context, locked_terms=_parse_locked(args.locked))
    if args.out:
        Path(args.out).write_text(out["cleaned_text"], encoding="utf-8")
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(out["cleaned_text"])
        if args.show_fixes:
            print(f"\n--- Uygulanan Güvenli TDK/Mekanik Düzeltmeler ({len(out['applied_fixes'])}) ---")
            for fx in out["applied_fixes"]:
                print(f"  - {fx['code']}: '{fx['before']}' -> '{fx['after']}'")
    return 0


def cmd_init_session(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    blocks: list[dict[str, Any]] = []
    if args.blocks_json:
        loaded = json.loads(Path(args.blocks_json).read_text(encoding="utf-8"))
        if not isinstance(loaded, list):
            raise SystemExit("Hata: --blocks-json bir JSON listesi olmalıdır.")
        blocks = loaded
    else:
        text = _read_input_text(args.text, args.file)
        blocks = [{
            "label": args.label or "Ana Metin",
            "context": args.context,
            "tone": args.tone,
            "locked_terms": _parse_locked(args.locked),
            "text": text,
        }]

    session = store.create_session(
        title=args.title or "Türkçe İnceleme Oturumu",
        blocks=blocks,
        default_context=args.context,
        default_tone=args.tone,
        session_id=args.session_id or "",
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    out = {
        "session_id": session.session_id,
        "session_json": str(store.session_json_path(session.session_id)),
        "review_html": str(html_path),
        "blocks": [
            {"block_id": b.block_id, "label": b.label, "score": payload["analyses"][b.block_id]["score"]}
            for b in session.blocks
        ],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_export_html(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    session = store.load(args.session_id)
    payload = store.build_session_payload(session)
    out_path = Path(args.out) if args.out else store.session_html_path(session.session_id)
    export_static_studio_html(payload, out_path)
    print(str(out_path))
    return 0


def cmd_studio(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    if args.demo:
        session_id = _create_demo_session(store)
    elif args.session_id:
        session_id = args.session_id
        session = store.load(session_id)
        export_static_studio_html(store.build_session_payload(session), store.session_html_path(session_id))
    else:
        text = _read_input_text(args.text, args.file)
        session = store.create_session(
            title=args.title or "Türkçe HITL Stüdyosu",
            blocks=[{
                "label": args.label or "Ana Metin",
                "context": args.context,
                "tone": args.tone,
                "locked_terms": _parse_locked(args.locked),
                "text": text,
            }],
            default_context=args.context,
            default_tone=args.tone,
        )
        session_id = session.session_id
        export_static_studio_html(store.build_session_payload(session), store.session_html_path(session_id))

    server = create_studio_server(store=store, session_id=session_id, host=args.host, port=args.port)
    actual_port = server.server_address[1]
    url = f"http://{args.host}:{actual_port}/"
    print(f"Türkçe AI Slop HITL Stüdyosu hazır: {url}")
    print(f"Oturum ID     : {session_id}")
    print(f"Statik HTML   : {store.session_html_path(session_id)}")
    print("Durdurmak için Ctrl+C tuşlarına bas.")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStüdyo sunucusu kapatıldı.")
    finally:
        server.server_close()
    return 0


def cmd_read_feedback(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    session = store.load(args.session_id)
    brief = store.build_feedback_brief(session)
    if args.json:
        print(json.dumps(brief, ensure_ascii=False, indent=2))
    else:
        print(brief["markdown_prompt"])
    return 0


def cmd_apply_revision(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    session = store.load(args.session_id)
    new_text = _read_input_text(args.text, args.file)
    resolved_ids = [c.strip() for c in (args.resolve_comments or "").split(",") if c.strip()]
    rev = store.apply_revision(
        session=session,
        block_id=args.block_id,
        new_text=new_text,
        author=args.author,
        summary=args.summary,
        resolved_comment_ids=resolved_ids,
        agent_note=args.note or "",
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    rev["review_html"] = str(html_path)
    print(json.dumps(rev, ensure_ascii=False, indent=2))
    return 0


def cmd_add_rephrases(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    session = store.load(args.session_id)
    candidates = json.loads(Path(args.candidates_json).read_text(encoding="utf-8"))
    if not isinstance(candidates, list):
        raise SystemExit("Hata: --candidates-json bir JSON listesi olmalıdır.")
    added = store.add_rephrase_candidates(
        session=session,
        block_id=args.block_id,
        start=args.start,
        end=args.end,
        candidates=candidates,
        original_span=args.original_span or "",
    )
    payload = store.build_session_payload(session)
    html_path = export_static_studio_html(payload, store.session_html_path(session.session_id))
    print(json.dumps({
        "added_count": len(added),
        "candidates": [c.to_dict() for c in added],
        "review_html": str(html_path),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_list_sessions(args: argparse.Namespace) -> int:
    store = SessionStore(args.sessions_dir)
    items = store.list_sessions()
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
    else:
        if not items:
            print("Kayıtlı oturum yok.")
        for it in items:
            print(
                f"- {it['session_id']} | {it['title']} | {it['block_count']} blok | "
                f"{it['open_comments']} açık yorum | Tur {it['round_number']}"
            )
    return 0


def cmd_research_keywords(args: argparse.Namespace) -> int:
    data = research_keywords(
        topic=args.topic,
        context=args.context,
        limit=args.limit,
        live=not args.offline,
    )
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"Konu: {data['topic']} | Bağlam: {data['context']} | Kaynaklar: {', '.join(data['sources_used'])}")
        print(f"Önerilen Ana Anahtar Kelime : {data['recommended_primary']}")
        print(f"Önerilen İkincil Terimler   : {', '.join(data['recommended_secondary'])}")
        print(f"Önerilen Kilitli Liste      : {', '.join(data['recommended_locked_terms'])}")
        print("\nAnahtar Kelime Havuzu:")
        for item in data["keywords"]:
            print(f"  - [{item['tier'].upper():11s} | {item['intent']:14s}] {item['keyword']} ({item['source']})")
        if data["warnings"]:
            print("\nNotlar:")
            for w in data["warnings"]:
                print(f"  - {w}")
    return 0


def cmd_optimize_keywords(args: argparse.Namespace) -> int:
    text = _read_input_text(args.text, args.file)
    data = optimize_keywords(
        text=text,
        primary_keyword=args.primary or "",
        secondary_keywords=_parse_locked(args.secondary),
        locked_terms=_parse_locked(args.locked),
        context=args.context,
        tone=args.tone,
    )
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if data["passed"] else "FAIL"
        print(
            f"[{status}] Bileşik: {data['combined_score']}/100 | "
            f"Doğallık: {data['naturalness_score']}/100 | SEO: {data['seo_score']}/100 | "
            f"Koruma: %{data['retention_pct']}"
        )
        for kw in data["keywords"]:
            print(
                f"  - [{kw['status'].upper():14s}] {kw['keyword']} ({kw['role']}): "
                f"{kw['count']}x (%{kw['density_pct']}) | H1:{'E' if kw['in_title_or_h1'] else 'H'} "
                f"H2:{'E' if kw['in_subheadings'] else 'H'} Giriş:{'E' if kw['in_first_100_words'] else 'H'}"
            )
        if data["recommendations"]:
            print("\nOptimizasyon Önerileri:")
            for rec in data["recommendations"]:
                print(f"  - {rec}")
    return 0 if (data["passed"] or not args.strict) else 1


def cmd_verify_keywords(args: argparse.Namespace) -> int:
    before_text = _read_input_text(args.before_text, args.before)
    after_text = _read_input_text(args.after_text, args.after)
    locked = _parse_locked(args.keywords)
    data = verify_keyword_preservation(
        before_text=before_text,
        after_text=after_text,
        locked_keywords=locked,
        context=args.context,
        tone=args.tone,
    )
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if data["passed"] else "FAIL"
        print(
            f"[{status}] Anahtar Kelime Koruması: %{data['retention_pct']} "
            f"({data['preserved_count']}/{data['locked_count']}) | "
            f"Doğallık: {data['before_naturalness_score']} -> {data['after_naturalness_score']} "
            f"({data['naturalness_delta']:+d}) | SEO: {data['after_seo_score']}/100"
        )
        for row in data["per_keyword"]:
            mark = "KORUNDU" if row["preserved"] else "KAYIP"
            print(f"  - [{mark}] {row['keyword']}: {row['before_count']}x -> {row['after_count']}x")
    return 0 if (data["passed"] or not args.strict) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="turkce-slop",
        description="Türkçe AI Slop Temizleyici, TDK Denetleyicisi ve Human-in-the-Loop HTML Stüdyosu.",
    )
    parser.add_argument(
        "--sessions-dir",
        default=str(DEFAULT_SESSIONS_DIR),
        help="Oturum klasörü (varsayılan: slop_sessions).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # analyze
    p_an = sub.add_parser("analyze", help="Türkçe metni AI slop, çeviri kokusu ve TDK kurallarına göre denetle.")
    p_an.add_argument("--text", help="Doğrudan analiz edilecek metin.")
    p_an.add_argument("--file", help="Analiz edilecek metin dosyası yolu.")
    p_an.add_argument("--context", default="genel", help="Bağlam: genel|ui|blog|pazarlama|kurumsal|sosyal|teknik.")
    p_an.add_argument("--tone", default="oto", help="Hitap tonu: oto|sen|siz.")
    p_an.add_argument("--locked", default="", help="Korunacak kilitli terimler (virgülle ayrılmış).")
    p_an.add_argument("--json", action="store_true", help="JSON çıktısı ver.")
    p_an.add_argument("--strict", action="store_true", help="Skor < 85 veya hata varsa 1 çıkış kodu döndür.")
    p_an.set_defaults(func=cmd_analyze)

    # clean
    p_cl = sub.add_parser("clean", help="Anlamı bozmadan deterministik TDK ve noktalama temizliği uygula.")
    p_cl.add_argument("--text", help="Temizlenecek metin.")
    p_cl.add_argument("--file", help="Temizlenecek dosya.")
    p_cl.add_argument("--context", default="genel")
    p_cl.add_argument("--locked", default="")
    p_cl.add_argument("--out", help="Çıktı dosyası yolu.")
    p_cl.add_argument("--show-fixes", action="store_true")
    p_cl.add_argument("--json", action="store_true")
    p_cl.set_defaults(func=cmd_clean)

    # init-session
    p_init = sub.add_parser("init-session", help="Yeni HITL inceleme oturumu ve statik review.html oluştur.")
    p_init.add_argument("--title", default="Türkçe İnceleme Oturumu")
    p_init.add_argument("--session-id", default="")
    p_init.add_argument("--blocks-json", help="Çoklu metin bloğu içeren JSON dosyası.")
    p_init.add_argument("--label", default="Ana Metin")
    p_init.add_argument("--text")
    p_init.add_argument("--file")
    p_init.add_argument("--context", default="genel")
    p_init.add_argument("--tone", default="oto")
    p_init.add_argument("--locked", default="")
    p_init.set_defaults(func=cmd_init_session)

    # studio
    p_st = sub.add_parser("studio", help="127.0.0.1 üzerinde canlı HTML HITL ve Rephrase Stüdyosunu başlat.")
    p_st.add_argument("--session-id", default="", help="Açılacak mevcut oturum ID.")
    p_st.add_argument("--demo", action="store_true", help="Hazır 3 bloklu (Blog/UI/Landing) demo oturumu başlat.")
    p_st.add_argument("--title", default="Türkçe HITL Stüdyosu")
    p_st.add_argument("--label", default="Ana Metin")
    p_st.add_argument("--text")
    p_st.add_argument("--file")
    p_st.add_argument("--context", default="genel")
    p_st.add_argument("--tone", default="oto")
    p_st.add_argument("--locked", default="")
    p_st.add_argument("--host", default=DEFAULT_STUDIO_HOST, help="Yalnızca 127.0.0.1 veya localhost.")
    p_st.add_argument("--port", type=int, default=DEFAULT_STUDIO_PORT)
    p_st.add_argument("--open", action="store_true", help="Varsayılan tarayıcıda otomatik aç.")
    p_st.set_defaults(func=cmd_studio)

    # export-html
    p_ex = sub.add_parser("export-html", help="Oturumdan sunucusuz açılabilen bağımsız review.html üret.")
    p_ex.add_argument("session_id")
    p_ex.add_argument("--out", default="")
    p_ex.set_defaults(func=cmd_export_html)

    # read-feedback
    p_fb = sub.add_parser("read-feedback", help="Oturumdaki açık kullanıcı yorumlarını ajan için dök.")
    p_fb.add_argument("session_id")
    p_fb.add_argument("--json", action="store_true")
    p_fb.set_defaults(func=cmd_read_feedback)

    # apply-revision
    p_rev = sub.add_parser("apply-revision", help="Revize edilmiş metni yeni sürüm (v2, v3...) olarak işle.")
    p_rev.add_argument("session_id")
    p_rev.add_argument("--block-id", required=True)
    p_rev.add_argument("--text")
    p_rev.add_argument("--file")
    p_rev.add_argument("--author", default="agent")
    p_rev.add_argument("--summary", default="Ajan artımlı revizyonu")
    p_rev.add_argument("--resolve-comments", default="", help="Çözülen yorum ID listesi (virgülle ayrılmış).")
    p_rev.add_argument("--note", default="", help="Kullanıcıya gösterilecek ajan notu.")
    p_rev.set_defaults(func=cmd_apply_revision)

    # add-rephrases
    p_rp = sub.add_parser("add-rephrases", help="Seçili parça veya blok için rephrase alternatiflerini oturuma ekle.")
    p_rp.add_argument("session_id")
    p_rp.add_argument("--block-id", required=True)
    p_rp.add_argument("--start", type=int, default=0)
    p_rp.add_argument("--end", type=int, default=0)
    p_rp.add_argument("--original-span", default="")
    p_rp.add_argument("--candidates-json", required=True)
    p_rp.set_defaults(func=cmd_add_rephrases)

    # list-sessions
    p_ls = sub.add_parser("list-sessions", help="Kayıtlı HITL inceleme oturumlarını listele.")
    p_ls.add_argument("--json", action="store_true")
    p_ls.set_defaults(func=cmd_list_sessions)

    # research-keywords
    p_rk = sub.add_parser("research-keywords", help="İçerik konusu için Türkçe anahtar kelime ve arama niyeti araştırması yap.")
    p_rk.add_argument("topic", help="Araştırılacak ana konu veya tohum kelime.")
    p_rk.add_argument("--context", default="blog", help="Bağlam: blog|pazarlama|ui|kurumsal|sosyal|teknik|genel.")
    p_rk.add_argument("--limit", type=int, default=20, help="Üretilecek azami anahtar kelime sayısı (5-50).")
    p_rk.add_argument("--offline", action="store_true", help="Ağa çıkmadan yalnızca yerel Türkçe niyet genişletmesi kullan.")
    p_rk.add_argument("--json", action="store_true")
    p_rk.set_defaults(func=cmd_research_keywords)

    # optimize-keywords
    p_ok = sub.add_parser("optimize-keywords", help="Metni hem SEO anahtar kelime yerleşimi/yoğunluğu hem AI slop açısından denetle.")
    p_ok.add_argument("--primary", default="", help="Ana odak anahtar kelime.")
    p_ok.add_argument("--secondary", default="", help="İkincil anahtar kelimeler (virgülle ayrılmış).")
    p_ok.add_argument("--locked", default="", help="Ek kilitli terimler (virgülle ayrılmış).")
    p_ok.add_argument("--text", help="Doğrudan metin.")
    p_ok.add_argument("--file", help="Metin dosyası.")
    p_ok.add_argument("--context", default="blog")
    p_ok.add_argument("--tone", default="oto")
    p_ok.add_argument("--json", action="store_true")
    p_ok.add_argument("--strict", action="store_true")
    p_ok.set_defaults(func=cmd_optimize_keywords)

    # verify-keywords
    p_vk = sub.add_parser("verify-keywords", help="AI slop temizliği öncesi/sonrası %%100 anahtar kelime korumasını doğrula.")
    p_vk.add_argument("--before", help="Temizlik öncesi metin dosyası.")
    p_vk.add_argument("--after", help="Temizlik sonrası metin dosyası.")
    p_vk.add_argument("--before-text", default=None, help="Temizlik öncesi doğrudan metin.")
    p_vk.add_argument("--after-text", default=None, help="Temizlik sonrası doğrudan metin.")
    p_vk.add_argument("--keywords", required=True, help="Korunması zorunlu kilitli anahtar kelimeler (virgülle ayrılmış).")
    p_vk.add_argument("--context", default="pazarlama")
    p_vk.add_argument("--tone", default="oto")
    p_vk.add_argument("--json", action="store_true")
    p_vk.add_argument("--strict", action="store_true")
    p_vk.set_defaults(func=cmd_verify_keywords)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
