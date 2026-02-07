"""Tests for upload API (Lean and LaTeX)."""

import io

import pytest
from fastapi.testclient import TestClient

from frontier_conjecture.main import app

client = TestClient(app)


def test_upload_lean_success() -> None:
    """POST /api/upload/lean with a .lean file returns content and metadata."""
    content = b"theorem foo : True := trivial"
    r = client.post(
        "/api/upload/lean",
        files={"file": ("Example.lean", io.BytesIO(content), "text/plain")},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["filename"] == "Example.lean"
    assert data["content"] == "theorem foo : True := trivial"
    assert data["size"] == len(content)


def test_upload_lean_rejects_non_lean() -> None:
    """POST /api/upload/lean with wrong extension returns 400."""
    r = client.post(
        "/api/upload/lean",
        files={"file": ("doc.tex", io.BytesIO(b"hello"), "text/plain")},
    )
    assert r.status_code == 400
    assert "Expected" in r.json()["detail"]


def test_upload_latex_with_stub() -> None:
    """POST /api/upload/latex with provider=stub returns lean_code (stub output)."""
    r = client.post(
        "/api/upload/latex",
        files={"file": ("doc.tex", io.BytesIO(b"\\begin{document} $1+1=2$ \\end{document}"), "text/plain")},
        data={"provider": "stub"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["filename"] == "doc.tex"
    assert data["provider"] == "stub"
    assert "lean_code" in data
    assert "content" in data


def test_upload_latex_unknown_provider() -> None:
    """POST /api/upload/latex with unknown provider returns 400."""
    r = client.post(
        "/api/upload/latex",
        files={"file": ("doc.tex", io.BytesIO(b"x"), "text/plain")},
        data={"provider": "unknown"},
    )
    assert r.status_code == 400
    assert "Unknown provider" in r.json()["detail"]


def test_upload_providers_list() -> None:
    """GET /api/upload/providers returns list of LLM providers."""
    r = client.get("/api/upload/providers")
    assert r.status_code == 200
    data = r.json()
    assert "providers" in data
    ids = [p["id"] for p in data["providers"]]
    assert "openai" in ids
    assert "anthropic" in ids
    assert "google" in ids
    assert "stub" in ids
