"""Ownership checks for patterns that can pass output-only tests twice."""

import ast
from graphlib import TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "sigil_forge"


def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_channel_order_and_duplicate_resolution():
    from sigil_forge.channels import channel_status, merge_channels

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


def engine_dependencies():
    """Direct engine imports, including lazy imports and package re-exports."""
    modules = {}
    for path in SRC.rglob("*.py"):
        name = ".".join(path.relative_to(SRC.parent).with_suffix("").parts)
        modules[name.removesuffix(".__init__")] = path

    graph = {name: set() for name in modules}
    for name, path in modules.items():
        package = name if path.stem == "__init__" else name.rpartition(".")[0]
        for node in ast.walk(tree(path)):
            if isinstance(node, ast.Import):
                graph[name].update(a.name for a in node.names if a.name in modules)
            elif isinstance(node, ast.ImportFrom):
                source = resolve_name("." * node.level + (node.module or ""), package)
                for alias in node.names:
                    child = f"{source}.{alias.name}"
                    if child in modules:
                        graph[name].add(child)
                    elif source in modules:
                        graph[name].add(source)
    return graph


def test_engine_imports_are_acyclic_and_core_does_not_load_wallpaper():
    graph = engine_dependencies()
    # prepare() raises CycleError with the actual path through the cycle.
    TopologicalSorter(graph).prepare()
    wallpaper = {name for name in graph if name == "sigil_forge.wallpaper" or name.startswith("sigil_forge.wallpaper.")}
    for module in graph.keys() - wallpaper - {"sigil_forge.cli", "sigil_forge.wizard"}:
        assert not graph[module] & wallpaper, module


def test_domain_prefixes_are_declared_only_as_bytes():
    from sigil_forge import crypto_domains

    tags = set(crypto_domains.DOMAIN_STR.values())
    duplicates = []
    for path in SRC.rglob("*.py"):
        for n in ast.walk(tree(path)):
            if isinstance(n, ast.Constant) and n.value in tags:
                duplicates.append((path.name, n.lineno))
    assert not duplicates


def test_file_hash_and_spec_hash_have_single_owners():
    from sigil_forge import paths
    from sigil_forge.proofs import manifest
    from sigil_forge.wallpaper import pipeline, spec, verify_wallpaper

    assert manifest.file_digest is paths.file_digest
    assert pipeline.wallpaper_spec_digest is spec.wallpaper_spec_digest
    assert verify_wallpaper.wallpaper_spec_digest is spec.wallpaper_spec_digest


def test_vault_reexports_the_codec_without_owning_it():
    from sigil_forge import stego_envelope
    from sigil_forge.wallpaper import vault

    for name in ("pack_sf12", "unpack_sf12", "probe_png_public"):
        assert getattr(vault, name) is getattr(stego_envelope, name)


def test_core_imports_in_a_fresh_interpreter():
    import subprocess
    import sys

    code = """
import sys
sys.path.insert(0, 'src')
import sigil_forge.construct, sigil_forge.inspect_artifact, sigil_forge.png_stats, sigil_forge.verify
assert 'sigil_forge.wallpaper' not in sys.modules
"""
    subprocess.run([sys.executable, "-I", "-S", "-c", code], cwd=ROOT, check=True)


def test_only_kamea_projects_cell_centers():
    owners = []
    for name in ("kamea.py", "planetary_seals.py", "plate_strokes.py"):
        for node in ast.walk(tree(SRC / name)):
            if not isinstance(node, (ast.Tuple, ast.List)) or len(node.elts) != 2:
                continue
            offsets = [
                x for x in ast.walk(node)
                if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add)
                and isinstance(x.right, ast.Constant) and x.right.value == 0.5
            ]
            if len(offsets) == 2:
                owners.append(name)
    assert owners == ["kamea.py"]


def test_only_layout_raster_walks_lines():
    # The removed walkers both compared the same doubled error to both deltas.
    owners = []
    for name in ("layout_raster.py", "wallpaper/composite.py"):
        for loop in ast.walk(tree(SRC / name)):
            if not isinstance(loop, ast.While):
                continue
            for statement in loop.body:
                match statement:
                    case ast.Assign(targets=[ast.Name(id=error)], value=ast.BinOp(
                        left=ast.Constant(value=2), op=ast.Mult()
                    )):
                        ops = {
                            type(test.ops[0]) for test in ast.walk(loop)
                            if isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
                            and test.left.id == error
                        }
                        if {ast.GtE, ast.LtE} <= ops:
                            owners.append(name)
    assert owners == ["layout_raster.py"]


if __name__ == "__main__":
    # Print a live dependency list, including modules that have no local imports.
    for caller, deps in sorted(engine_dependencies().items()):
        print(caller, "->", ", ".join(sorted(deps)) or "(leaf)")
