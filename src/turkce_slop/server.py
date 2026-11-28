"""Sadece 127.0.0.1 üzerinde çalışan, CSRF ve katı CSP korumalı yerel HITL HTML Stüdyo sunucusu."""

from __future__ import annotations

import hmac
import json
import secrets
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from .analyzer import analyze_text
from .keywords import optimize_keywords, research_keywords
from .config import (
    DEFAULT_STUDIO_HOST,
    DEFAULT_STUDIO_PORT,
    MAX_REQUEST_BODY_BYTES,
    SAFE_LOOPBACK_HOSTS,
)
from .session import SessionStore
from .studio_html import export_static_studio_html, render_studio_html


class StudioHTTPServer(ThreadingHTTPServer):
    """Oturum deposu ve kriptografik CSRF token taşıyan güvenli yerel HTTP sunucusu."""

    allow_reuse_address = True

    def __init__(
        self,
        host: str,
        port: int,
        store: SessionStore,
        session_id: str,
    ) -> None:
        if host not in SAFE_LOOPBACK_HOSTS:
            raise ValueError(
                f"Güvenlik kuralı: Yerel stüdyo sunucusu yalnızca loopback ({sorted(SAFE_LOOPBACK_HOSTS)}) dinleyebilir, verilen: {host!r}"
            )
        self.store = store
        self.session_id = session_id
        self.csrf_token = secrets.token_urlsafe(32)
        super().__init__((host, port), StudioRequestHandler)


