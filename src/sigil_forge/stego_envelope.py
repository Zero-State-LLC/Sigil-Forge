"""Versioned stego envelopes: SF1, SF11, SF12 (wallpaper vault).

SF1 (v0.10 compat):
  magic SF1\\0 (4) + digest (32) [+ sealed optional]

SF11 (v0.12.1):
  magic SF11 (4) + version u8=1 + flags u8
  + intent_digest (32) + sigil_root (32) + crc32(u32 BE of body before crc)

SF12 (v0.13 wallpaper product):
  magic SF12 + ver + flags + digest32 + root32 + sealed_len + zlib(sealed AES blob) + crc
  Public digests only; full intent/methods in encrypted vault (passphrase).
"""

from __future__ import annotations

import json
import struct
import zlib
from typing import Any, Optional

from sigil_forge.stego_png import (
    DIGEST_LEN,
    MAGIC as SF1_MAGIC,
    SF1_BASE_LEN,
    extract_lsb,
    extract_lsb_rgb,
    inflate_bounded,
    pack_payload as pack_sf1,
    unpack_payload,
)

# SF11 and SF12 share a prefix, then use the next word for different purposes.
_PREFIX = struct.Struct(f">4sBB{DIGEST_LEN}s{DIGEST_LEN}s")
_U32 = struct.Struct(">I")
MAX_PAYLOAD_BYTES = 512_000

SF11_MAGIC = b"SF11"
SF11_VERSION = 1
# flags bit0: has_digest, bit1: has_root (both always set for v1)
SF11_FLAG_DIGEST = 1 << 0
SF11_FLAG_ROOT = 1 << 1
SF11_PAYLOAD_LEN = _PREFIX.size + _U32.size  # trailing CRC

SF12_MAGIC = b"SF12"
SF12_VERSION = 1
SF12_FLAG_DIGEST = 1 << 0
SF12_FLAG_ROOT = 1 << 1
SF12_FLAG_VAULT = 1 << 2
SF12_HEADER_LEN = _PREFIX.size + _U32.size  # compressed length, before data and CRC
SF12_MAX_SEALED_JSON = 8 * 1024 * 1024  # independent limit after inflation


def _hex_to_32(h: str, *, name: str | None = None) -> bytes:
    clean = (h or "").strip().lower()
    if len(clean) != 64 or any(c not in "0123456789abcdef" for c in clean):
        if name:
            raise ValueError(f"{name} must be 64 hex chars")
        raise ValueError(f"need 64 hex chars, got {h!r}")
    raw = bytes.fromhex(clean)
    if len(raw) != DIGEST_LEN:
        raise ValueError(f"{name or 'digest'} length mismatch")
    return raw


def _with_crc(body: bytes) -> bytes:
    return body + _U32.pack(zlib.crc32(body) & 0xFFFFFFFF)


def _check_crc(payload: bytes, size: int, name: str) -> None:
    body_end = size - _U32.size
    (actual,) = _U32.unpack(payload[body_end:size])
    if actual != (zlib.crc32(payload[:body_end]) & 0xFFFFFFFF):
        raise ValueError(f"{name} CRC mismatch")


def pack_sf11(*, intent_digest: str, sigil_root: str) -> bytes:
    """Pack SF11 envelope with intent_digest + sigil_root."""
    d = _hex_to_32(intent_digest)
    r = _hex_to_32(sigil_root)
    flags = SF11_FLAG_DIGEST | SF11_FLAG_ROOT
    return _with_crc(_PREFIX.pack(SF11_MAGIC, SF11_VERSION, flags, d, r))


