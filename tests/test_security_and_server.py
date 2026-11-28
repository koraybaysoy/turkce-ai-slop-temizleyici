"""Güvenlik testleri: path traversal, 127.0.0.1 zorunluluğu, CSRF doğrulaması ve izinli HTTP metotları."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from turkce_slop.server import create_studio_server
from turkce_slop.session import SessionStore
from turkce_slop.utils import safe_join


def test_safe_join_blocks_traversal_and_absolute_paths(tmp_path: Path) -> None:
    ok = safe_join(tmp_path, "oturum-1", "session.json")
    assert str(ok).startswith(str(tmp_path.resolve()))

    with pytest.raises(ValueError):
        safe_join(tmp_path, "..", "outside.txt")

    with pytest.raises(ValueError):
        safe_join(tmp_path, "a", "..", "..", "etc", "passwd")

    with pytest.raises(ValueError):
        safe_join(tmp_path, str(tmp_path.resolve()))


def test_server_rejects_non_loopback_bind(tmp_path: Path) -> None:
    store = SessionStore(tmp_path)
    session = store.create_session(title="Loopback Test", blocks=[{"label": "B1", "text": "Merhaba dünya."}])
    with pytest.raises(ValueError):
        create_studio_server(store, session.session_id, host="0.0.0.0", port=0)


def test_live_server_csrf_security_headers_and_api_roundtrip(tmp_path: Path) -> None:
    store = SessionStore(tmp_path)
    session = store.create_session(
        title="Canlı Sunucu Testi",
        blocks=[{"label": "Blog", "context": "blog", "text": "Herşey yolunda yada öyle görünüyor — ama değil."}],
    )
    server = create_studio_server(store, session.session_id, host="127.0.0.1", port=0)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        # 1. GET / -> güvenlik başlıkları ve strict CSP kontrolü
        with urllib.request.urlopen(f"{base_url}/") as resp:
            assert resp.status == 200
            assert resp.headers.get("X-Content-Type-Options") == "nosniff"
            assert resp.headers.get("X-Frame-Options") == "DENY"
            assert resp.headers.get("Cache-Control") == "no-store"
            csp = resp.headers.get("Content-Security-Policy", "")
            assert "default-src 'none'" in csp
            assert "frame-ancestors 'none'" in csp
            assert "unsafe-inline" not in csp

        # 2. POST eksik CSRF token ile 403 dönmeli
        req_no_csrf = urllib.request.Request(
            f"{base_url}/api/comment/add",
            data=json.dumps({"block_id": session.blocks[0].block_id, "instruction": "test"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req_no_csrf)
        assert exc_info.value.code == 403

        # 3. Yasaklı HTTP metodu (PUT) 405 dönmeli
        req_put = urllib.request.Request(f"{base_url}/api/session", data=b"{}", method="PUT")
        with pytest.raises(urllib.error.HTTPError) as put_exc:
            urllib.request.urlopen(req_put)
        assert put_exc.value.code == 405

        # 4. Geçerli CSRF token ile canlı yorum ekleme + quick-clean
        bid = session.blocks[0].block_id
        req_ok = urllib.request.Request(
            f"{base_url}/api/comment/add",
            data=json.dumps({
                "block_id": bid,
                "start": 0,
                "end": 6,
                "selected_text": "Herşey",
                "instruction": "TDK'ye göre ayır",
                "action": "duzelt",
            }).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "X-CSRF-Token": server.csrf_token,
                "Origin": base_url,
            },
            method="POST",
        )
        with urllib.request.urlopen(req_ok) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert len(data["session"]["comments"]) == 1

        req_clean = urllib.request.Request(
            f"{base_url}/api/block/quick-clean",
            data=json.dumps({"block_id": bid}).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "X-CSRF-Token": server.csrf_token,
                "Origin": base_url,
            },
            method="POST",
        )
        with urllib.request.urlopen(req_clean) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["result"]["changed"] is True
            assert "Her şey" in data["session"]["blocks"][0]["current_text"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