class StudioRequestHandler(BaseHTTPRequestHandler):
    """Yalnızca GET ve POST kabul eden, katı başlık ve CSRF korumalı istek işleyici."""

    server: StudioHTTPServer

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Günlüklere kullanıcı metni veya CSRF token yazma
        return

    def _send_security_headers(self, csp_header: str = "") -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Cache-Control", "no-store")
        if csp_header:
            self.send_header("Content-Security-Policy", csp_header)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._send_security_headers("default-src 'none'; frame-ancestors 'none';")
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, html_text: str, csp_header: str) -> None:
        raw = html_text.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._send_security_headers(csp_header)
        self.end_headers()
        self.wfile.write(raw)

    def _validate_origin_and_csrf(self) -> bool:
        origin = self.headers.get("Origin", "")
        if origin:
            parsed = urlparse(origin)
            if parsed.hostname not in SAFE_LOOPBACK_HOSTS:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "İzin verilmeyen Origin."})
                return False
        token = self.headers.get("X-CSRF-Token", "")
        if not token or not hmac.compare_digest(token, self.server.csrf_token):
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Geçersiz veya eksik CSRF doğrulama anahtarı."})
            return False
        return True

    def _read_json_body(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Geçersiz Content-Length başlığı."})
            return None
        if length < 0 or length > MAX_REQUEST_BODY_BYTES:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "İstek gövdesi azami boyutu aşıyor."})
            return None
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Geçersiz JSON gövdesi."})
            return None
        if not isinstance(parsed, dict):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON nesnesi bekleniyor."})
            return None
        return parsed

    def _sync_static_html(self, payload: dict[str, Any]) -> None:
        html_path = self.server.store.session_html_path(self.server.session_id)
        export_static_studio_html(payload, html_path)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            session = self.server.store.load(self.server.session_id)
        except FileNotFoundError:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Oturum bulunamadı."})
            return

        if path in ("/", "/index.html"):
            payload = self.server.store.build_session_payload(session)
            html_text, csp_header = render_studio_html(
                payload,
                live_mode=True,
                csrf_token=self.server.csrf_token,
            )
            self._send_html(html_text, csp_header)
            return

        if path == "/api/session":
            payload = self.server.store.build_session_payload(session)
            self._send_json(HTTPStatus.OK, payload)
            return

        if path == "/api/feedback-export":
            brief = self.server.store.build_feedback_brief(session)
            self._send_json(HTTPStatus.OK, brief)
            return

        if path == "/healthz":
            self._send_json(HTTPStatus.OK, {"status": "ok", "session_id": self.server.session_id})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Uç nokta bulunamadı."})

    def do_POST(self) -> None:
        if not self._validate_origin_and_csrf():
            return
        body = self._read_json_body()
        if body is None:
            return

        path = urlparse(self.path).path
        try:
            if path == "/api/analyze":
                text = str(body.get("text", ""))
                res = analyze_text(
                    text,
                    context=str(body.get("context", "genel")),
                    tone=str(body.get("tone", "oto")),
                    locked_terms=list(body.get("locked_terms") or []),
                )
                self._send_json(HTTPStatus.OK, res.to_dict())
                return

            if path == "/api/keywords/research":
                kw_data = research_keywords(
                    topic=str(body.get("topic", "")),
                    context=str(body.get("context", "blog")),
                    limit=int(body.get("limit", 18)),
                    live=bool(body.get("live", True)),
                )
                self._send_json(HTTPStatus.OK, kw_data)
                return

            if path == "/api/keywords/optimize":
                opt_data = optimize_keywords(
                    text=str(body.get("text", "")),
                    primary_keyword=str(body.get("primary_keyword", "")),
                    secondary_keywords=list(body.get("secondary_keywords") or []),
                    locked_terms=list(body.get("locked_terms") or []),
                    context=str(body.get("context", "blog")),
                    tone=str(body.get("tone", "oto")),
                )
                self._send_json(HTTPStatus.OK, opt_data)
                return

            session = self.server.store.load(self.server.session_id)

            if path == "/api/block/add":
                block = self.server.store.add_block(
                    session,
                    label=str(body.get("label", "")),
                    text=str(body.get("text", "")),
                    context=str(body.get("context", "")),
                    tone=str(body.get("tone", "")),
                    locked_terms=list(body.get("locked_terms") or []),
                )
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                payload["block_id"] = block.block_id
                self._send_json(HTTPStatus.OK, payload)
                return

            if path == "/api/block/update":
                block_id = str(body.get("block_id", ""))
                for b in session.blocks:
                    if b.block_id == block_id and body.get("label"):
                        b.label = str(body["label"]).strip()[:120]
                rev = self.server.store.apply_revision(
                    session,
                    block_id=block_id,
                    new_text=str(body.get("text", "")),
                    author="user",
                    summary=str(body.get("summary", "Kullanıcı düzenlemesi")),
                    context=str(body["context"]) if "context" in body else None,
                    tone=str(body["tone"]) if "tone" in body else None,
                    locked_terms=list(body["locked_terms"]) if "locked_terms" in body else None,
                )
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                payload["revision"] = rev
                self._send_json(HTTPStatus.OK, payload)
                return

            if path == "/api/block/quick-clean":
                result = self.server.store.quick_clean_block(session, str(body.get("block_id", "")))
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                payload["result"] = result
                self._send_json(HTTPStatus.OK, payload)
                return

            if path == "/api/comment/add":
                comment = self.server.store.add_comment(
                    session,
                    block_id=str(body.get("block_id", "")),
                    start=int(body.get("start", 0)),
                    end=int(body.get("end", 0)),
                    selected_text=str(body.get("selected_text", "")),
                    instruction=str(body.get("instruction", "")),
                    action=str(body.get("action", "duzelt")),
                    target_style=str(body.get("target_style", "")),
                )
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                payload["comment"] = comment.to_dict()
                self._send_json(HTTPStatus.OK, payload)
                return

            if path == "/api/comment/status":
                ok = self.server.store.update_comment_status(
                    session,
                    comment_id=str(body.get("comment_id", "")),
                    status=str(body.get("status", "open")),
                    delete=bool(body.get("delete", False)),
                )
                if not ok:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Yorum bulunamadı."})
                    return
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                self._send_json(HTTPStatus.OK, payload)
                return

            if path == "/api/rephrase/apply":
                res = self.server.store.apply_rephrase_candidate(
                    session,
                    candidate_id=str(body.get("candidate_id", "")),
                    decision=str(body.get("decision", "accepted")),
                )
                payload = self.server.store.build_session_payload(session)
                self._sync_static_html(payload)
                payload["result"] = res
                self._send_json(HTTPStatus.OK, payload)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Uç nokta bulunamadı."})
        except (KeyError, FileNotFoundError) as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    # Allow-list only GET and POST; explicitly reject all other verbs
    def _reject_method(self) -> None:
        self._send_json(HTTPStatus.METHOD_NOT_ALLOWED, {"error": "Bu HTTP metodu desteklenmiyor."})

    def do_PUT(self) -> None:
        self._reject_method()

    def do_DELETE(self) -> None:
        self._reject_method()

    def do_PATCH(self) -> None:
        self._reject_method()

    def do_TRACE(self) -> None:
        self._reject_method()

    def do_OPTIONS(self) -> None:
        self._reject_method()


def create_studio_server(
    store: SessionStore,
    session_id: str,
    host: str = DEFAULT_STUDIO_HOST,
    port: int = DEFAULT_STUDIO_PORT,
) -> StudioHTTPServer:
    """Güvenli loopback HTTP stüdyo sunucusunu oluşturur."""
    return StudioHTTPServer(host=host, port=port, store=store, session_id=session_id)
