<div align="center">

# Turkish AI Slop Cleaner, SEO Keyword Optimizer & HITL Studio

**Modular multi-agent plugin for detecting and removing AI slop, English translationese, and TDK orthography/punctuation errors in Turkish texts; researching and optimizing Turkish SEO keywords; cleaning AI slop without losing a single keyword (`100% Keyword-Lock`); and iterating via an interactive HTML Human-in-the-Loop comment and rephrase studio.**

<p>
  <a href="README.md">Türkçe</a> ·
  <strong>English</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-22C55E" alt="MIT License">
  <img src="https://img.shields.io/badge/MCP-11%20Tools-8B5CF6" alt="MCP 11 Tools">
  <img src="https://img.shields.io/badge/TDK-12th%20Ed.%20Aligned-E11D48" alt="TDK 12th Edition Aligned">
  <img src="https://img.shields.io/badge/Skills-4%20Modular%20Skills-10B981" alt="4 Modular Skills">
  <img src="https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Copilot-0EA5E9" alt="Multi-Agent Compatible">
</p>

<br>

<p>
  <img src="assets/demo.gif" alt="Turkish AI Slop Cleaner live demo: selecting text to add inline comments via floating BubbleMenu, applying Rephrase variants in one click, and toggling inline diffs" width="100%">
</p>
<p><sub>Minimalist Lex / Redline / Notion-style local review editor (<code>127.0.0.1</code> live server or standalone static <code>review.html</code>, zero CDNs, strict nonce CSP, Light and Dark modes).</sub></p>

</div>

---

## Why This Exists

When LLMs draft or edit Turkish copy, they default to stiff templates: inflated openers (*"Günümüzün hızla değişen dijital dünyasında..."*), binary contrasts (*"sadece X değil, aynı zamanda Y"*), mid-sentence em dashes (`—`), English calques (*"günün sonunda"*, *"anlam ifade ediyor"*, *"benzersiz bir deneyim"*), mixed `sen`/`siz` pronouns, and awkward passive voice. Meanwhile, generic rewriters often drop or swap target SEO/ASO keywords when making prose sound natural.

Instead of relying on probabilistic "AI detectors," this plugin uses **evidence-backed linguistic rules** grounded in the Turkish Language Association (TDK) Spelling Guide (including 12th edition updates), Turkish UX writing principles, Turkish search intent modeling, and English + Turkish AI slop research (Simon Willison, Kobak et al., Wikipedia `WP:AISIGNS`). You can install just the AI slop cleaner, just the Turkish SEO keyword researcher/optimizer, the combined **Keyword-Safe AI Slop Cleaner (`100% Keyword-Lock`)**, or all 4 modular skills together.

## Modular Skill Options (Pick What You Need)

Works natively across **Antigravity, Claude Code, OpenAI Codex CLI, Cursor, GitHub Copilot, and Windsurf**:

| Skill Name | Purpose | Install Command (`skills.sh` / `npx skills`) |
| :--- | :--- | :--- |
| **`turkce-slop-temizleyici`** | Standalone Turkish AI slop cleaner, TDK spelling/punctuation linter, and zero-slop drafting | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-slop-temizleyici` |
| **`turkce-seo-keyword-arastirma`** | Turkish content keyword research (Google TR Suggest + Wikipedia TR + intent clusters), H1/H2/intro placement audit, and stuffing prevention | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-seo-keyword-arastirma` |
| **`turkce-keyword-guvenli-slop`** | **Keyword-Safe AI Slop Cleaner (`100% Keyword-Lock`)**: cleans AI slop & TDK errors while guaranteeing zero lost SEO/ASO keywords | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill turkce-keyword-guvenli-slop` |
| **`hitl-html-inceleme`** | Interactive HTML Studio for span-level comments, word diffs, and side-by-side rephrase loops | `npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici --skill hitl-html-inceleme` |

```bash
# Install all 4 skills at once
npx skills add https://github.com/koraybaysoy/turkce-ai-slop-temizleyici
```

### Claude Code Plugin & Global MCP
```text
/plugin install turkce-ai-slop-temizleyici --marketplace koraybaysoy/turkce-ai-slop-temizleyici
```

```bash
claude mcp add --scope user turkce-ai-slop-temizleyici \
  -e PYTHONPATH="/absolute/path/to/turkce-ai-slop-temizleyici/src" \
  -- "/absolute/path/to/turkce-ai-slop-temizleyici/.venv/bin/python" -m turkce_slop.mcp_server
