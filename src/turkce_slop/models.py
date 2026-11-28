"""Veri modelleri: analiz sonuçları, çoklu metin blokları, HITL yorumları ve rephrase adayları."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Issue:
    """Metinde tespit edilen tekil AI slop, çeviri kokusu, TDK veya noktalama bulgusu."""

    id: str
    severity: str  # error | warning | info
    category: str  # ai_cliche | translationese | structure | punctuation | tdk_spelling | tone | rhythm | formatting | context_rule | keyword_lock
    code: str
    message: str
    suggestion: str
    start: int = -1
    end: int = -1
    excerpt: str = ""
    rule_ref: str = ""
    auto_fixable: bool = False
    replacement: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnalysisMetrics:
    """Metin uzunluğu, ritim (burstiness), edilgen oran ve hitap metrikleri."""

    char_count: int
    word_count: int
    sentence_count: int
    paragraph_count: int
    avg_sentence_words: float
    sentence_length_stdev: float
    burstiness_label: str  # dengeli | monoton | cok_kisa | yetersiz_veri
    passive_verb_hits: int
    cliche_count: int
    translationese_count: int
    tdk_issue_count: int
    punctuation_issue_count: int
    pronoun_profile: str  # sen | siz | karisik | notr

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnalysisResult:
    """Tam Türkçe AI slop ve TDK analiz çıktısı."""

    score: int
    slop_level: str  # temiz | hafif | orta | yogun
    passed: bool
    context: str
    tone: str
    metrics: AnalysisMetrics
    issues: list[Issue] = field(default_factory=list)
    locked_terms_checked: list[str] = field(default_factory=list)
    missing_locked_terms: list[str] = field(default_factory=list)
    rephrase_guidance: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "slop_level": self.slop_level,
            "passed": self.passed,
            "context": self.context,
            "tone": self.tone,
            "metrics": self.metrics.to_dict(),
            "issues": [item.to_dict() for item in self.issues],
            "locked_terms_checked": list(self.locked_terms_checked),
            "missing_locked_terms": list(self.missing_locked_terms),
            "rephrase_guidance": list(self.rephrase_guidance),
        }


@dataclass
class RevisionEntry:
    """Bir metin bloğunun geçmiş sürüm kaydı (v1, v2, v3...)."""

    version: int
    text: str
    score: int
    author: str  # user | agent | quick_clean
    summary: str
    created_at: str
    resolved_comment_ids: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RevisionEntry:
        return cls(
            version=int(data.get("version", 1)),
            text=str(data.get("text", "")),
            score=int(data.get("score", 0)),
            author=str(data.get("author", "user")),
            summary=str(data.get("summary", "")),
            created_at=str(data.get("created_at", "")),
            resolved_comment_ids=list(data.get("resolved_comment_ids", [])),
        )


@dataclass
class TextBlock:
    """Oturum içindeki tekil metin birimi (örn. Hero başlığı, blog bölümü, hata mesajı)."""

    block_id: str
    label: str
    context: str
    tone: str
    original_text: str
    current_text: str
    locked_terms: list[str] = field(default_factory=list)
    revisions: list[RevisionEntry] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "block_id": self.block_id,
            "label": self.label,
            "context": self.context,
            "tone": self.tone,
            "original_text": self.original_text,
            "current_text": self.current_text,
            "locked_terms": list(self.locked_terms),
            "revisions": [r.to_dict() for r in self.revisions],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TextBlock:
        return cls(
            block_id=str(data["block_id"]),
            label=str(data.get("label", data["block_id"])),
            context=str(data.get("context", "genel")),
            tone=str(data.get("tone", "oto")),
            original_text=str(data.get("original_text", "")),
            current_text=str(data.get("current_text", "")),
            locked_terms=list(data.get("locked_terms", [])),
            revisions=[RevisionEntry.from_dict(r) for r in data.get("revisions", [])],
        )


@dataclass
class InlineComment:
    """Kullanıcının HTML Stüdyosunda seçili metin aralığına bıraktığı geri bildirim."""

    comment_id: str
    block_id: str
    start: int
    end: int
    selected_text: str
    instruction: str
    action: str = "duzelt"  # duzelt | rephrase | kisalt | genislet | ton_degistir | koru | ozel
    target_style: str = ""
    status: str = "open"  # open | resolved | dismissed
    created_at: str = ""
    resolved_in_revision: int | None = None
    agent_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InlineComment:
        rev = data.get("resolved_in_revision")
        return cls(
            comment_id=str(data["comment_id"]),
            block_id=str(data["block_id"]),
            start=int(data.get("start", 0)),
            end=int(data.get("end", 0)),
            selected_text=str(data.get("selected_text", "")),
            instruction=str(data.get("instruction", "")),
            action=str(data.get("action", "duzelt")),
            target_style=str(data.get("target_style", "")),
            status=str(data.get("status", "open")),
            created_at=str(data.get("created_at", "")),
            resolved_in_revision=int(rev) if rev is not None else None,
            agent_note=str(data.get("agent_note", "")),
        )


@dataclass
class RephraseCandidate:
    """Seçili bir cümle/parça veya tüm blok için sunulan yeniden ifade (rephrase) seçeneği."""

    candidate_id: str
    block_id: str
    start: int
    end: int
    original_span: str
    style: str  # sadelestir | dogallastir | samimi | kurumsal | vurucu | genislet
    proposed_text: str
    rationale: str = ""
    status: str = "pending"  # pending | accepted | rejected
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RephraseCandidate:
        return cls(
            candidate_id=str(data["candidate_id"]),
            block_id=str(data["block_id"]),
            start=int(data.get("start", 0)),
            end=int(data.get("end", 0)),
            original_span=str(data.get("original_span", "")),
            style=str(data.get("style", "dogallastir")),
            proposed_text=str(data.get("proposed_text", "")),
            rationale=str(data.get("rationale", "")),
            status=str(data.get("status", "pending")),
            created_at=str(data.get("created_at", "")),
        )


@dataclass
class ReviewSession:
    """Çoklu metin, satır içi yorum ve artımlı revizyon tutan HITL oturumu."""

    session_id: str
    title: str
    created_at: str
    updated_at: str
    default_context: str = "genel"
    default_tone: str = "oto"
    round_number: int = 1
    blocks: list[TextBlock] = field(default_factory=list)
    comments: list[InlineComment] = field(default_factory=list)
    rephrase_candidates: list[RephraseCandidate] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "default_context": self.default_context,
            "default_tone": self.default_tone,
            "round_number": self.round_number,
            "blocks": [b.to_dict() for b in self.blocks],
            "comments": [c.to_dict() for c in self.comments],
            "rephrase_candidates": [r.to_dict() for r in self.rephrase_candidates],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ReviewSession:
        return cls(
            session_id=str(data["session_id"]),
            title=str(data.get("title", data["session_id"])),
            created_at=str(data.get("created_at", "")),
            updated_at=str(data.get("updated_at", "")),
            default_context=str(data.get("default_context", "genel")),
            default_tone=str(data.get("default_tone", "oto")),
            round_number=int(data.get("round_number", 1)),
            blocks=[TextBlock.from_dict(b) for b in data.get("blocks", [])],
            comments=[InlineComment.from_dict(c) for c in data.get("comments", [])],
            rephrase_candidates=[
                RephraseCandidate.from_dict(r) for r in data.get("rephrase_candidates", [])
            ],
        )
