"""The wire data and public view have different disclosure contracts."""

import hashlib
import json
import struct
import zlib

import pytest

from sigil_forge import artifact_root, crypto_domains
from sigil_forge.proofs.manifest import file_digest
from sigil_forge.stego_envelope import pack_sf1, pack_sf11, unpack_envelope
from sigil_forge.stego_png import embed_lsb_rgb
from sigil_forge.wallpaper.seed import file_sha256
from sigil_forge.wallpaper.vault import (
    extract_payload_from_png,
    pack_sf12,
    probe_png_public,
    unpack_sf12,
)

DIGEST = "12" * 32
ROOT = "34" * 32


def png(payload):
    return embed_lsb_rgb(32, 32, bytes(32 * 32 * 3), payload)


@pytest.mark.parametrize("root", [None, ROOT])
def test_sf12_wire_contract_and_public_projection(tmp_path, root):
    blob = {"z": "ñ", "a": "private"}
    payload = pack_sf12(intent_digest=DIGEST, sigil_root=root, sealed_blob=blob)
    compressed = zlib.compress(b'{"a":"private","z":"\\u00f1"}', 9)
    body = (
        b"SF12\x01" + bytes([7 if root else 5]) + bytes.fromhex(DIGEST)
        + (bytes.fromhex(root) if root else bytes(32))
        + struct.pack(">I", len(compressed)) + compressed
    )
    assert payload == body + struct.pack(">I", zlib.crc32(body))
    assert unpack_envelope(payload) == unpack_sf12(payload)
    assert unpack_envelope(payload)["sealed_blob"] == blob
    path = tmp_path / "vault.png"
    data = png(payload)
    path.write_bytes(data)
    assert probe_png_public(data) == {
        "format": "SF12", "intent_digest": DIGEST, "sigil_root": root, "has_vault": True,
    }
    assert extract_payload_from_png(path) == payload
    for reader, arg in [(probe_png_public, data), (extract_payload_from_png, path)]:
        with pytest.raises(ValueError, match="SF12 payload too large"):
            reader(arg, max_bytes=len(payload) - 1)
    with pytest.raises(ValueError, match="SF12 CRC mismatch"):
        probe_png_public(png(payload[:-1] + bytes([payload[-1] ^ 1])))


@pytest.mark.parametrize("fmt", ["SF1", "SF11"])
def test_legacy_wire_tail_stays_out_of_public_probe(tmp_path, fmt):
    payload = (
        pack_sf1(bytes.fromhex(DIGEST), b"private") if fmt == "SF1"
        else pack_sf11(intent_digest=DIGEST, sigil_root=ROOT)
    )
    path = tmp_path / "legacy.png"
    path.write_bytes(png(payload))
    assert extract_payload_from_png(path) == payload
    assert probe_png_public(path.read_bytes()) == {
        "format": fmt, "intent_digest": DIGEST,
        "sigil_root": ROOT if fmt == "SF11" else None, "has_vault": False,
    }


def test_bad_magic_diagnostics_stay_distinct(tmp_path):
    path = tmp_path / "plain.png"
    path.write_bytes(png(b"xxxx"))
    with pytest.raises(ValueError, match="^bad PNG LSB magic$"):
        probe_png_public(path.read_bytes())
    with pytest.raises(ValueError, match="^unknown stego magic b'xxxx'$"):
        extract_payload_from_png(path)


def test_file_digest_conventions(tmp_path):
    payload = bytes(range(256)) * 257
    path = tmp_path / "bytes"
    path.write_bytes(payload)
    expected = hashlib.sha256(payload).hexdigest()
    assert file_digest(path=path) == expected
    assert file_sha256(path_or_bytes=str(path)) == expected
    assert file_sha256(path_or_bytes=payload) == expected


def test_public_domain_names_match_binary_prefixes():
    for label, tag in crypto_domains.DOMAIN_STR.items():
        assert tag.encode("ascii") == getattr(crypto_domains, label.upper() + "_V1")
    root = artifact_root.build_sigil_root({"intent_digest": DIGEST})
    assert root["domain"] == "SIGIL-FORGE/ARTIFACT-ROOT/V1"


def test_wallpaper_spec_digests_bracket_embedding(tmp_path, monkeypatch):
    from sigil_forge.construct import run
    from sigil_forge.wallpaper import pipeline, profiles

    # A small real render exercises both the pre-embed and receipt views.
    profile = dict(profiles.SURFACE_CANVAS["desktop"], width=96, height=64)
    monkeypatch.setitem(profiles.SURFACE_CANVAS, "desktop", profile)
    packet = run("I maintain calm focus", out_root=tmp_path)
    before, after = {}, {}
    embed, verify = pipeline.embed_binding, pipeline.verify_wallpaper

    def binding(*args, **kwargs):
        before["digest"] = kwargs["wallpaper_spec_digest"]
        return embed(*args, **kwargs)

    def receipt(**kwargs):
        spec = kwargs["spec"]
        content = {key: value for key, value in spec.items() if key != "artifacts"}
        raw = json.dumps(content, sort_keys=True, separators=(",", ":"))
        result = verify(**kwargs)
        assert result["wallpaper_spec_digest"] == hashlib.sha256(raw.encode()).hexdigest()
        after["digest"] = result["wallpaper_spec_digest"]
        return result

    monkeypatch.setattr(pipeline, "embed_binding", binding)
    monkeypatch.setattr(pipeline, "verify_wallpaper", receipt)
    pipeline.build_wallpaper(packet["artifacts"]["run_dir"], surface="desktop", visual_direction="café")
    assert before["digest"] != after["digest"]


def test_artifact_version_tolerates_partial_installs(tmp_path, monkeypatch):
    from sigil_forge import paths

    monkeypatch.setattr(paths, "skill_root", lambda: tmp_path)
    assert paths.forge_version() == "0.0.0"
    marker = tmp_path / "VERSION"
    marker.write_text("  ", encoding="utf-8")
    assert paths.forge_version() == "0.0.0"
    marker.write_text(" 1.2.3\n", encoding="utf-8")
    assert paths.forge_version() == "1.2.3"


def test_public_binding_accepts_the_original_file_adapter(tmp_path):
    from sigil_forge.wallpaper.embed import embed_binding

    path = tmp_path / "public.png"
    path.write_bytes(png(b"unused"))

    class Adapter:
        read_bytes = path.read_bytes
        write_bytes = path.write_bytes

        def __str__(self):
            return str(path)

    result = embed_binding(
        Adapter(), intent_digest=DIGEST, wallpaper_spec_digest=ROOT, source_glyph_digest=ROOT
    )
    assert result == hashlib.sha256(path.read_bytes()).hexdigest()
