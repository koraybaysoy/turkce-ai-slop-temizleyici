"""Türkçe AI Slop Temizleyici: TDK uyumlu analiz, sıfırdan doğal yazım ve HITL HTML stüdyosu."""

from __future__ import annotations

__version__ = "1.1.0"

from .analyzer import analyze_text, compute_word_diff, quick_clean_text
from .keywords import optimize_keywords, research_keywords, verify_keyword_preservation
from .models import AnalysisResult, InlineComment, RephraseCandidate, ReviewSession, TextBlock
from .session import SessionStore

__all__ = [
    "__version__",
    "AnalysisResult",
    "InlineComment",
    "RephraseCandidate",
    "ReviewSession",
    "SessionStore",
    "TextBlock",
    "analyze_text",
    "compute_word_diff",
    "optimize_keywords",
    "quick_clean_text",
    "research_keywords",
    "verify_keyword_preservation",
]
