"""Human-in-the-Loop (HITL) çoklu metin inceleme, yorumlama, adım adım düzeltme ve rephrase oturum yönetimi."""

from __future__ import annotations

import json
import secrets
from pathlib import Path
from typing import Any

from .analyzer import analyze_text, compute_word_diff, quick_clean_text
from .keywords import optimize_keywords
from .config import (
    COMMENT_ACTIONS,
    CONTEXT_PROFILES,
    DEFAULT_SESSIONS_DIR,
    MAX_TEXT_LENGTH,
    REPHRASE_STYLES,
    normalize_context,
    normalize_tone,
)
from .models import InlineComment, RephraseCandidate, ReviewSession, RevisionEntry, TextBlock
from .utils import atomic_write_text, safe_join, slugify, utc_now_iso


class SessionStore:
    """Yerel disk üzerinde güvenli, atomik JSON oturum saklama ve adım adım düzeltme yöneticisi."""

    def __init__(self, base_dir: Path | str = DEFAULT_SESSIONS_DIR) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def session_dir(self, session_id: str) -> Path:
        clean_id = slugify(session_id, fallback="oturum")
        return safe_join(self.base_dir, clean_id)

    def session_json_path(self, session_id: str) -> Path:
        return safe_join(self.session_dir(session_id), "session.json")

    def session_html_path(self, session_id: str) -> Path:
        return safe_join(self.session_dir(session_id), "review.html")

    def list_sessions(self) -> list[dict[str, Any]]:
        """Kayıtlı tüm HITL oturumlarının özetini en yeniden eskiye sıralar."""
        results: list[dict[str, Any]] = []
        if not self.base_dir.exists():
            return results
        for child in sorted(self.base_dir.iterdir(), reverse=True):
            if not child.is_dir():
                continue
            json_path = child / "session.json"
            if not json_path.is_file():
                continue
            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
                sess = ReviewSession.from_dict(data)
                open_comments = sum(1 for c in sess.comments if c.status == "open")
                results.append({
                    "session_id": sess.session_id,
                    "title": sess.title,
                    "updated_at": sess.updated_at,
                    "round_number": sess.round_number,
                    "block_count": len(sess.blocks),
                    "open_comments": open_comments,
                    "html_path": str(child / "review.html"),
                })
            except (OSError, ValueError, KeyError):
                continue
        results.sort(key=lambda x: x["updated_at"], reverse=True)
        return results

    def save(self, session: ReviewSession) -> Path:
        session.updated_at = utc_now_iso()
        path = self.session_json_path(session.session_id)
        atomic_write_text(path, json.dumps(session.to_dict(), ensure_ascii=False, indent=2))
        return path

    def load(self, session_id: str) -> ReviewSession:
        path = self.session_json_path(session_id)
        if not path.is_file():
            raise FileNotFoundError(f"Oturum bulunamadı: {session_id}")
        data = json.loads(path.read_text(encoding="utf-8"))
        return ReviewSession.from_dict(data)

    def create_session(
        self,
        title: str,
        blocks: list[dict[str, Any]],
        default_context: str = "genel",
        default_tone: str = "oto",
        session_id: str = "",
    ) -> ReviewSession:
        """Tek veya çoklu metin bloğundan yeni HITL oturumu oluşturur."""
        now = utc_now_iso()
        ctx = normalize_context(default_context)
        tone = normalize_tone(default_tone)
        if session_id:
            sid = slugify(session_id, fallback="oturum")
        else:
            stamp = now[:16].replace("-", "").replace(":", "").replace("T", "-")
            sid = f"{stamp}-{slugify(title, fallback='metin')[:28]}-{secrets.token_hex(2)}"

        built_blocks: list[TextBlock] = []
        for idx, raw_block in enumerate(blocks, start=1):
            text = str(raw_block.get("text", "")).strip()
            if len(text) > MAX_TEXT_LENGTH:
                raise ValueError(f"Metin bloğu azami karakter sınırını aşıyor ({MAX_TEXT_LENGTH}).")
            b_ctx = normalize_context(str(raw_block.get("context", ctx)))
            b_tone = normalize_tone(str(raw_block.get("tone", tone)))
            label = str(raw_block.get("label") or f"Metin {idx}").strip()[:120]
            b_id = slugify(str(raw_block.get("block_id") or f"blok-{idx}-{label}"), fallback=f"blok-{idx}")
            # Benzersiz block_id garantisi
            existing_ids = {b.block_id for b in built_blocks}
            if b_id in existing_ids:
                b_id = f"{b_id}-{idx}"
            locked = [str(k).strip() for k in raw_block.get("locked_terms", []) if str(k).strip()]
            analysis = analyze_text(text, context=b_ctx, tone=b_tone, locked_terms=locked)
            built_blocks.append(
                TextBlock(
                    block_id=b_id,
                    label=label,
                    context=b_ctx,
                    tone=b_tone,
                    original_text=text,
                    current_text=text,
                    locked_terms=locked,
                    revisions=[
                        RevisionEntry(
                            version=1,
                            text=text,
                            score=analysis.score,
                            author="user",
                            summary="İlk taslak",
                            created_at=now,
                        )
                    ],
                )
            )

        session = ReviewSession(
            session_id=sid,
            title=title.strip()[:120] or "Türkçe İnceleme Oturumu",
            created_at=now,
            updated_at=now,
            default_context=ctx,
            default_tone=tone,
            round_number=1,
            blocks=built_blocks,
        )
        self.save(session)
        return session

    def add_block(
        self,
        session: ReviewSession,
        label: str,
        text: str,
        context: str = "",
        tone: str = "",
        locked_terms: list[str] | None = None,
    ) -> TextBlock:
        """Mevcut oturuma yeni bir metin bloğu ekler."""
        clean_text = (text or "").strip()
        if len(clean_text) > MAX_TEXT_LENGTH:
            raise ValueError(f"Metin azami karakter sınırını aşıyor ({MAX_TEXT_LENGTH}).")
        now = utc_now_iso()
        b_ctx = normalize_context(context or session.default_context)
        b_tone = normalize_tone(tone or session.default_tone)
        idx = len(session.blocks) + 1
        clean_label = (label or f"Metin {idx}").strip()[:120]
        b_id = f"blok-{idx}-{slugify(clean_label, fallback='metin')[:24]}"
        existing = {b.block_id for b in session.blocks}
        while b_id in existing:
            b_id = f"{b_id}-{secrets.token_hex(2)}"
        locked = [k.strip() for k in (locked_terms or []) if k and k.strip()]
        analysis = analyze_text(clean_text, context=b_ctx, tone=b_tone, locked_terms=locked)
        block = TextBlock(
            block_id=b_id,
            label=clean_label,
            context=b_ctx,
            tone=b_tone,
            original_text=clean_text,
            current_text=clean_text,
            locked_terms=locked,
            revisions=[
                RevisionEntry(
                    version=1,
                    text=clean_text,
                    score=analysis.score,
                    author="user",
                    summary="Yeni metin bloğu eklendi",
                    created_at=now,
                )
            ],
        )
        session.blocks.append(block)
        self.save(session)
        return block

    def _find_block(self, session: ReviewSession, block_id: str) -> TextBlock:
        for block in session.blocks:
            if block.block_id == block_id:
                return block
        raise KeyError(f"Metin bloğu bulunamadı: {block_id}")

    def add_comment(
        self,
        session: ReviewSession,
        block_id: str,
        start: int,
        end: int,
        selected_text: str,
        instruction: str,
        action: str = "duzelt",
        target_style: str = "",
    ) -> InlineComment:
        """Seçili metin aralığına satır içi kullanıcı yorumu veya rephrase talebi bırakır."""
        block = self._find_block(session, block_id)
        text_len = len(block.current_text)
        clamped_start = max(0, min(int(start), text_len))
        clamped_end = max(clamped_start, min(int(end), text_len))
        exact_selected = selected_text.strip() if selected_text else block.current_text[clamped_start:clamped_end]
        clean_action = action if action in COMMENT_ACTIONS else "duzelt"
        clean_style = target_style if target_style in REPHRASE_STYLES else ""
        clean_instruction = (instruction or "").strip()[:2000]
        if not clean_instruction:
            raise ValueError("Yorum talimatı boş olamaz.")

        comment = InlineComment(
            comment_id=f"c-{secrets.token_hex(4)}",
            block_id=block.block_id,
            start=clamped_start,
            end=clamped_end,
            selected_text=exact_selected[:1000],
            instruction=clean_instruction,
            action=clean_action,
            target_style=clean_style,
            status="open",
            created_at=utc_now_iso(),
        )
        session.comments.append(comment)
        self.save(session)
        return comment

    def update_comment_status(
        self,
        session: ReviewSession,
        comment_id: str,
        status: str,
        delete: bool = False,
    ) -> bool:
        """Yorum durumunu günceller (open/resolved/dismissed) veya siler."""
        for idx, item in enumerate(session.comments):
            if item.comment_id == comment_id:
                if delete:
                    session.comments.pop(idx)
                else:
                    if status not in ("open", "resolved", "dismissed"):
                        raise ValueError(f"Geçersiz yorum durumu: {status}")
                    item.status = status
                self.save(session)
                return True
        return False

    def apply_revision(
        self,
        session: ReviewSession,
        block_id: str,
        new_text: str,
        author: str = "agent",
        summary: str = "Adım adım düzeltme",
        resolved_comment_ids: list[str] | None = None,
        agent_note: str = "",
        context: str | None = None,
        tone: str | None = None,
        locked_terms: list[str] | None = None,
    ) -> dict[str, Any]:
        """Bir metin bloğuna yeni sürüm (v2, v3...) işler ve ilgili yorumları çözüldü yapar."""
        block = self._find_block(session, block_id)
        if len(new_text) > MAX_TEXT_LENGTH:
            raise ValueError(f"Metin azami karakter sınırını aşıyor ({MAX_TEXT_LENGTH}).")
        if context is not None:
            block.context = normalize_context(context)
        if tone is not None:
            block.tone = normalize_tone(tone)
        if locked_terms is not None:
            block.locked_terms = [t.strip() for t in locked_terms if t and t.strip()]

        prev_text = block.current_text
        prev_score = block.revisions[-1].score if block.revisions else 0
        next_version = (block.revisions[-1].version + 1) if block.revisions else 1

        analysis = analyze_text(
            new_text,
            context=block.context,
            tone=block.tone,
            locked_terms=block.locked_terms,
        )
        resolved_ids = list(resolved_comment_ids or [])
        now = utc_now_iso()
        block.current_text = new_text
        block.revisions.append(
            RevisionEntry(
                version=next_version,
                text=new_text,
                score=analysis.score,
                author=author if author in ("user", "agent", "quick_clean") else "agent",
                summary=(summary or "Revizyon")[:240],
                created_at=now,
                resolved_comment_ids=resolved_ids,
            )
        )

        if resolved_ids:
            resolved_set = set(resolved_ids)
            for comment in session.comments:
                if comment.block_id == block.block_id and comment.comment_id in resolved_set:
                    comment.status = "resolved"
                    comment.resolved_in_revision = next_version
                    if agent_note:
                        comment.agent_note = agent_note[:500]

        if author == "agent":
            session.round_number += 1

        self.save(session)
        return {
            "block_id": block.block_id,
            "version": next_version,
            "previous_score": prev_score,
            "new_score": analysis.score,
            "score_delta": analysis.score - prev_score,
            "passed": analysis.passed,
            "remaining_issues": len(analysis.issues),
            "diff": compute_word_diff(prev_text, new_text),
        }

    def quick_clean_block(self, session: ReviewSession, block_id: str) -> dict[str, Any]:
        """Bloğa yalnızca güvenli deterministik TDK ve noktalama düzeltmesi uygular."""
        block = self._find_block(session, block_id)
        clean_res = quick_clean_text(
            block.current_text,
            context=block.context,
            locked_terms=block.locked_terms,
        )
        if clean_res["cleaned_text"] == block.current_text:
            return {
                "changed": False,
                "applied_fixes": [],
                "message": "Otomatik uygulanabilecek mekanik TDK/noktalama hatası bulunmadı.",
            }
        rev_info = self.apply_revision(
            session=session,
            block_id=block.block_id,
            new_text=clean_res["cleaned_text"],
            author="quick_clean",
            summary=f"Otomatik TDK ve mekanik temizlik ({len(clean_res['applied_fixes'])} düzeltme)",
        )
        return {
            "changed": True,
            "applied_fixes": clean_res["applied_fixes"],
            "revision": rev_info,
        }

    def add_rephrase_candidates(
        self,
        session: ReviewSession,
        block_id: str,
        start: int,
        end: int,
        candidates: list[dict[str, str]],
        original_span: str = "",
    ) -> list[RephraseCandidate]:
        """Seçili bir cümle/parça veya tüm blok için rephrase alternatifleri ekler."""
        block = self._find_block(session, block_id)
        text_len = len(block.current_text)
        s = max(0, min(int(start), text_len))
        e = max(s, min(int(end), text_len))
        if s == 0 and e == 0:
            e = text_len
        span_text = original_span.strip() if original_span else block.current_text[s:e]
        now = utc_now_iso()
        added: list[RephraseCandidate] = []
        for item in candidates:
            style = str(item.get("style", "dogallastir")).strip().lower()
            if style not in REPHRASE_STYLES:
                style = "dogallastir"
            proposed = str(item.get("text") or item.get("proposed_text") or "").strip()
            if not proposed:
                continue
            cand = RephraseCandidate(
                candidate_id=f"rp-{secrets.token_hex(4)}",
                block_id=block.block_id,
                start=s,
                end=e,
                original_span=span_text,
                style=style,
                proposed_text=proposed,
                rationale=str(item.get("rationale", "")).strip()[:400],
                status="pending",
                created_at=now,
            )
            session.rephrase_candidates.append(cand)
            added.append(cand)
        self.save(session)
        return added

    def apply_rephrase_candidate(
        self,
        session: ReviewSession,
        candidate_id: str,
        decision: str = "accepted",
    ) -> dict[str, Any]:
        """Kullanıcı HTML Stüdyosunda bir rephrase adayını onaylar veya reddeder."""
        cand = next((c for c in session.rephrase_candidates if c.candidate_id == candidate_id), None)
        if cand is None:
            raise KeyError(f"Rephrase adayı bulunamadı: {candidate_id}")

        if decision == "rejected":
            cand.status = "rejected"
            self.save(session)
            return {"candidate_id": candidate_id, "status": "rejected", "changed": False}

        block = self._find_block(session, cand.block_id)
        current = block.current_text

        # Önce tam offset ile eşleştir; metin kaydıysa exact substring ile bul
        if current[cand.start:cand.end] == cand.original_span and cand.end > cand.start:
            new_text = current[:cand.start] + cand.proposed_text + current[cand.end:]
        elif cand.original_span and cand.original_span in current:
            new_text = current.replace(cand.original_span, cand.proposed_text, 1)
        elif cand.start == 0 and cand.end >= len(current):
            new_text = cand.proposed_text
        else:
            raise ValueError("Rephrase hedef parçası güncel metinde bulunamadı; metin sonradan değişmiş olabilir.")

        cand.status = "accepted"
        # Aynı aralık için bekleyen diğer adayları reddet
        for other in session.rephrase_candidates:
            if (
                other.candidate_id != cand.candidate_id
                and other.block_id == cand.block_id
                and other.status == "pending"
                and other.original_span == cand.original_span
            ):
                other.status = "rejected"

        style_label = REPHRASE_STYLES.get(cand.style, {}).get("label_tr", cand.style)
        rev_info = self.apply_revision(
            session=session,
            block_id=block.block_id,
            new_text=new_text,
            author="user",
            summary=f"Rephrase uygulandı ({style_label})",
        )
        return {
            "candidate_id": candidate_id,
            "status": "accepted",
            "changed": True,
            "revision": rev_info,
        }

    def build_session_payload(self, session: ReviewSession) -> dict[str, Any]:
        """HTML Stüdyosu ve API için tüm blok analizleri, keyword raporları ve diff ile zenginleştirilmiş oturum verisi."""
        analyses: dict[str, dict[str, Any]] = {}
        diffs: dict[str, list[dict[str, str]]] = {}
        keyword_reports: dict[str, dict[str, Any]] = {}
        for block in session.blocks:
            res = analyze_text(
                block.current_text,
                context=block.context,
                tone=block.tone,
                locked_terms=block.locked_terms,
            )
            analyses[block.block_id] = res.to_dict()
            prev_text = block.revisions[-2].text if len(block.revisions) >= 2 else block.original_text
            diffs[block.block_id] = compute_word_diff(prev_text, block.current_text)
            if block.locked_terms:
                kw_opt = optimize_keywords(
                    block.current_text,
                    primary_keyword=block.locked_terms[0],
                    secondary_keywords=block.locked_terms[1:],
                    context=block.context,
                    tone=block.tone,
                )
                keyword_reports[block.block_id] = {
                    "seo_score": kw_opt["seo_score"],
                    "retention_pct": kw_opt["retention_pct"],
                    "missing_keywords": kw_opt["missing_keywords"],
                    "stuffing_alerts": kw_opt["stuffing_alerts"],
                    "keywords": kw_opt["keywords"],
                    "recommendations": kw_opt["recommendations"],
                }

        return {
            "session": session.to_dict(),
            "analyses": analyses,
            "diffs": diffs,
            "keyword_reports": keyword_reports,
            "contexts": {
                k: {
                    "id": p.id,
                    "label_tr": p.label_tr,
                    "label_en": p.label_en,
                    "description_tr": p.description_tr,
                    "default_tone": p.default_tone,
                }
                for k, p in CONTEXT_PROFILES.items()
            },
            "rephrase_styles": REPHRASE_STYLES,
            "comment_actions": COMMENT_ACTIONS,
        }

    def build_feedback_brief(self, session: ReviewSession) -> dict[str, Any]:
        """AI ajanının adım adım düzeltme yapması için açık yorumları ve bulguları derler."""
        open_comments = [c for c in session.comments if c.status == "open"]
        by_block: dict[str, list[InlineComment]] = {}
        for c in open_comments:
            by_block.setdefault(c.block_id, []).append(c)

        lines: list[str] = [
            f"# Human-in-the-Loop Revizyon Brifingi: {session.title}",
            f"- **Oturum ID:** `{session.session_id}`",
            f"- **Tur:** {session.round_number}",
            f"- **Açık Kullanıcı Yorumu:** {len(open_comments)}",
            "",
            "## Ajan İçin Uygulama Kuralları",
            "1. Kullanıcının yorum bırakmadığı güçlü ve doğal cümlelere dokunma (minimum etkili müdahale).",
            "2. Her açık yorumu tam olarak seçili parça (`selected_text`) bağlamında uygula.",
            "3. İşlem tipi `rephrase` olan yorumlarda metni doğrudan ezmek yerine `add-rephrases` / `propose_rephrase_variants` ile 2-3 alternatif sun.",
            "4. `locked_terms` listesindeki terimleri tek harf bozmadan koru.",
            "5. Revizyonu `apply-revision` / `apply_incremental_revision` ile oturuma işle ve çözülen `comment_id` listesini ilet.",
            "",
        ]

        blocks_summary: list[dict[str, Any]] = []
        for block in session.blocks:
            b_comments = by_block.get(block.block_id, [])
            analysis = analyze_text(
                block.current_text,
                context=block.context,
                tone=block.tone,
                locked_terms=block.locked_terms,
            )
            blocks_summary.append({
                "block_id": block.block_id,
                "label": block.label,
                "context": block.context,
                "tone": block.tone,
                "current_version": block.revisions[-1].version if block.revisions else 1,
                "score": analysis.score,
                "locked_terms": block.locked_terms,
                "current_text": block.current_text,
                "open_comments": [c.to_dict() for c in b_comments],
                "top_lint_issues": [i.to_dict() for i in analysis.issues[:12]],
            })
            if not b_comments and analysis.passed:
                continue
            lines.append(f"## Blok: {block.label} (`{block.block_id}`)")
            lines.append(
                f"- Bağlam: `{block.context}` | Hitap: `{block.tone}` | Güncel Skor: **{analysis.score}/100**"
            )
            if block.locked_terms:
                lines.append(f"- Kilitli Terimler: {', '.join(block.locked_terms)}")
            lines.append("")
            lines.append("### Güncel Metin")
            lines.append("```text")
            lines.append(block.current_text)
            lines.append("```")
            if b_comments:
                lines.append("")
                lines.append("### Açık Kullanıcı Yorumları")
                for c in b_comments:
                    action_label = COMMENT_ACTIONS.get(c.action, c.action)
                    style_note = f" [Hedef Stil: {c.target_style}]" if c.target_style else ""
                    lines.append(
                        f"- **`{c.comment_id}` ({action_label}{style_note}):** "
                        f"Seçili parça: `\"{c.selected_text}\"` (aralık {c.start}-{c.end}) -> Talimat: {c.instruction}"
                    )
            if analysis.issues:
                lines.append("")
                lines.append("### Kalan Otomatik Denetim Bulguları")
                for iss in analysis.issues[:8]:
                    lines.append(f"- [{iss.severity.upper()}] `{iss.code}`: {iss.message} ({iss.suggestion})")
            lines.append("")

        return {
            "session_id": session.session_id,
            "title": session.title,
            "round_number": session.round_number,
            "open_comment_count": len(open_comments),
            "blocks": blocks_summary,
            "markdown_prompt": "\n".join(lines).strip() + "\n",
        }
