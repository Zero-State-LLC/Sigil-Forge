"""Public carrier bytes and private artifact bytes must survive the filesystem."""

import os

import pytest

from sigil_forge import paths, safe_io, storyboard
from sigil_forge.stego_png import PNG_SIG


@pytest.mark.parametrize("read", [safe_io.read_head, safe_io.read_regular])
def test_binary_reads_preserve_png_signature_and_every_octet(tmp_path, read):
    data = PNG_SIG + bytes(range(256))
    path = tmp_path / "carrier"
    path.write_bytes(data)
    assert read(path, len(data)) == data


def test_sheet_and_rollback_bytes_are_written_verbatim(tmp_path):
    # Sheet hashes are computed from the UTF-8 bytes before the atomic write.
    path = tmp_path / "sheet.svg"
    text = "first\nsecond\r\nש\n"
    paths.write_private_bytes(path, text.encode("utf-8"))
    assert path.read_bytes() == text.encode("utf-8")


def test_windows_sheet_compatibility_is_limited_to_uniform_crlf(tmp_path, monkeypatch):
    path = tmp_path / "sheet.svg"
    monkeypatch.setattr(os, "linesep", "\r\n")
    path.write_bytes(b"a\r\nb\r\n")
    assert storyboard._sheet_bytes(path) == b"a\nb\n"
    path.write_bytes(b"a\r\nb\n")
    assert storyboard._sheet_bytes(path) == b"a\r\nb\n"


def test_private_text_keeps_native_line_endings(tmp_path):
    path = tmp_path / "packet.json"
    paths.write_private_text(path, "{}\n")
    assert path.read_bytes() == ("{}" + os.linesep).encode("utf-8")
