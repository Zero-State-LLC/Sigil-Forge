"""Channel reports shared by craft, steganography and packet assembly."""

from __future__ import annotations

from typing import TypedDict

_CHANNEL_ORDER = (
    "spare_monogram",
    "kamea_path",
    "kamea_square_choice",
    "bind_runes",
    "rose_cross_path",
    "planetary_seal",
    "intent_digest",
    "intent_commitment",
    "optional_ciphertext",
    "svg_metadata",
    "path_epsilon",
    "path_order",
    "metric_quantize",
    "png_lsb",
    "gen_seed",
    "phonetic_sigil",
)


class ChannelStatus(TypedDict):
    id: str
    status: str  # "applied" | "skipped"
    detail: str


def channel_status(cid: str, status: str, detail: str) -> ChannelStatus:
    return {"id": cid, "status": status, "detail": detail}


def merge_channels(*groups: list[ChannelStatus]) -> list[ChannelStatus]:
    """Last report wins. Known channels go first, then new ids in encounter order."""
    by_id = {c["id"]: c for group in groups for c in group}
    ordered = [by_id[i] for i in _CHANNEL_ORDER if i in by_id]
    # Any unexpected ids after known order
    for cid, c in by_id.items():
        if cid not in _CHANNEL_ORDER:
            ordered.append(c)
    return ordered
