"""Lex / Redline / Notion AI tarzı ultra-sade, sıfır CDN, katı CSP ve sıfır innerHTML Türkçe metin inceleme ve BubbleMenu arayüzü."""

from __future__ import annotations

import html
import json
import secrets
from pathlib import Path
from typing import Any

from .utils import atomic_write_text


def _safe_json_for_script_tag(obj: Any) -> str:
    """JSON verisini <script type='application/json'> içine XSS riski olmadan gömer."""
    raw = json.dumps(obj, ensure_ascii=False)
    return (
        raw.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


_STUDIO_CSS = """/* Ultra-sade Türkçe Metin İnceleme ve Yüzer BubbleMenu Arayüzü */
:root {
  --bg: #ffffff;
  --surface: #fafafa;
  --fg: #18181b;
  --muted: #71717a;
  --border: #e4e4e7;
  --primary: #18181b;
  --primary-fg: #fafafa;
  --bubble-bg: #18181b;
  --bubble-fg: #fafafa;
  --bubble-muted: #a1a1aa;
  --rose: #e11d48;
  --rose-soft: rgba(225, 29, 72, 0.11);
  --amber: #d97706;
  --amber-soft: rgba(217, 119, 6, 0.12);
  --violet: #7c3aed;
  --violet-soft: rgba(124, 58, 237, 0.13);
  --emerald: #059669;
  --emerald-soft: rgba(5, 150, 105, 0.11);
  --shadow-float: 0 10px 30px rgba(9, 9, 11, 0.18);
  --shadow-pop: 0 8px 24px rgba(9, 9, 11, 0.11);
}

body.dark {
  --bg: #0c0c0e;
  --surface: #141417;
  --fg: #f4f4f5;
  --muted: #a1a1aa;
  --border: #27272a;
  --primary: #fafafa;
  --primary-fg: #09090b;
  --bubble-bg: #27272a;
  --bubble-fg: #fafafa;
  --bubble-muted: #a1a1aa;
  --rose: #fb7185;
  --rose-soft: rgba(251, 113, 133, 0.16);
  --amber: #fbbf24;
  --amber-soft: rgba(251, 191, 36, 0.15);
  --violet: #c4b5fd;
  --violet-soft: rgba(167, 139, 250, 0.2);
  --emerald: #34d399;
  --emerald-soft: rgba(52, 211, 153, 0.15);
  --shadow-float: 0 12px 34px rgba(0, 0, 0, 0.55);
  --shadow-pop: 0 10px 28px rgba(0, 0, 0, 0.45);
}

* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; min-height: 100%; }
body {
  background: var(--bg);
  color: var(--fg);
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 15px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
.hidden { display: none !important; }

/* İnce tek satırlık üst şerit */
.topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  height: 54px;
  padding: 0 20px;
  border-bottom: 1px solid var(--border);
  background: var(--bg);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.top-left, .top-right {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.doc-select {
  border: 1px solid transparent;
  background: transparent;
  color: var(--fg);
  font-family: inherit;
  font-size: 14px;
  font-weight: 600;
  padding: 5px 8px;
  border-radius: 7px;
  cursor: pointer;
  max-width: 260px;
}
.doc-select:hover { background: var(--surface); border-color: var(--border); }
.doc-title {
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 240px;
}

.score-dot-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--fg);
  border-radius: 999px;
  padding: 4px 10px;
  font-family: inherit;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.dot.good { background: var(--emerald); }
.dot.warn { background: var(--amber); }
.dot.bad { background: var(--rose); }

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  border-radius: 8px;
  padding: 6px 10px;
  font-family: inherit;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.12s ease, color 0.12s ease;
}
.btn:hover { background: var(--surface); color: var(--fg); }
.btn.active { background: var(--surface); color: var(--fg); border-color: var(--border); }
.btn.outline { border-color: var(--border); color: var(--fg); }
.btn.primary {
  background: var(--primary);
  color: var(--primary-fg);
  border-color: var(--primary);
  font-weight: 600;
  padding: 6px 13px;
}
.btn.primary:hover { opacity: 0.88; background: var(--primary); color: var(--primary-fg); }
.btn.sm { padding: 4px 8px; font-size: 12px; }

/* Ortalanmış sade yazı kağıdı */
.page-wrap {
  max-width: 740px;
  margin: 0 auto;
  padding: 44px 24px 120px;
}

.doc-meta-line {
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.paper {
  font-family: Georgia, "Iowan Old Style", "Segoe UI", serif;
  font-size: 18px;
  line-height: 1.9;
  color: var(--fg);
  white-space: pre-wrap;
  word-break: break-word;
  user-select: text;
  min-height: 160px;
}
.paper.sans {
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 16.5px;
}

/* İnce, göz yormayan satır içi vurgular */
.u-error {
  text-decoration: underline wavy var(--rose);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 4px;
  cursor: pointer;
}
.u-error:hover { background: var(--rose-soft); border-radius: 3px; }
.u-warning {
  text-decoration: underline dotted var(--amber);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 4px;
  cursor: pointer;
}
.u-warning:hover { background: var(--amber-soft); border-radius: 3px; }
.u-comment {
  background: var(--violet-soft);
  border-bottom: 2px solid var(--violet);
  border-radius: 3px;
  cursor: pointer;
}
.u-keyword {
  border-bottom: 2px solid var(--emerald);
  background: var(--emerald-soft);
  border-radius: 3px;
}

/* Diff görünümü (aynı kağıt üstünde) */
.diff-del {
  background: var(--rose-soft);
  color: var(--rose);
  text-decoration: line-through;
  border-radius: 3px;
  padding: 0 2px;
}
.diff-ins {
  background: var(--emerald-soft);
  color: var(--emerald);
  border-radius: 3px;
  padding: 0 2px;
}

/* Seçimin tam üstünde açılan yüzer BubbleMenu (Lex / Notion AI tarzı) */
.bubble-menu {
  position: fixed;
  z-index: 300;
  background: var(--bubble-bg);
  color: var(--bubble-fg);
  border-radius: 11px;
  box-shadow: var(--shadow-float);
  padding: 5px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-width: min(460px, calc(100vw - 24px));
}
.bubble-pills {
  display: flex;
  align-items: center;
  gap: 2px;
}
.bubble-btn {
  border: none;
  background: transparent;
  color: var(--bubble-fg);
  font-family: inherit;
  font-size: 12.5px;
  font-weight: 600;
  padding: 6px 11px;
  border-radius: 7px;
  cursor: pointer;
  white-space: nowrap;
}
.bubble-btn:hover { background: rgba(255, 255, 255, 0.13); }
.bubble-btn.active { background: rgba(255, 255, 255, 0.22); }
.bubble-sep { width: 1px; height: 16px; background: rgba(255, 255, 255, 0.16); margin: 0 2px; }

.bubble-form {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 4px 5px 5px;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}
.bubble-input-row {
  display: flex;
  align-items: center;
  gap: 6px;
}
.bubble-input {
  flex: 1;
  min-width: 220px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.08);
  color: var(--bubble-fg);
  border-radius: 7px;
  padding: 6px 9px;
  font-family: inherit;
  font-size: 13px;
}
.bubble-input::placeholder { color: var(--bubble-muted); }
.bubble-input:focus { outline: none; border-color: rgba(255, 255, 255, 0.5); }

.bubble-style-row {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}
.bubble-chip {
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: transparent;
  color: var(--bubble-muted);
  border-radius: 999px;
  padding: 2px 9px;
  font-size: 11.5px;
  font-family: inherit;
  cursor: pointer;
}
.bubble-chip.active { background: #fafafa; color: #09090b; border-color: #fafafa; font-weight: 600; }

/* Tekil bulgu tıklandığında açılan mini popover */
.issue-popover {
  position: fixed;
  z-index: 280;
  width: min(360px, calc(100vw - 24px));
  background: var(--bg);
  color: var(--fg);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  box-shadow: var(--shadow-pop);
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}
.pop-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.pop-tag { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--rose); }
.pop-tag.warn { color: var(--amber); }
.pop-fix { font-size: 12.5px; color: var(--emerald); }

/* Kağıt altı sade bloklar (yalnızca veri varsa görünür) */
.below-section {
  margin-top: 34px;
  padding-top: 20px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.section-head {
  font-size: 12px;
  font-weight: 600;
  color: var(--muted);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.kw-line {
  margin-top: 24px;
  font-size: 12.5px;
  color: var(--muted);
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.kw-ok { color: var(--emerald); font-weight: 600; }
.kw-miss { color: var(--rose); font-weight: 600; }

.note-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 9px;
  background: var(--surface);
  font-size: 13.5px;
}
.note-row.resolved { opacity: 0.55; }
.note-main { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
.note-quote {
  font-size: 12px;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 540px;
}
.note-tag {
  font-size: 11px;
  font-weight: 600;
  color: var(--violet);
  margin-right: 6px;
}
.note-actions { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }

.rp-card {
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  background: var(--surface);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.rp-text { font-size: 15px; line-height: 1.65; }
.rp-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 12px;
  color: var(--muted);
}

/* Sade Düzenle modu */
.edit-bar {
  display: grid;
  grid-template-columns: 1.5fr 1fr 0.8fr;
  gap: 8px;
  margin-bottom: 10px;
}
@media (max-width: 640px) { .edit-bar { grid-template-columns: 1fr; } }
.input-clean, .textarea-clean, .select-clean {
  width: 100%;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--fg);
  border-radius: 8px;
  padding: 8px 11px;
  font-family: inherit;
  font-size: 14px;
}
.textarea-clean {
  font-family: Georgia, "Iowan Old Style", "Segoe UI", serif;
  font-size: 17px;
  line-height: 1.8;
  min-height: 300px;
  resize: vertical;
  margin-top: 8px;
  background: var(--bg);
}
.input-clean:focus, .textarea-clean:focus, .select-clean:focus {
  outline: 2px solid var(--primary);
  outline-offset: 1px;
}
.edit-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 12px;
}
.quiet-hint {
  margin-top: 32px;
  text-align: center;
  font-size: 12.5px;
  color: var(--muted);
}

/* Modal & Toast (sıfır native alert/confirm/prompt) */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(9, 9, 11, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  z-index: 400;
}
.modal-box {
  width: min(560px, 100%);
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 18px 20px;
  box-shadow: var(--shadow-float);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.modal-title { margin: 0; font-size: 15px; font-weight: 700; }

.toast-stack {
  position: fixed;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 500;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.toast {
  background: var(--bubble-bg);
  color: var(--bubble-fg);
  padding: 8px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
  box-shadow: var(--shadow-float);
}
.toast.error { background: var(--rose); color: #ffffff; }
"""

_STUDIO_JS = r"""(function () {
  "use strict";

  const bootEl = document.getElementById("studio-bootstrap");
  if (!bootEl) return;
  const BOOT = JSON.parse(bootEl.textContent || "{}");

  const params = new URLSearchParams(window.location.search);
  const initView = params.get("view") === "diff" || params.get("tab") === "diff";

  const STATE = {
    liveMode: Boolean(BOOT.live_mode),
    csrfToken: BOOT.csrf_token || "",
    session: BOOT.session || { blocks: [], comments: [], rephrase_candidates: [] },
    analyses: BOOT.analyses || {},
    diffs: BOOT.diffs || {},
    keywordReports: BOOT.keyword_reports || {},
    contexts: BOOT.contexts || {},
    rephraseStyles: BOOT.rephrase_styles || {},
    commentActions: BOOT.comment_actions || {},
    activeBlockId: (BOOT.session && BOOT.session.blocks && BOOT.session.blocks[0])
      ? BOOT.session.blocks[0].block_id
      : "",
    editMode: false,
    diffMode: initView,
    showHighlights: true,
    showResolved: false,
    selection: null, // { start, end, text, rect }
    bubbleAction: "", // "" | duzelt | rephrase | kisalt | ton_degistir
    bubbleStyle: "dogallastir",
    activeIssuePop: null, // { issue, rect }
  };

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v === undefined || v === null || v === false) continue;
        if (k === "className") node.className = String(v);
        else if (k === "textContent") node.textContent = String(v);
        else if (k === "value") node.value = String(v);
        else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2).toLowerCase(), v);
        else node.setAttribute(k, String(v));
      }
    }
    if (children !== undefined && children !== null) {
      const list = Array.isArray(children) ? children : [children];
      for (const ch of list) {
        if (ch === undefined || ch === null || ch === false) continue;
        node.appendChild(typeof ch === "string" || typeof ch === "number" ? document.createTextNode(String(ch)) : ch);
      }
    }
    return node;
  }

  function toast(msg, isErr) {
    const stack = document.getElementById("toast-stack");
    if (!stack) return;
    const node = el("div", { className: "toast" + (isErr ? " error" : ""), textContent: msg });
    stack.appendChild(node);
    window.setTimeout(function () { node.remove(); }, 2800);
  }

  function activeBlock() {
    const blocks = STATE.session.blocks || [];
    for (const b of blocks) if (b.block_id === STATE.activeBlockId) return b;
    if (blocks.length) {
      STATE.activeBlockId = blocks[0].block_id;
      return blocks[0];
    }
    return null;
  }

  function activeAnalysis() {
    const b = activeBlock();
    return b ? (STATE.analyses[b.block_id] || null) : null;
  }

  function scoreClass(score) {
    return score >= 85 ? "good" : (score >= 60 ? "warn" : "bad");
  }

  async function apiPost(path, payload) {
    const resp = await fetch(path, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRF-Token": STATE.csrfToken,
      },
      body: JSON.stringify(payload || {}),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || ("Hata: " + resp.status));
    return data;
  }

  function syncPayload(data) {
    if (data.session) STATE.session = data.session;
    if (data.analyses) STATE.analyses = data.analyses;
    if (data.diffs) STATE.diffs = data.diffs;
    if (data.keyword_reports) STATE.keywordReports = data.keyword_reports;
  }

  async function refreshSession() {
    if (!STATE.liveMode) return;
    try {
      const resp = await fetch("/api/session", { cache: "no-store" });
      if (!resp.ok) throw new Error("Yenilenemedi");
      syncPayload(await resp.json());
      render();
      toast("Güncellendi.");
    } catch (e) {
      toast(e.message || "Sunucuya ulaşılamadı.", true);
    }
  }

  function buildBriefMarkdown() {
    const sess = STATE.session;
    const open = (sess.comments || []).filter(function (c) { return c.status === "open"; });
    const lines = [
      "# Revizyon Notları: " + (sess.title || "Türkçe Metin"),
      "- Oturum: `" + (sess.session_id || "statik") + "` | Açık yorum: " + open.length,
      "",
    ];
    for (const b of (sess.blocks || [])) {
      const bOpen = open.filter(function (c) { return c.block_id === b.block_id; });
      if (!bOpen.length && (sess.blocks || []).length > 1) continue;
      lines.push("## " + b.label + " (`" + b.block_id + "`, bağlam: " + b.context + ", hitap: " + b.tone + ")");
      if (b.locked_terms && b.locked_terms.length) lines.push("Kilitli anahtar kelimeler: " + b.locked_terms.join(", "));
      lines.push("```text");
      lines.push(b.current_text || "");
      lines.push("```");
      for (const c of bOpen) {
        const tag = STATE.commentActions[c.action] || c.action;
        const st = c.target_style ? (" [" + c.target_style + "]") : "";
        lines.push("- `" + c.comment_id + "` (" + tag + st + ") `\"" + c.selected_text + "\"` -> " + c.instruction);
      }
      lines.push("");
    }
    return lines.join("\n");
  }

  function closeFloating() {
    STATE.selection = null;
    STATE.bubbleAction = "";
    STATE.activeIssuePop = null;
    renderFloating();
  }

  async function submitComment(blockId, start, end, selectedText, instruction, action, style) {
    if (STATE.liveMode) {
      try {
        const data = await apiPost("/api/comment/add", {
          block_id: blockId,
          start: start,
          end: end,
          selected_text: selectedText,
          instruction: instruction,
          action: action,
          target_style: style || "",
        });
        syncPayload(data);
        closeFloating();
        render();
        toast("Yorum eklendi.");
      } catch (e) {
        toast(e.message, true);
      }
      return;
    }
    STATE.session.comments.push({
      comment_id: "c-" + Math.random().toString(16).slice(2, 10),
      block_id: blockId,
      start: start,
      end: end,
      selected_text: selectedText,
      instruction: instruction,
      action: action,
      target_style: style || "",
      status: "open",
      created_at: new Date().toISOString(),
    });
    closeFloating();
    render();
    toast("Yorum eklendi.");
  }

  async function updateComment(comment, status, remove) {
    if (STATE.liveMode) {
      try {
        const data = await apiPost("/api/comment/status", {
          comment_id: comment.comment_id,
          status: status,
          delete: remove,
        });
        syncPayload(data);
        render();
      } catch (e) {
        toast(e.message, true);
      }
      return;
    }
    if (remove) {
      STATE.session.comments = STATE.session.comments.filter(function (x) { return x.comment_id !== comment.comment_id; });
    } else {
      comment.status = status;
    }
    render();
  }

  async function applyRephrase(cand, decision) {
    if (STATE.liveMode) {
      try {
        const data = await apiPost("/api/rephrase/apply", {
          candidate_id: cand.candidate_id,
          decision: decision,
        });
        syncPayload(data);
        render();
        toast(decision === "accepted" ? "Uygulandı." : "Kapatıldı.");
      } catch (e) {
        toast(e.message, true);
      }
      return;
    }
    const block = activeBlock();
    if (decision === "accepted" && block) {
      block.current_text = block.current_text.includes(cand.original_span)
        ? block.current_text.replace(cand.original_span, cand.proposed_text)
        : cand.proposed_text;
      cand.status = "accepted";
      toast("Uygulandı.");
    } else {
      cand.status = "rejected";
    }
    render();
  }

  async function runQuickClean(block) {
    if (!STATE.liveMode) {
      toast("Tek tık TDK temizliği canlı sunucuda ('turkce-slop studio') çalışır.");
      return;
    }
    try {
      const data = await apiPost("/api/block/quick-clean", { block_id: block.block_id });
      syncPayload(data);
      render();
      if (data.result && data.result.changed) {
        toast(data.result.applied_fixes.length + " TDK / noktalama hatası düzeltildi.");
      } else {
        toast("Düzeltilecek mekanik TDK hatası yok.");
      }
    } catch (e) {
      toast(e.message, true);
    }
  }

  function computeOffsetFromRange(root, range) {
    let pos = 0;
    let start = -1;
    let end = -1;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node) {
      const len = node.nodeValue ? node.nodeValue.length : 0;
      if (node === range.startContainer) start = pos + range.startOffset;
      if (node === range.endContainer) {
        end = pos + range.endOffset;
        break;
      }
      pos += len;
      node = walker.nextNode();
    }
    return (start >= 0 && end > start) ? { start: start, end: end } : null;
  }

  function renderTopbar() {
    const bar = document.getElementById("topbar");
    if (!bar) return;
    bar.replaceChildren();

    const block = activeBlock();
    const analysis = activeAnalysis();
    const blocks = STATE.session.blocks || [];
    const openTotal = (STATE.session.comments || []).filter(function (c) { return c.status === "open"; }).length;

    const left = el("div", { className: "top-left" });
    if (blocks.length > 1) {
      const sel = el("select", {
        className: "doc-select",
        "aria-label": "Metin seç",
        onChange: function (e) {
          STATE.activeBlockId = e.target.value;
          STATE.editMode = false;
          closeFloating();
          render();
        },
      });
      for (const b of blocks) {
        const opt = el("option", { value: b.block_id, textContent: b.label });
        if (b.block_id === STATE.activeBlockId) opt.selected = true;
        sel.appendChild(opt);
      }
      left.appendChild(sel);
    } else if (block) {
      left.appendChild(el("span", { className: "doc-title", textContent: block.label }));
    }

    left.appendChild(el("button", {
      type: "button",
      className: "btn sm",
      title: "Yeni metin ekle",
      textContent: "+ Metin",
      onClick: openAddModal,
    }));

    if (analysis) {
      const issueCnt = (analysis.issues || []).length;
      left.appendChild(el("button", {
        type: "button",
        className: "score-dot-btn",
        title: "Satır içi vurguları aç / gizle",
        onClick: function () {
          STATE.showHighlights = !STATE.showHighlights;
          closeFloating();
          render();
        },
      }, [
        el("span", { className: "dot " + scoreClass(analysis.score) }),
        el("span", { textContent: analysis.score + "/100" + (issueCnt ? " · " + issueCnt + " not" : " · Temiz") }),
      ]));
    }

    const right = el("div", { className: "top-right" });
    if (block) {
      const hasAutoFix = analysis && (analysis.issues || []).some(function (i) { return i.auto_fixable; });
      if (hasAutoFix && STATE.liveMode) {
        right.appendChild(el("button", {
          type: "button",
          className: "btn outline sm",
          title: "Kesin TDK ve noktalama hatalarını tek tıkla düzelt",
          textContent: "TDK Temizle",
          onClick: function () { runQuickClean(block); },
        }));
      }

      if ((block.revisions || []).length >= 2) {
        right.appendChild(el("button", {
          type: "button",
          className: "btn" + (STATE.diffMode ? " active" : ""),
          textContent: "Fark",
          onClick: function () {
            STATE.diffMode = !STATE.diffMode;
            STATE.editMode = false;
            closeFloating();
            render();
          },
        }));
      }

      right.appendChild(el("button", {
        type: "button",
        className: "btn" + (STATE.editMode ? " active" : ""),
        textContent: STATE.editMode ? "Önizle" : "Düzenle",
        onClick: function () {
          STATE.editMode = !STATE.editMode;
          STATE.diffMode = false;
          closeFloating();
          render();
        },
      }));
    }

    if (STATE.liveMode) {
      right.appendChild(el("button", {
        type: "button",
        className: "btn",
        title: "Ajan revizyonlarını yenile",
        textContent: "Yenile",
        onClick: refreshSession,
      }));
    }

    right.appendChild(el("button", {
      type: "button",
      className: "btn primary",
      textContent: openTotal > 0 ? ("Ajana Kopyala (" + openTotal + ")") : "Ajana Kopyala",
      onClick: async function () {
        const md = buildBriefMarkdown();
        try {
          await navigator.clipboard.writeText(md);
          toast(STATE.liveMode ? "Kopyalandı ve oturuma kaydedildi." : "Geri bildirim paketi kopyalandı.");
        } catch (_e) {
          openCopyModal(md);
        }
      },
    }));

    right.appendChild(el("button", {
      type: "button",
      className: "btn sm",
      title: "Açık / koyu tema",
      textContent: document.body.classList.contains("dark") ? "Açık" : "Koyu",
      onClick: function () {
        document.body.classList.toggle("dark");
        renderTopbar();
      },
    }));

    bar.appendChild(left);
    bar.appendChild(right);
  }

  function buildPaperNode(block, analysis) {
    const text = block.current_text || "";
    const paper = el("article", {
      id: "paper-canvas",
      className: "paper" + (block.context === "ui" || block.context === "teknik" ? " sans" : ""),
    });

    if (STATE.diffMode) {
      const chunks = STATE.diffs[block.block_id] || [];
      for (const ch of chunks) {
        if (ch.op === "delete") paper.appendChild(el("span", { className: "diff-del", textContent: ch.text }));
        else if (ch.op === "insert") paper.appendChild(el("span", { className: "diff-ins", textContent: ch.text }));
        else paper.appendChild(document.createTextNode(ch.text));
      }
      return paper;
    }

    const marks = [];
    const openComments = (STATE.session.comments || []).filter(function (c) {
      return c.block_id === block.block_id && c.status === "open" && c.end > c.start;
    });
    for (const c of openComments) {
      marks.push({ start: c.start, end: c.end, kind: "comment", prio: 4, ref: c });
    }
    if (STATE.showHighlights) {
      const kwRep = STATE.keywordReports[block.block_id];
      if (kwRep && Array.isArray(kwRep.keywords)) {
        for (const kw of kwRep.keywords) {
          for (const pos of (kw.positions || [])) {
            if (pos[0] >= 0 && pos[1] > pos[0] && pos[1] <= text.length) {
              marks.push({ start: pos[0], end: pos[1], kind: "keyword", prio: 2.5, ref: kw });
            }
          }
        }
      }
      if (analysis && Array.isArray(analysis.issues)) {
        for (const iss of analysis.issues) {
          if (iss.start >= 0 && iss.end > iss.start && iss.end <= text.length) {
            marks.push({
              start: iss.start,
              end: iss.end,
              kind: iss.severity === "error" ? "error" : "warning",
              prio: iss.severity === "error" ? 3 : 2,
              ref: iss,
            });
          }
        }
      }
    }

    const pts = new Set([0, text.length]);
    for (const m of marks) {
      pts.add(Math.max(0, Math.min(text.length, m.start)));
      pts.add(Math.max(0, Math.min(text.length, m.end)));
    }
    const sorted = Array.from(pts).sort(function (a, b) { return a - b; });

    for (let i = 0; i < sorted.length - 1; i += 1) {
      const s = sorted[i];
      const e = sorted[i + 1];
      if (e <= s) continue;
      let best = null;
      for (const m of marks) {
        if (m.start <= s && m.end >= e && (!best || m.prio > best.prio)) best = m;
      }
      const attrs = { textContent: text.slice(s, e) };
      if (best) {
        attrs.className = "u-" + best.kind;
        if (best.kind === "error" || best.kind === "warning") {
          attrs.onClick = function (ev) {
            ev.stopPropagation();
            const sel = window.getSelection();
            if (sel && !sel.isCollapsed) return;
            STATE.selection = null;
            STATE.activeIssuePop = { issue: best.ref, rect: ev.currentTarget.getBoundingClientRect() };
            renderFloating();
          };
        }
      }
      paper.appendChild(el("span", attrs));
    }

    paper.addEventListener("mouseup", function () {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed || sel.rangeCount === 0) return;
      const range = sel.getRangeAt(0);
      if (!paper.contains(range.commonAncestorContainer)) return;
      const off = computeOffsetFromRange(paper, range);
      if (!off) return;
      const chosen = text.slice(off.start, off.end);
      if (!chosen.trim()) return;
      STATE.activeIssuePop = null;
      STATE.selection = { start: off.start, end: off.end, text: chosen, rect: range.getBoundingClientRect() };
      STATE.bubbleAction = "";
      renderFloating();
    });

    return paper;
  }

  function renderPage() {
    const host = document.getElementById("page-wrap");
    if (!host) return;
    host.replaceChildren();

    const block = activeBlock();
    if (!block) {
      host.appendChild(el("div", { className: "quiet-hint", textContent: "Metin eklemek için üstten '+ Metin' düğmesine tıkla." }));
      return;
    }

    const analysis = activeAnalysis();
    const ctxMeta = STATE.contexts[block.context] || { label_tr: block.context };
    const revVer = (block.revisions && block.revisions.length) ? block.revisions[block.revisions.length - 1].version : 1;

    host.appendChild(el("div", { className: "doc-meta-line" }, [
      el("span", { textContent: ctxMeta.label_tr + " · hitap: " + block.tone + " · v" + revVer }),
      el("span", { textContent: (analysis && analysis.metrics ? analysis.metrics.word_count : 0) + " kelime" }),
    ]));

    if (STATE.editMode) {
      const labelInp = el("input", { className: "input-clean", type: "text", value: block.label, placeholder: "Başlık" });
      const ctxSel = el("select", { className: "select-clean" });
      for (const [k, c] of Object.entries(STATE.contexts)) {
        const opt = el("option", { value: k, textContent: c.label_tr });
        if (k === block.context) opt.selected = true;
        ctxSel.appendChild(opt);
      }
      const toneSel = el("select", { className: "select-clean" });
      for (const [tk, tl] of [["oto", "Hitap: Otomatik"], ["sen", "Hitap: Sen"], ["siz", "Hitap: Siz"]]) {
        const opt = el("option", { value: tk, textContent: tl });
        if (tk === block.tone) opt.selected = true;
        toneSel.appendChild(opt);
      }
      const kwInp = el("input", {
        className: "input-clean",
        type: "text",
        value: (block.locked_terms || []).join(", "),
        placeholder: "Kilitli anahtar kelimeler (opsiyonel, virgülle ayır)",
      });
      const ta = el("textarea", { className: "textarea-clean", value: block.current_text });

      host.appendChild(el("div", { className: "edit-bar" }, [labelInp, ctxSel, toneSel]));
      host.appendChild(kwInp);
      host.appendChild(ta);
      host.appendChild(el("div", { className: "edit-actions" }, [
        el("button", { type: "button", className: "btn", textContent: "Vazgeç", onClick: function () { STATE.editMode = false; render(); } }),
        el("button", {
          type: "button",
          className: "btn primary",
          textContent: "Kaydet",
          onClick: async function () {
            const locked = kwInp.value.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
            if (STATE.liveMode) {
              try {
                const data = await apiPost("/api/block/update", {
                  block_id: block.block_id,
                  label: labelInp.value.trim() || block.label,
                  context: ctxSel.value,
                  tone: toneSel.value,
                  locked_terms: locked,
                  text: ta.value,
                  summary: "Elle düzenlendi",
                });
                syncPayload(data);
                STATE.editMode = false;
                render();
                toast("Kaydedildi.");
              } catch (e) {
                toast(e.message, true);
              }
              return;
            }
            block.label = labelInp.value.trim() || block.label;
            block.context = ctxSel.value;
            block.tone = toneSel.value;
            block.locked_terms = locked;
            block.current_text = ta.value;
            STATE.editMode = false;
            render();
            toast("Kaydedildi.");
          },
        }),
      ]));
      return;
    }

    host.appendChild(buildPaperNode(block, analysis));

    // Kilitli anahtar kelimeler varsa yalnızca tek temiz satır
    const kwRep = STATE.keywordReports[block.block_id];
    if (kwRep && Array.isArray(kwRep.keywords) && kwRep.keywords.length) {
      const kwRow = el("div", { className: "kw-line" }, [el("span", { textContent: "Kilitli:" })]);
      for (const k of kwRep.keywords) {
        kwRow.appendChild(el("span", {
          className: k.count > 0 ? "kw-ok" : "kw-miss",
          textContent: (k.count > 0 ? "✓ " : "✗ ") + k.keyword + " (" + k.count + "x)",
        }));
      }
      host.appendChild(kwRow);
    }

    // Bekleyen Rephrase önerileri varsa yalnızca o zaman görünür
    const pendingRp = (STATE.session.rephrase_candidates || []).filter(function (r) {
      return r.block_id === block.block_id && r.status === "pending";
    });
    if (pendingRp.length) {
      const sec = el("section", { className: "below-section" }, [
        el("div", { className: "section-head" }, [el("span", { textContent: "Rephrase Önerileri (" + pendingRp.length + ")" })]),
      ]);
      for (const cand of pendingRp) {
        const sMeta = STATE.rephraseStyles[cand.style] || { label_tr: cand.style };
        sec.appendChild(el("div", { className: "rp-card" }, [
          el("div", { className: "rp-text", textContent: cand.proposed_text }),
          el("div", { className: "rp-foot" }, [
            el("span", { textContent: sMeta.label_tr + (cand.rationale ? " · " + cand.rationale : "") }),
            el("div", { className: "note-actions" }, [
              el("button", { type: "button", className: "btn primary sm", textContent: "Uygula", onClick: function () { applyRephrase(cand, "accepted"); } }),
              el("button", { type: "button", className: "btn sm", textContent: "×", onClick: function () { applyRephrase(cand, "rejected"); } }),
            ]),
          ]),
        ]));
      }
      host.appendChild(sec);
    }

    // Satır içi yorumlar (yalnızca yorum varsa görünür)
    const allComments = (STATE.session.comments || []).filter(function (c) { return c.block_id === block.block_id; });
    const openComments = allComments.filter(function (c) { return c.status === "open"; });
    const resolvedComments = allComments.filter(function (c) { return c.status !== "open"; });
    const visibleComments = STATE.showResolved ? allComments : openComments;

    if (allComments.length) {
      const cSec = el("section", { className: "below-section" }, [
        el("div", { className: "section-head" }, [
          el("span", { textContent: "Yorumlar (" + openComments.length + " açık)" }),
          resolvedComments.length
            ? el("button", {
                type: "button",
                className: "btn sm",
                textContent: STATE.showResolved ? "Çözülenleri gizle" : ("Çözülenler (" + resolvedComments.length + ")"),
                onClick: function () { STATE.showResolved = !STATE.showResolved; renderPage(); },
              })
            : null,
        ]),
      ]);
      for (const c of visibleComments) {
        const tag = STATE.commentActions[c.action] || c.action;
        cSec.appendChild(el("div", { className: "note-row" + (c.status !== "open" ? " resolved" : "") }, [
          el("div", { className: "note-main" }, [
            c.selected_text ? el("div", { className: "note-quote", textContent: "\"" + c.selected_text + "\"" }) : null,
            el("div", null, [
              el("span", { className: "note-tag", textContent: tag + (c.target_style ? " · " + c.target_style : "") }),
              document.createTextNode(c.instruction),
            ]),
          ]),
          el("div", { className: "note-actions" }, [
            el("button", {
              type: "button",
              className: "btn sm",
              title: c.status === "open" ? "Çözüldü işaretle" : "Yeniden aç",
              textContent: c.status === "open" ? "✓" : "↺",
              onClick: function () { updateComment(c, c.status === "open" ? "resolved" : "open", false); },
            }),
            el("button", {
              type: "button",
              className: "btn sm",
              title: "Sil",
              textContent: "×",
              onClick: function () { updateComment(c, "dismissed", true); },
            }),
          ]),
        ]));
      }
      host.appendChild(cSec);
    } else if (!STATE.diffMode) {
      host.appendChild(el("div", {
        className: "quiet-hint",
        textContent: "Metinden herhangi bir cümleyi fareyle seç: Düzelt, Rephrase, Kısalt veya Ton notu bırak.",
      }));
    }
  }

  function positionFloat(node, rect, preferAbove) {
    const pad = 12;
    const nw = node.offsetWidth || 320;
    const nh = node.offsetHeight || 48;
    let left = rect.left + (rect.width / 2) - (nw / 2);
    left = Math.max(pad, Math.min(window.innerWidth - nw - pad, left));
    let top = preferAbove ? (rect.top - nh - 10) : (rect.bottom + 8);
    if (top < 62) top = rect.bottom + 8;
    if (top + nh > window.innerHeight - pad) top = Math.max(62, rect.top - nh - 10);
    node.style.left = Math.round(left) + "px";
    node.style.top = Math.round(top) + "px";
  }

  function renderFloating() {
    const slot = document.getElementById("float-slot");
    if (!slot) return;
    slot.replaceChildren();
    const block = activeBlock();
    if (!block) return;

    // 1. Seçim üstü yüzer BubbleMenu
    if (STATE.selection) {
      const sel = STATE.selection;
      const pills = el("div", { className: "bubble-pills" });
      const items = [
        ["duzelt", "Düzelt"],
        ["rephrase", "Rephrase"],
        ["kisalt", "Kısalt"],
        ["ton_degistir", "Ton"],
      ];
      items.forEach(function (pair, idx) {
        if (idx > 0) pills.appendChild(el("span", { className: "bubble-sep" }));
        pills.appendChild(el("button", {
          type: "button",
          className: "bubble-btn" + (STATE.bubbleAction === pair[0] ? " active" : ""),
          textContent: pair[1],
          onClick: function () {
            STATE.bubbleAction = pair[0];
            renderFloating();
          },
        }));
      });

      const children = [pills];
      if (STATE.bubbleAction) {
        const input = el("input", {
          className: "bubble-input",
          type: "text",
          placeholder: STATE.bubbleAction === "rephrase"
            ? "Örn: Daha akıcı 3 alternatif öner (Enter)"
            : (STATE.bubbleAction === "kisalt" ? "Örn: Tek kısa cümleye indir (Enter)" : "Nasıl düzeltilsin? (Enter)"),
        });
        const doSave = function () {
          const val = input.value.trim();
          const styleLbl = STATE.rephraseStyles[STATE.bubbleStyle]?.label_tr || STATE.bubbleStyle;
          const fallback = STATE.bubbleAction === "rephrase"
            ? (styleLbl + " stilinde 3 alternatif öner.")
            : (STATE.bubbleAction === "kisalt" ? "Bu kısmı kısalt ve sadeleştir." : (STATE.bubbleAction === "ton_degistir" ? ("Tonu " + styleLbl + " yap.") : ""));
          const finalInstr = val || fallback;
          if (!finalInstr) {
            toast("Kısa bir not yaz.", true);
            return;
          }
          const st = (STATE.bubbleAction === "rephrase" || STATE.bubbleAction === "ton_degistir") ? STATE.bubbleStyle : "";
          submitComment(block.block_id, sel.start, sel.end, sel.text, finalInstr, STATE.bubbleAction, st);
        };
        input.addEventListener("keydown", function (ev) {
          if (ev.key === "Enter") { ev.preventDefault(); doSave(); }
          if (ev.key === "Escape") closeFloating();
        });

        const formChildren = [];
        if (STATE.bubbleAction === "rephrase" || STATE.bubbleAction === "ton_degistir") {
          const sRow = el("div", { className: "bubble-style-row" });
          for (const [sk, so] of Object.entries(STATE.rephraseStyles)) {
            sRow.appendChild(el("button", {
              type: "button",
              className: "bubble-chip" + (STATE.bubbleStyle === sk ? " active" : ""),
              textContent: so.label_tr,
              onClick: function () { STATE.bubbleStyle = sk; renderFloating(); },
            }));
          }
          formChildren.push(sRow);
        }
        formChildren.push(el("div", { className: "bubble-input-row" }, [
          input,
          el("button", { type: "button", className: "bubble-btn active", textContent: "Ekle", onClick: doSave }),
        ]));
        children.push(el("div", { className: "bubble-form" }, formChildren));
        window.setTimeout(function () { input.focus(); }, 0);
      }

      const bubble = el("div", { className: "bubble-menu" }, children);
      slot.appendChild(bubble);
      positionFloat(bubble, sel.rect, true);
      return;
    }

    // 2. Tekil slop/TDK çizgisine tıklandığında mini popover
    if (STATE.activeIssuePop) {
      const iss = STATE.activeIssuePop.issue;
      const pop = el("div", { className: "issue-popover" }, [
        el("div", { className: "pop-head" }, [
          el("span", { className: "pop-tag" + (iss.severity !== "error" ? " warn" : ""), textContent: iss.code }),
          el("button", { type: "button", className: "btn sm", textContent: "×", onClick: closeFloating }),
        ]),
        el("div", { textContent: iss.message }),
        el("div", { className: "pop-fix", textContent: "Öneri: " + iss.suggestion }),
        el("div", { className: "note-actions" }, [
          el("button", {
            type: "button",
            className: "btn outline sm",
            textContent: "+ Yorum Olarak Ekle",
            onClick: function () {
              const txt = (block.current_text || "").slice(iss.start, iss.end);
              submitComment(block.block_id, iss.start, iss.end, txt, iss.suggestion, "duzelt", "");
            },
          }),
        ]),
      ]);
      slot.appendChild(pop);
      positionFloat(pop, STATE.activeIssuePop.rect, false);
    }
  }

  function closeModal() {
    const m = document.getElementById("modal-slot");
    if (m) m.replaceChildren();
  }

  function openCopyModal(md) {
    const slot = document.getElementById("modal-slot");
    if (!slot) return;
    slot.replaceChildren();
    const ta = el("textarea", { className: "textarea-clean", rows: "12", readonly: "readonly", value: md });
    slot.appendChild(el("div", { className: "modal-backdrop", onClick: function (e) { if (e.target === e.currentTarget) closeModal(); } }, [
      el("div", { className: "modal-box" }, [
        el("div", { className: "modal-head" }, [
          el("h2", { className: "modal-title", textContent: "Ajan İçin Geri Bildirim Paketi" }),
          el("button", { type: "button", className: "btn sm", textContent: "×", onClick: closeModal }),
        ]),
        ta,
        el("div", { className: "edit-actions" }, [
          el("button", { type: "button", className: "btn", textContent: "Kapat", onClick: closeModal }),
          el("button", {
            type: "button",
            className: "btn primary",
            textContent: "Kopyala",
            onClick: async function () {
              try { await navigator.clipboard.writeText(md); toast("Kopyalandı."); closeModal(); }
              catch (_e) { ta.select(); toast("Ctrl+C ile kopyalayabilirsin."); }
            },
          }),
        ]),
      ]),
    ]));
  }

  function openAddModal() {
    const slot = document.getElementById("modal-slot");
    if (!slot) return;
    slot.replaceChildren();
    const labelInp = el("input", { className: "input-clean", type: "text", placeholder: "Başlık (örn: Blog Girişi)" });
    const ctxSel = el("select", { className: "select-clean" });
    for (const [k, c] of Object.entries(STATE.contexts)) {
      ctxSel.appendChild(el("option", { value: k, textContent: c.label_tr }));
    }
    const kwInp = el("input", { className: "input-clean", type: "text", placeholder: "Kilitli anahtar kelimeler (opsiyonel)" });
    const textInp = el("textarea", { className: "textarea-clean", rows: "6", placeholder: "Türkçe metni yapıştır..." });

    slot.appendChild(el("div", { className: "modal-backdrop", onClick: function (e) { if (e.target === e.currentTarget) closeModal(); } }, [
      el("div", { className: "modal-box" }, [
        el("div", { className: "modal-head" }, [
          el("h2", { className: "modal-title", textContent: "Yeni Metin Ekle" }),
          el("button", { type: "button", className: "btn sm", textContent: "×", onClick: closeModal }),
        ]),
        labelInp,
        ctxSel,
        kwInp,
        textInp,
        el("div", { className: "edit-actions" }, [
          el("button", { type: "button", className: "btn", textContent: "Vazgeç", onClick: closeModal }),
          el("button", {
            type: "button",
            className: "btn primary",
            textContent: "Ekle",
            onClick: async function () {
              const txt = textInp.value.trim();
              if (!txt) { toast("Metin boş olamaz.", true); return; }
              const locked = kwInp.value.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
              const lbl = labelInp.value.trim() || ("Metin " + ((STATE.session.blocks || []).length + 1));
              if (STATE.liveMode) {
                try {
                  const data = await apiPost("/api/block/add", {
                    label: lbl, text: txt, context: ctxSel.value, tone: "oto", locked_terms: locked,
                  });
                  syncPayload(data);
                  STATE.activeBlockId = data.block_id;
                  closeModal();
                  render();
                  toast("Metin eklendi.");
                } catch (e) { toast(e.message, true); }
                return;
              }
              const nid = "blok-" + Math.random().toString(16).slice(2, 8);
              STATE.session.blocks.push({
                block_id: nid, label: lbl, context: ctxSel.value, tone: "oto",
                original_text: txt, current_text: txt, locked_terms: locked, revisions: [],
              });
              STATE.activeBlockId = nid;
              closeModal();
              render();
              toast("Metin eklendi.");
            },
          }),
        ]),
      ]),
    ]));
    textInp.focus();
  }

  document.addEventListener("mousedown", function (ev) {
    const slot = document.getElementById("float-slot");
    if (slot && !slot.contains(ev.target)) {
      if (STATE.activeIssuePop || (STATE.selection && !ev.target.closest("#paper-canvas"))) {
        closeFloating();
      }
    }
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") { closeFloating(); closeModal(); }
  });

  function render() {
    renderTopbar();
    renderPage();
    renderFloating();
  }

  render();
})();
"""


def render_studio_html(
    session_payload: dict[str, Any],
    live_mode: bool = False,
    csrf_token: str = "",
) -> tuple[str, str]:
    """Katı CSP'li, nonce korumalı, sıfır CDN ve sıfır innerHTML minimalist HTML inceleme sayfası üretir."""
    nonce = secrets.token_urlsafe(16)
    connect_src = "'self'" if live_mode else "'none'"
    csp = (
        f"default-src 'none'; "
        f"script-src 'nonce-{nonce}'; "
        f"style-src 'nonce-{nonce}'; "
        f"img-src 'self' data:; "
        f"connect-src {connect_src}; "
        f"base-uri 'none'; "
        f"form-action 'none';"
    )
    csp_header = csp + " frame-ancestors 'none';"

    boot = dict(session_payload)
    boot["live_mode"] = bool(live_mode)
    boot["csrf_token"] = csrf_token if live_mode else ""

    title = html.escape(str(boot.get("session", {}).get("title") or "Türkçe AI Slop Temizleyici"))
    safe_json = _safe_json_for_script_tag(boot)

    doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{html.escape(csp, quote=True)}">
  <title>{title}</title>
  <style nonce="{nonce}">
{_STUDIO_CSS}
  </style>
</head>
<body>
  <header id="topbar" class="topbar"></header>
  <main id="page-wrap" class="page-wrap"></main>
  <div id="float-slot"></div>
  <div id="modal-slot"></div>
  <div id="toast-stack" class="toast-stack" aria-live="polite"></div>
  <script id="studio-bootstrap" type="application/json" nonce="{nonce}">{safe_json}</script>
  <script nonce="{nonce}">
{_STUDIO_JS}
  </script>
</body>
</html>
"""
    return doc, csp_header


def export_static_studio_html(
    session_payload: dict[str, Any],
    output_path: Path,
) -> Path:
    """Sunucu olmadan doğrudan tarayıcıda açılabilen statik review.html dosyasını atomik yazar."""
    html_text, _ = render_studio_html(session_payload, live_mode=False, csrf_token="")
    atomic_write_text(output_path, html_text)
    return output_path