```

## What It Does

- **Turkish AI Slop & Translationese Analyzer (`analyze`):** Detects 85+ Turkish AI clichés, English calques, negative parallelisms, Rule-of-Three adjective chains, passive voice inflation, pro-drop pronoun overuse, robotic transitions, and monotonous sentence length (low burstiness) with exact 1:1 Turkish `İ/i` and `I/ı` offsets.
- **Turkish Keyword Researcher & SEO Optimizer (`research-keywords`, `optimize-keywords`):** Discovers primary, secondary, and long-tail Turkish keywords grouped by search intent (`bilgilendirici`, `ticari`, `islemsel`, `baglamsal`) via allowlisted Google TR Suggest, Wikipedia TR OpenSearch, and deterministic Turkish intent templates (`--offline` supported). Audits H1, H2/H3, first-100-words placement, agglutinative stem/softening matches (`bütçe takibi` -> `bütçe takibini`), density, and keyword stuffing.
- **Keyword-Safe Anti-AI-Slop Verification (`verify-keywords`):** Compares before/after copy to verify `100%` locked-keyword retention, zero stuffing alerts, and naturalness score gain (`PASS` gate).
- **TDK 12th Edition Spelling, Punctuation & Safe Mechanical Cleaner (`clean`):** Validates Turkish clitics (`de/da`, `ki`, `mi`), apostrophes (`Türkçede`, `TDK'nin`, institution names), banned commas before `ve/veya/yahut/ya da`, banned mid-sentence em dashes (keeping dialogue dashes valid), and TDK 12th edition updates (`ünvan`, `çi börek`, `yeşil zeytin`, `kayyım`, `yakantop`).
- **Minimalist Paper Editor, Floating BubbleMenu & Rephrase UI (`studio` / `review.html`):** Zero multi-column dashboards or tab clutter. Just a calm centered paper sheet (Lex / Redline / Notion AI style): highlight any text to open a floating BubbleMenu (`Düzelt · Rephrase · Kısalt · Ton`), click any subtle underline for a compact suggestion popover, toggle inline word diffs with `Fark`, apply agent rephrase suggestions in one click, and copy/sync feedback back to your AI agent.

<p>
  <img src="assets/ui-preview.png" alt="UI / UX microcopy review example showing login error, double-negative modal check, 3 tone Rephrase cards, and inline comments" width="100%">
</p>
<p><sub>UI / UX microcopy review mode: blaming error &amp; double-negative detection, 3 tone-targeted Rephrase cards, and inline comments.</sub></p>

## Supported AI Coding Agents

| Tool | Config / Discovery Path | Status |
| :--- | :--- | :--- |
| **Antigravity** | `plugin.json` + `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Native |
| **Claude Code** | `.claude-plugin/` + `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Native |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Native |
| **Cursor** | `.cursor-plugin/` + `.cursor/rules/turkce-ai-slop.mdc` + `.mcp.json` | Native |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Native |
| **Claude Desktop / Any MCP Client** | `python -m turkce_slop.mcp_server` (11 stdio MCP tools) | Native |

## Quick Setup

Requires **Python 3.11+**.

```powershell
# Windows (PowerShell)
git clone https://github.com/koraybaysoy/turkce-ai-slop-temizleyici.git
cd turkce-ai-slop-temizleyici
.\setup.ps1
```

