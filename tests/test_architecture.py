"""Ownership checks for patterns that can pass output-only tests twice."""

import ast
from pathlib import Path

from sigil_forge.channels import channel_status, merge_channels

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "sigil_forge"


def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_channel_order_and_duplicate_resolution():
    def report(name, detail=""):
        return channel_status(name, "applied", detail)

    result = merge_channels(
        [report("extension"), report("png_lsb"), report("other")],
        [report("extension", "intermediate")],
        [report("intent_digest"), report("extension", "final")],
    )
    assert [c["id"] for c in result] == ["intent_digest", "png_lsb", "extension", "other"]
    assert result[2] == {"id": "extension", "status": "applied", "detail": "final"}


def test_channel_reports_have_one_constructor():
    # Private manifests project existing reports. Only the factory creates a new one.
    owners = []
    for path in SRC.rglob("*.py"):
        for node in ast.walk(tree(path)):
            if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
                keys = {k.value for k in node.value.keys if isinstance(k, ast.Constant)}
                if keys == {"id", "status", "detail"}:
                    owners.append(path)
    assert owners == [SRC / "channels.py"]


def test_provider_fallbacks_share_one_procedural_render():
    calls = [
        n.lineno for n in ast.walk(tree(SRC / "wallpaper" / "providers.py"))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        and n.func.id == "procedural_background"
    ]
    assert len(calls) == 1, calls


def test_only_the_root_conftest_allocates_session_state():
    owners = []
    for path in [ROOT / "conftest.py", *ROOT.glob("tests*/**/conftest.py")]:
        for n in ast.walk(tree(path)):
            if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store):
                if isinstance(n.slice, ast.Constant) and n.slice.value == "SIGIL_FORGE_STATE_DIR":
                    owners.append(path)
    assert owners == [ROOT / "conftest.py"]
