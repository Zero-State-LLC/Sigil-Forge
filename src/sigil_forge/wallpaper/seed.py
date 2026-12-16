"""Deterministic wallpaper generation seeds from forge + presentation config."""

from __future__ import annotations

import hashlib

from sigil_forge.paths import file_digest


def wallpaper_seed(
    *,
    intent_digest: str,
    surface: str,
    mode: str,
    symbolic_theme: str,
    schema_version: str = "1.0.0",
) -> int:
    """Derive a stable integer seed (64-bit) for background generation."""
    payload = (
        f"{intent_digest}|{surface}|{mode}|{symbolic_theme}|{schema_version}"
    ).encode("utf-8")
    hex16 = hashlib.sha256(payload).hexdigest()[:16]
    return int(hex16, 16)


def file_sha256(path_or_bytes: str | bytes) -> str:
    """Preserve the seed API where bytes mean content and a string means a path."""
    if isinstance(path_or_bytes, bytes):
        return hashlib.sha256(path_or_bytes).hexdigest()
    return file_digest(path_or_bytes)


def wallpaper_payload(
    *,
    intent_digest: str,
    wallpaper_spec_digest: str,
    source_glyph_digest: str,
) -> str:
    """Digest binding for optional wallpaper stego (not plaintext intent)."""
    raw = f"{intent_digest}{wallpaper_spec_digest}{source_glyph_digest}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
