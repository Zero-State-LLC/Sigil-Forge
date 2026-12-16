"""Historical coordinates and raw-pixel contracts, pinned before consolidation."""

import hashlib
from itertools import product

import pytest

from sigil_forge import kamea, planetary_seals, plate_strokes
from sigil_forge.layout_raster import layout_to_rgb
from sigil_forge.wallpaper.composite import composite_glyph_on_background


@pytest.mark.parametrize("planet", kamea.PLANET_ORDER)
def test_centers_follow_values_in_row_major_coordinates(planet):
    square = kamea.KAMEA_SQUARES[planet]
    points = plate_strokes.successive_path_cells(planet)
    assert len(points) == len(square) ** 2
    for number, (x, y) in enumerate(points, 1):
        assert x % 1 == y % 1 == 0.5
        assert square[int(y)][int(x)] == number
    seal = planetary_seals.traditional_seal_path(planet, geometry="reconstruction")
    assert seal.path == points


def test_missing_and_repeated_cells_preserve_each_consumer_policy(monkeypatch):
    monkeypatch.setitem(kamea.KAMEA_SQUARES, "damaged", [[1, 2], [1, 4]])
    record = kamea.build_kamea_path(
        letters="abca", square_name="damaged", encoding="latin_mod9_v1"
    )
    assert record.notes == ["missing_cell_for:3"]
    assert record.path == [[0.5, 0.5], [1.5, 0.5], [0.5, 0.5]]
    record.path[0][0] = 99
    assert record.path[-1] == [0.5, 0.5]
    assert plate_strokes.successive_path_cells("damaged") == [
        [0.5, 0.5], [1.5, 0.5], [1.5, 1.5]
    ]
    with pytest.raises(ValueError, match="^kamea missing value 3$"):
        planetary_seals.traditional_seal_path("damaged", geometry="reconstruction")


def test_all_ordered_segments_on_an_eight_pixel_grid():
    # Both endpoints, every octant, ties, reversed lines and point segments.
    digest = hashlib.sha256()
    for x, y, u, v in product(range(8), repeat=4):
        points = [(x * 100 / 7, y * 100 / 7), (u * 100 / 7, v * 100 / 7)]
        digest.update(layout_to_rgb(points, [], size=8))
    assert digest.hexdigest() == "302acce35cbfa8c5618b19253b8e83b61e32c667220fee72b989bcb25bcc6886"


def test_clipping_glow_and_opacity_keep_the_same_pixels():
    svg = '<polyline points="0,0 6,3 1,2 6,0 1,6 4,0 4,0 1,6 6,4 0,0"/>'
    bg = bytes((33 * i) % 256 for i in range(27 * 10 * 3))
    digest = hashlib.sha256()
    for cx, alpha, glow in product([-.1, .5, 1.2], [-.1, 0, .37, 1, 1.5], [0, .05, .051, .7]):
        digest.update(composite_glyph_on_background(
            bg, 27, 10, glyph_svg=svg, cx=cx, cy=.25, scale=.85, opacity=alpha, glow=glow
        ))
    assert digest.hexdigest() == "9ad974204a678edb2c4c165a8f05a4feb1c5324fe05063e095af7ba10c6fd453"


def test_construct_renders_auxiliary_geometry_once(tmp_path, monkeypatch):
    from sigil_forge import construct, layout_raster

    render = layout_raster.layout_to_rgb
    layers = []

    def capture(*args, **kwargs):
        layers.append(bool(kwargs.get("planetary_seal_strokes")))
        return render(*args, **kwargs)

    monkeypatch.setattr(layout_raster, "layout_to_rgb", capture)
    packet = construct.run("I maintain calm focus", out_root=tmp_path, planetary_seal=True)
    channel = next(c for c in packet["channels"] if c["id"] == "png_lsb")
    assert channel["detail"] == "LSB digest-only via layout_raster+bind+rose+seal"
    assert layers == [True]


def test_unavailable_auxiliary_geometry_keeps_primary_png(tmp_path, monkeypatch):
    from pathlib import Path

    from sigil_forge import construct, layout_raster, verify

    render = layout_raster.layout_to_rgb

    def unavailable(*args, **kwargs):
        if kwargs.get("planetary_seal_strokes"):
            raise ValueError("extra geometry unavailable")
        return render(*args, **kwargs)

    monkeypatch.setattr(layout_raster, "layout_to_rgb", unavailable)
    packet = construct.run("I maintain calm focus", out_root=tmp_path, planetary_seal=True)
    channel = next(c for c in packet["channels"] if c["id"] == "png_lsb")
    assert channel["detail"] == "LSB digest-only 36 bytes via layout_raster"
    assert verify.run(Path(packet["artifacts"]["png"]))["intent_digest"] == packet["intent_digest"]


@pytest.mark.parametrize(
    "external,expected",
    [(None, "no_raster_backend"), (b"bad png", "embed_failed: offline")],
)
def test_unavailable_raster_still_reports_a_skipped_channel(tmp_path, monkeypatch, external, expected):
    from sigil_forge import construct, layout_raster, raster_svg

    def offline(*args, **kwargs):
        raise ValueError("offline")

    monkeypatch.setattr(layout_raster, "layout_to_rgb", offline)
    monkeypatch.setattr(raster_svg, "svg_to_png_bytes", lambda svg: external)
    packet = construct.run("I maintain calm focus", out_root=tmp_path)
    channel = next(c for c in packet["channels"] if c["id"] == "png_lsb")
    assert channel == {"id": "png_lsb", "status": "skipped", "detail": expected}
