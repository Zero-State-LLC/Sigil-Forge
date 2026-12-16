"""AES-256-GCM dispatcher: vetted `cryptography` backend when present, else pure Python.

Same signatures and observable behaviour as `aes_gcm_pure` (a failed
authentication or a bad key/tag/nonce size raises ValueError with the same
messages). The `cryptography` package is optional and never required.

Selection happens at call time via SIGIL_FORGE_AES_BACKEND:
  unset / "auto"   prefer the library, fall back to pure Python
  "pure"           force the built-in pure-Python implementation
  "cryptography"   require the library; RuntimeError if it is missing

Nonces the library rejects (it accepts 8..128 bytes; the pure code accepts any
non-empty nonce) are handled by the pure implementation, so behaviour for those
inputs does not change. Both backends produce identical bytes.
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, Tuple

from sigil_forge import aes_gcm_pure as _pure

# Keep runtime annotations resolvable even in a stdlib-only install.
if not TYPE_CHECKING:
    _LibraryAESGCM = object

_AESGCM: type[_LibraryAESGCM] | None = None
_LOAD_PROBLEM: str | None = None
try:  # resolved once at import
    from cryptography.exceptions import InvalidTag as _InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM as _LibraryAESGCM
except ImportError:
    pass  # simply not installed
except Exception as _exc:  # noqa: BLE001 - installed but broken
    _LOAD_PROBLEM = type(_exc).__name__
else:
    _AESGCM = _LibraryAESGCM

ENV_VAR = "SIGIL_FORGE_AES_BACKEND"
_TAG_LEN = 16
_LIB_NONCE_RANGE = (8, 128)


def _requested() -> str:
    value = os.environ.get(ENV_VAR, "auto").strip().lower() or "auto"
    if value not in ("auto", "pure", "cryptography"):
        raise ValueError(
            f"{ENV_VAR} must be auto, pure or cryptography (got {value!r})"
        )
    return value


def _library() -> type[_LibraryAESGCM] | None:
    mode = _requested()
    if mode == "pure":
        return None
    if mode == "cryptography" and _AESGCM is None:
        raise RuntimeError(
            f"{ENV_VAR}=cryptography but the 'cryptography' package is not "
            "installed (pip install cryptography)"
        )
    return _AESGCM


def backend_note() -> str:
    """Why the built-in implementation is in use, when it is; else empty.

    The built-in AES-GCM is correct but not constant-time. A broken install
    of ``cryptography`` used to fall back to it without a word.
    """
    if _library() is not None:
        return ""
    if _LOAD_PROBLEM:
        return (
            f"cryptography is installed but failed to load ({_LOAD_PROBLEM}); "
            "using the built-in AES-GCM, which is not constant-time"
        )
    if _AESGCM is None:
        return (
            "using the built-in AES-GCM, which is not constant-time; "
            "install the 'crypto' extra for a vetted implementation"
        )
    return "the built-in AES-GCM was selected with SIGIL_FORGE_AES_BACKEND"


def backend() -> str:
    """Name of the backend the next call will use: 'cryptography' or 'pure-python'."""
    return "cryptography" if _library() is not None else "pure-python"


def _nonce_ok_for_library(nonce: bytes) -> bool:
    return _LIB_NONCE_RANGE[0] <= len(nonce) <= _LIB_NONCE_RANGE[1]


def aes_gcm_encrypt(
    key: bytes,
    nonce: bytes,
    plaintext: bytes,
    aad: bytes = b"",
) -> Tuple[bytes, bytes]:
    """AES-GCM encrypt. Returns (ciphertext, tag) with 16-byte tag."""
    library = _library()
    if library is None or not _nonce_ok_for_library(nonce):
        return _pure.aes_gcm_encrypt(key, nonce, plaintext, aad)
    if len(key) not in (16, 24, 32):
        raise ValueError("key must be 16, 24, or 32 bytes")
    out = library(key).encrypt(nonce, plaintext, aad or None)
    return out[:-_TAG_LEN], out[-_TAG_LEN:]


def aes_gcm_decrypt(
    key: bytes,
    nonce: bytes,
    ciphertext: bytes,
    tag: bytes,
    aad: bytes = b"",
) -> bytes:
    """AES-GCM decrypt. Raises ValueError if authentication fails."""
    library = _library()
    if library is None or not _nonce_ok_for_library(nonce):
        return _pure.aes_gcm_decrypt(key, nonce, ciphertext, tag, aad)
    if len(key) not in (16, 24, 32):
        raise ValueError("key must be 16, 24, or 32 bytes")
    if len(tag) != _TAG_LEN:
        raise ValueError("tag must be 16 bytes")
    try:
        return library(key).decrypt(nonce, bytes(ciphertext) + bytes(tag), aad or None)
    except _InvalidTag:
        raise ValueError("AES-GCM authentication failed") from None

