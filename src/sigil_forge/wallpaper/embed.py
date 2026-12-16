"""Wallpaper stego binding — digest and sealed vault (product carrier)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sigil_forge.paths import file_digest
from sigil_forge.stego_png import DIGEST_LEN, pack_payload
from sigil_forge.stego_png import embed_lsb_rgb, read_rgb_png
from sigil_forge.wallpaper.seed import wallpaper_payload


def embed_binding(
    png_path: Path,
    *,
    intent_digest: str,
    wallpaper_spec_digest: str,
    source_glyph_digest: str,
    mode: str = "intent_digest",
    sigil_root: str | None = None,
    sealed_blob: dict[str, Any] | None = None,
) -> str | None:
    """LSB-embed binding into wallpaper PNG.

    mode:
      - none: no-op
      - intent_digest: SF1 digest-only
      - channel_digest: wallpaper_payload digest
      - sf11: digest + sigil_root (public)
      - vault: SF12 public digests + AES-GCM sealed vault (product default)

    Returns new sha256 of file or None if skipped.
    """
    if mode in (None, "none", ""):
        return None
    mode = (mode or "intent_digest").strip().lower()

    try:
        if mode == "vault":
            # The vault already performs a bounded read. Preserve the file-object
            # contract without decoding the entire image twice.
            if not sealed_blob or not callable(getattr(png_path, "read_bytes", None)):
                return None
            from sigil_forge.wallpaper.vault import embed_vault_png

            return embed_vault_png(
                png_path,
                intent_digest=intent_digest,
                sigil_root=sigil_root,
                sealed_blob=sealed_blob,
            )

        w, h, rgb = read_rgb_png(png_path.read_bytes())
        if mode == "sf11" and sigil_root:
            from sigil_forge.stego_envelope import pack_sf11

            payload = pack_sf11(
                intent_digest=intent_digest, sigil_root=sigil_root
            )
        elif mode == "channel_digest":
            digest_hex = wallpaper_payload(
                intent_digest=intent_digest,
                wallpaper_spec_digest=wallpaper_spec_digest,
                source_glyph_digest=source_glyph_digest,
            )
            raw = bytes.fromhex(digest_hex)
            if len(raw) != DIGEST_LEN:
                return None
            payload = pack_payload(raw)
        else:
            # intent_digest / default public
            raw = bytes.fromhex(intent_digest.strip().lower())
            if len(raw) != DIGEST_LEN:
                return None
            payload = pack_payload(raw)

        out = embed_lsb_rgb(w, h, rgb, payload)
        png_path.write_bytes(out)
        return file_digest(str(png_path))
    except Exception:
        return None