def pack_sf12(
    *,
    intent_digest: str,
    sigil_root: str | None,
    sealed_blob: dict[str, Any],
) -> bytes:
    """Pack SF12: public digests + zlib(json sealed AES blob) + CRC."""
    d = _hex_to_32(intent_digest, name="intent_digest")
    if sigil_root:
        r = _hex_to_32(sigil_root, name="sigil_root")
        flags = SF12_FLAG_DIGEST | SF12_FLAG_ROOT | SF12_FLAG_VAULT
    else:
        r = b"\x00" * DIGEST_LEN
        flags = SF12_FLAG_DIGEST | SF12_FLAG_VAULT
    sealed_json = json.dumps(sealed_blob, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    sealed_z = zlib.compress(sealed_json, 9)
    prefix = _PREFIX.pack(SF12_MAGIC, SF12_VERSION, flags, d, r)
    return _with_crc(prefix + _U32.pack(len(sealed_z)) + sealed_z)


def _sf12_size(header: bytes) -> int:
    (sealed_len,) = _U32.unpack(header[_PREFIX.size:SF12_HEADER_LEN])
    return SF12_HEADER_LEN + sealed_len + _U32.size


def unpack_sf12(payload: bytes) -> dict[str, Any]:
    if len(payload) < SF12_HEADER_LEN + _U32.size:
        raise ValueError("SF12 payload too short")
    if payload[:4] != SF12_MAGIC:
        raise ValueError(f"not SF12 magic: {payload[:4]!r}")
    _, ver, flags, digest, root = _PREFIX.unpack_from(payload)
    if ver != SF12_VERSION:
        raise ValueError(f"unsupported SF12 version {ver}")
    need = _sf12_size(payload)
    if len(payload) < need:
        raise ValueError(f"SF12 truncated: need {need}, have {len(payload)}")
    _check_crc(payload, need, "SF12")
    sealed_z = payload[SF12_HEADER_LEN : need - _U32.size]
    sealed_json = inflate_bounded(sealed_z, SF12_MAX_SEALED_JSON)
    sealed_blob = json.loads(sealed_json.decode("utf-8"))
    return {
        "format": "SF12",
        "format_version": ver,
        "flags": flags,
        "intent_digest": digest.hex() if flags & SF12_FLAG_DIGEST else None,
        "sigil_root": (
            root.hex()
            if (flags & SF12_FLAG_ROOT) and root != b"\x00" * DIGEST_LEN
            else None
        ),
        "sealed_blob": sealed_blob,
        "has_vault": bool(flags & SF12_FLAG_VAULT),
    }


def unpack_envelope(payload: bytes) -> dict[str, Any]:
    """Detect SF1, SF11 or SF12 and return structured fields."""
    if len(payload) < 4:
        raise ValueError("payload too short")
    magic = payload[:4]
    if magic == SF1_MAGIC:
        digest, sealed = unpack_payload(payload)
        return {
            "format": "SF1",
            "format_version": 1,
            "intent_digest": digest.hex(),
            "sigil_root": None,
            "sealed": sealed,
        }
    if magic == SF11_MAGIC:
        if len(payload) < SF11_PAYLOAD_LEN:
            raise ValueError(f"SF11 payload too short: {len(payload)} < {SF11_PAYLOAD_LEN}")
        _check_crc(payload, SF11_PAYLOAD_LEN, "SF11")
        _, ver, flags, digest, root = _PREFIX.unpack_from(payload)
        if ver != SF11_VERSION:
            raise ValueError(f"unsupported SF11 version {ver}")
        return {
            "format": "SF11",
            "format_version": ver,
            "flags": flags,
            "intent_digest": digest.hex() if flags & SF11_FLAG_DIGEST else None,
            "sigil_root": root.hex() if flags & SF11_FLAG_ROOT else None,
            "sealed": None,
        }
    if magic == SF12_MAGIC:
        return unpack_sf12(payload)
    raise ValueError(f"unknown stego magic {magic!r}")


def png_header_format(rgb: bytes) -> str | None:
    """Identify magic only for statistics. This does not validate the payload."""
    if len(rgb) < 32:
        return None
    magic = extract_lsb_rgb(rgb, 4)
    return {SF1_MAGIC: "SF1", SF11_MAGIC: "SF11", SF12_MAGIC: "SF12"}.get(magic)


def extract_png_payload(
    data: bytes, *, max_bytes: int = MAX_PAYLOAD_BYTES, public: bool = False
) -> bytes:
    """Read one framed payload. Public SF1 reads omit its optional sealed tail."""
    head = extract_lsb(data, min(SF12_HEADER_LEN, max_bytes))
    magic = head[:4]
    if magic == SF12_MAGIC:
        size = _sf12_size(head)
        if size > max_bytes:
            raise ValueError(f"SF12 payload too large: {size}")
    elif magic == SF11_MAGIC:
        size = SF11_PAYLOAD_LEN
    elif magic == SF1_MAGIC:
        size = SF1_BASE_LEN
        if not public:
            # In SF1 the tail is optional. Ignore zero and implausible lengths.
            end = SF1_BASE_LEN + _U32.size
            if len(head) < end:
                head = extract_lsb(data, end)
            (length,) = _U32.unpack(head[SF1_BASE_LEN:end])
            if 0 < length < max_bytes:
                size = end + length
    elif public:
        raise ValueError("bad PNG LSB magic")
    else:
        raise ValueError(f"unknown stego magic {magic!r}")
    return head[:size] if size <= len(head) else extract_lsb(data, size)


def probe_png_public(data: bytes, *, max_bytes: int = MAX_PAYLOAD_BYTES) -> dict[str, Any]:
    """Validate the framed payload and project only its four public fields."""
    payload = extract_png_payload(data, max_bytes=max_bytes, public=True)
    env = unpack_envelope(payload)
    return {
        "format": env["format"],
        "intent_digest": env["intent_digest"],
        "sigil_root": env["sigil_root"],
        "has_vault": env.get("has_vault", False),
    }


def pack_auto(
    *,
    intent_digest: str,
    sigil_root: str | None = None,
    sealed: Optional[bytes] = None,
) -> bytes:
    """Prefer SF11 when root present; else SF1."""
    if sigil_root:
        return pack_sf11(intent_digest=intent_digest, sigil_root=sigil_root)
    return pack_sf1(bytes.fromhex(intent_digest.strip().lower()), sealed)


def svg_metadata_payload(
    *,
    intent_digest: str,
    method_bitmap: int = 0,
    sigil_root: str | None = None,
) -> dict[str, Any]:
    """JSON object for sf:payload (v1 digest-only, v2 + root)."""
    d = (intent_digest or "").strip().lower()
    if sigil_root:
        return {
            "v": 2,
            "d": d,
            "r": sigil_root.strip().lower(),
            "m": method_bitmap,
        }
    return {"v": 1, "d": d, "m": method_bitmap}