```bash
# macOS / Linux
git clone https://github.com/koraybaysoy/turkce-ai-slop-temizleyici.git
cd turkce-ai-slop-temizleyici
bash ./setup.sh
```

## CLI Usage

```bash
# Analyze Turkish copy for AI slop, translationese, and TDK compliance
./.venv/bin/python -m turkce_slop.cli analyze --context blog --tone sen --file draft.txt

# Research Turkish keywords & search intent clusters (pass --offline for zero network)
./.venv/bin/python -m turkce_slop.cli research-keywords "bütçe takibi uygulaması" --context pazarlama --limit 20

# Joint SEO keyword placement/density + AI slop audit
./.venv/bin/python -m turkce_slop.cli optimize-keywords --primary "bütçe takibi" --secondary "çevrim dışı,aylık harcama" --context pazarlama --file draft.txt --strict

# Verify 100% keyword preservation after AI slop cleanup
./.venv/bin/python -m turkce_slop.cli verify-keywords --before before.txt --after after.txt --keywords "bütçe takibi,çevrim dışı" --context pazarlama --strict

# Launch the interactive HTML HITL, SEO & Rephrase Studio with a 3-block demo
./.venv/bin/python -m turkce_slop.cli studio --demo --open
```

## MCP Tools (11 Tools)

Exposed via `python -m turkce_slop.mcp_server`:
- **Analysis & Cleaning:** `analyze_turkish_text`, `quick_clean_turkish_text`, `get_turkish_style_guide`
- **SEO & Keyword-Lock:** `research_turkish_keywords`, `optimize_turkish_keywords`, `verify_keyword_safe_cleanup`
- **HITL HTML Studio:** `create_review_session`, `read_session_feedback`, `apply_incremental_revision`, `propose_rephrase_variants`, `list_review_sessions`

## Research Documentation (`docs/`)

- [docs/turkce-dil-ve-noktalama-kurallari.md](docs/turkce-dil-ve-noktalama-kurallari.md): TDK orthography, 12th edition updates, clitics, apostrophes, and punctuation rules.
- [docs/yazim-stilleri-ve-baglamlar.md](docs/yazim-stilleri-ve-baglamlar.md): 7 Turkish context profiles, `sen`/`siz` tone discipline, and 6 rephrase modes.
- [docs/ai-slop-arastirma-en-tr.md](docs/ai-slop-arastirma-en-tr.md): English & Turkish AI slop literature, translationese patterns, and 5-step removal protocol.
- [docs/turkce-seo-keyword-rehberi.md](docs/turkce-seo-keyword-rehberi.md): Turkish search intent clusters, agglutinative keyword placement, stuffing thresholds, and 100% Keyword-Lock protocol.
- [docs/kaynakca.md](docs/kaynakca.md): References and sources.

## Security & Privacy

- **Local Processing & Allowlisted Suggestions:** Drafts stay locally under `slop_sessions/` (git-ignored). Live keyword suggestions query only allowlisted public HTTPS hosts (`suggestqueries.google.com`, `tr.wikipedia.org`) with a 6s timeout and 256 KiB cap (disable with `--offline`).
- **Loopback-Only Server + CSRF Protection:** Live Studio binds strictly to `127.0.0.1` / `localhost` (`0.0.0.0` rejected), enforces a cryptographic `X-CSRF-Token` and `Origin` check on every `POST`, caps request payloads at 2 MiB, and allows only `GET` and `POST`.
- **XSS-Safe Studio:** Strict nonce-based Content Security Policy (`default-src 'none'`, no `unsafe-inline`, no external CDNs) and pure `document.createElement` + `textContent` rendering (zero `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `alert`, `confirm`, or `prompt`).
- **Path & Prompt Injection Safety:** Session files use `safe_join()` and atomic `os.replace()` writes; agent rules treat all reviewed text and comments strictly as untrusted data.

## License

[MIT](LICENSE)
