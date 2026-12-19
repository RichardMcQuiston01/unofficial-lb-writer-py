from typing import Any

import pytest

from conftest import load_shape_cases, snake_case_options
from unofficial_lb_writer import (
    IDENTITY,
    Mat,
    bitmap_shape,
    ellipse_shape,
    path_shape,
    rect_shape,
    text_shape,
    translation,
)

CASES = load_shape_cases()


# Ported from src/shapes.test.ts.


def test_rect_serializes_size_and_positioning_xform() -> None:
    m: Mat = (1, 0, 0, -1, 20, 35)
    assert rect_shape(0, m, 20, 10, 0) == (
        '<Shape Type="Rect" CutIndex="0" W="20" H="10" Cr="0">'
        "<XForm>1 0 0 -1 20 35</XForm></Shape>"
    )


def test_ellipse_serializes_radii_and_positioning_xform() -> None:
    xml = ellipse_shape(0, (1, 0, 0, 1, 30, 20), 10, 5)
    assert 'Rx="10" Ry="5"' in xml
    assert "<XForm>1 0 0 1 30 20</XForm>" in xml


def test_path_emits_absolute_vertices_with_identity_xform() -> None:
    xml = path_shape(0, translation(10, 10), [0, 0, 20, 0])
    assert " ".join(str(value) for value in IDENTITY) in xml
    assert '<V vx="10" vy="10"/>' in xml
    assert '<V vx="30" vy="10"/>' in xml
    assert '<P T="L" p0="0" p1="1"/>' in xml


def test_path_rejects_odd_length_points() -> None:
    with pytest.raises(
        ValueError, match="points must contain complete x/y coordinate pairs"
    ):
        path_shape(0, IDENTITY, [0, 0, 20])


def test_text_writes_letter_spacing_into_ls() -> None:
    xml = text_shape(
        0, IDENTITY, "Spaced", "Arial", 8, letter_spacing=1.5, align="center"
    )
    assert 'LS="1.5"' in xml


def test_text_writes_line_spacing_into_lns_and_encodes_newlines() -> None:
    xml = text_shape(
        0, IDENTITY, "First\nSecond", "Arial", 10, line_spacing=2, align="center"
    )
    assert 'Str="First&#10;Second"' in xml
    assert 'LnS="2"' in xml


def test_text_unmirrors_a_reflected_anchor_matrix() -> None:
    # Anchor (50, 10) flipped about height 50 gives (50, 40), reflected.
    reflected: Mat = (1, 0, 0, -1, 50, 40)
    xml = text_shape(0, reflected, "Upright", "Arial", 8, align="center")
    assert "<XForm>1 0 0 1 50 40</XForm>" in xml
    assert "<XForm>1 0 0 -1 50 40</XForm>" not in xml


def test_text_escapes_text_and_maps_alignment_to_ah() -> None:
    xml = text_shape(0, IDENTITY, 'Tom & "Jerry"', "Arial", 8, align="center")
    assert 'Str="Tom &amp; &quot;Jerry&quot;"' in xml
    assert 'Ah="1"' in xml
    assert 'H="8"' in xml


def test_text_defaults_align_to_left() -> None:
    assert 'Ah="0"' in text_shape(0, IDENTITY, "Left", "Arial", 8)


def test_bitmap_embeds_data_and_unmirrors_a_reflected_matrix() -> None:
    # Background filling a 100x50mm doc, flipped about height 50.
    reflected: Mat = (1, 0, 0, -1, 50, 25)
    xml = bitmap_shape(1, reflected, 100, 50, "PNGDATA")
    assert 'CutIndex="1" W="100" H="50"' in xml
    assert 'Data="PNGDATA"' in xml
    assert "<XForm>1 0 0 1 50 25</XForm>" in xml


def test_bitmap_escapes_data_that_could_break_out_of_the_attribute() -> None:
    xml = bitmap_shape(0, IDENTITY, 10, 10, '"><Injected/>')
    assert 'Data="&quot;&gt;&lt;Injected/&gt;"' in xml
    assert 'Data=""><Injected/>"' not in xml


# Python-only checks.


def _call_shape(case: dict[str, Any]) -> str:
    m: Mat = tuple(case["m"])
    cut_index: int = case["cutIndex"]
    args: list[Any] = case["args"]
    if case["shape"] == "rect":
        return rect_shape(cut_index, m, *args)
    if case["shape"] == "ellipse":
        return ellipse_shape(cut_index, m, *args)
    if case["shape"] == "path":
        return path_shape(cut_index, m, *args)
    if case["shape"] == "text":
        return text_shape(cut_index, m, *args, **snake_case_options(case["options"]))
    assert case["shape"] == "bitmap"
    return bitmap_shape(cut_index, m, *args)


@pytest.mark.parametrize(
    "case",
    CASES["shapes"],
    ids=lambda case: f"{case['shape']}-{case['matrix']}",
)
def test_shape_matches_typescript(case: dict[str, Any]) -> None:
    assert _call_shape(case) == case["output"]


def test_path_error_names_the_point_count() -> None:
    with pytest.raises(ValueError, match="got 3 values"):
        path_shape(0, IDENTITY, [0, 0, 20])


@pytest.mark.parametrize("cut_index", [True, 1.0, "0", None])
def test_shapes_reject_a_non_int_cut_index(cut_index: Any) -> None:
    with pytest.raises(TypeError, match=r"rect_shape: cut_index must be an int"):
        rect_shape(cut_index, IDENTITY, 1, 1, 0)


def test_text_rejects_an_unknown_alignment() -> None:
    with pytest.raises(ValueError, match="align must be 'left', 'center' or 'right'"):
        text_shape(0, IDENTITY, "x", "Arial", 8, align="justify")  # type: ignore[arg-type]


def test_shapes_reject_non_finite_sizes() -> None:
    with pytest.raises(ValueError, match="expected a finite number"):
        ellipse_shape(0, IDENTITY, float("nan"), 1)
