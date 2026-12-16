"""Wallpaper vault — encrypted product payload for the end-image carrier.

Product thesis (v0.13): the **wallpaper PNG** is the deliverable. Corpus methods
still forge geometry; intent, method provenance, digests, and packet surfaces
are sealed into the image (AES-GCM + LSB), not left as the public handoff.

Public header (SF12) keeps intent_digest + sigil_root for verify without
disclosing intent. Private vault needs passphrase.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sigil_forge.crypto_payload import open_intent, seal_intent
from sigil_forge.paths import file_digest
from sigil_forge.safe_io import MAX_PNG_FILE_BYTES, read_regular

# Re-export the original vault codec API for hosts and older clients.
from sigil_forge.stego_envelope import (
    MAX_PAYLOAD_BYTES,
    SF12_FLAG_DIGEST as SF12_FLAG_DIGEST,
    SF12_FLAG_ROOT as SF12_FLAG_ROOT,
    SF12_FLAG_VAULT as SF12_FLAG_VAULT,
    SF12_HEADER_LEN as SF12_HEADER_LEN,
    SF12_MAGIC as SF12_MAGIC,
    SF12_MAX_SEALED_JSON as SF12_MAX_SEALED_JSON,
    SF12_VERSION as SF12_VERSION,
    extract_png_payload,
    pack_sf12 as pack_sf12,
    probe_png_public as probe_png_public,
    unpack_sf12 as unpack_sf12,
)
from sigil_forge.stego_png import embed_lsb_rgb, read_rgb_png


def build_vault_document(
    *,
    packet: dict[str, Any],
    intent: str | None = None,
    wallpaper_spec: dict[str, Any] | None = None,
    wallpaper_spec_digest: str | None = None,
    skill_version: str | None = None,
) -> dict[str, Any]:
    """Assemble private vault JSON (to be sealed). No secrets beyond intent/nonce."""
    # Prefer explicit intent; else packet fields when present (may be omitted if sealed)
    raw_intent = intent
    if not raw_intent:
        raw_intent = packet.get("normalized_intent") or packet.get("intent")
    normalized = packet.get("normalized_intent")
    if not normalized and raw_intent:
        from sigil_forge.normalize import normalize_intent

        normalized = normalize_intent(str(raw_intent))

    pub_commit = packet.get("intent_commitment")
    if isinstance(pub_commit, dict):
        commit_public = {
            "scheme": pub_commit.get("scheme"),
            "value": pub_commit.get("value") or pub_commit.get("commitment"),
            "domain": pub_commit.get("domain"),
        }
    else:
        commit_public = None

    # Compact packet: drop bulky paths that are run-local
    packet_pub = {
        k: packet.get(k)
        for k in (
            "schema_version",
            "mode",
            "intent_digest",
            "intent_commitment",
            "intent_commitment_zk",
            "sigil_root",
            "compatibility",
            "methods",
            "channels",
            "ontology",
            "crypto",
            "framing_notes",
            "proof",
            "verify",
        )
        if k in packet
    }

    vault: dict[str, Any] = {
        "schema": "sigil-forge-wallpaper-vault/1",
        "product": "wallpaper",
        "skill_version": skill_version,
        "intent": raw_intent,
        "normalized_intent": normalized,
        "intent_digest": packet.get("intent_digest"),
        "intent_commitment": commit_public,
        "intent_commitment_zk": packet.get("intent_commitment_zk"),
        "sigil_root": packet.get("sigil_root"),
        "methods": packet.get("methods"),
        "channels": packet.get("channels"),
        "ontology": packet.get("ontology"),
        "forge_packet": packet_pub,
        "wallpaper_spec_digest": wallpaper_spec_digest,
    }
    if wallpaper_spec is not None:
        # Presentation only — no need for full artifact paths in vault
        vault["wallpaper"] = {
            "surface": (wallpaper_spec.get("canvas") or {}).get("surface")
            or (wallpaper_spec.get("presentation") or {}).get("surface"),
            "mode": (wallpaper_spec.get("presentation") or {}).get("mode"),
            "symbolic_theme": (wallpaper_spec.get("presentation") or {}).get(
                "symbolic_theme"
            ),
            "schema_version": wallpaper_spec.get("schema_version"),
        }
    # Drop nulls for compactness
    return {k: v for k, v in vault.items() if v is not None}


def seal_vault(
    vault: dict[str, Any],
    passphrase: str,
    *,
    kdf: str | None = "auto",
) -> dict[str, Any]:
    """AES-GCM seal vault JSON (reuses crypto_payload path)."""
    pt = json.dumps(vault, sort_keys=True, separators=(",", ":"))
    return seal_intent(pt, passphrase, kdf=kdf)


def open_vault_blob(sealed: dict[str, Any], passphrase: str) -> dict[str, Any]:
    pt = open_intent(sealed, passphrase)
    data = json.loads(pt)
    if not isinstance(data, dict):
        raise ValueError("vault plaintext is not an object")
    return data


def extract_payload_from_png(
    png_path: Path | str, *, max_bytes: int = MAX_PAYLOAD_BYTES
) -> bytes:
    """Load a bounded regular file and recover its complete framed payload."""
    data = read_regular(png_path, MAX_PNG_FILE_BYTES)
    return extract_png_payload(data, max_bytes=max_bytes)


def embed_vault_png(
    png_path: Path | str,
    *,
    intent_digest: str,
    sigil_root: str | None,
    sealed_blob: dict[str, Any],
) -> str:
    """Rewrite PNG with SF12 vault LSB payload; return new file sha256 hex."""
    path = Path(png_path)
    payload = pack_sf12(
        intent_digest=intent_digest,
        sigil_root=sigil_root,
        sealed_blob=sealed_blob,
    )
    w, h, rgb = read_rgb_png(read_regular(path, MAX_PNG_FILE_BYTES))
    out = embed_lsb_rgb(w, h, rgb, payload)
    path.write_bytes(out)
    return file_digest(str(path))


def open_wallpaper_vault(
    png_path: Path | str,
    passphrase: str,
) -> dict[str, Any]:
    """Extract SF12 and decrypt vault; returns vault + public header fields."""
    raw = extract_payload_from_png(png_path)
    env = unpack_sf12(raw)
    vault = open_vault_blob(env["sealed_blob"], passphrase)
    return {
        "ok": True,
        "format": "SF12",
        "intent_digest": env.get("intent_digest"),
        "sigil_root": env.get("sigil_root"),
        "vault": vault,
        # Convenience mirrors
        "intent": vault.get("intent"),
        "normalized_intent": vault.get("normalized_intent"),
    }


def png_capacity_bytes(png_path: Path | str) -> int:
    w, h, rgb = read_rgb_png(read_regular(png_path, MAX_PNG_FILE_BYTES))
    return len(rgb) // 8  # 1 bit per sample
