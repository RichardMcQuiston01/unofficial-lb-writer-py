from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from conftest import load_shape_cases, snake_case_options
from unofficial_lb_writer import (
    IDENTITY,
    CutSettingSpec,
    ImageCutSettingSpec,
    Lbrn2Project,
    Mat,
    create_lbrn2_project,
)

CASES = load_shape_cases()


# Ported from src/project.test.ts.


def test_produces_an_empty_project_envelope() -> None:
    xml = create_lbrn2_project().to_xml()
    assert '<?xml version="1.0" encoding="UTF-8"?>' in xml
    assert "<LightBurnProject" in xml
    assert "</LightBurnProject>" in xml


def test_assigns_cut_setting_indices_in_call_order() -> None:
    project = create_lbrn2_project()
    cut_index = project.add_cut_setting(
        CutSettingSpec(name="Engrave", type="Scan", max_power=50, speed=300)
    )
    second_index = project.add_cut_setting(
        CutSettingSpec(name="Cut", type="Cut", max_power=80, speed=10)
    )
    assert cut_index == 0
    assert second_index == 1
    xml = project.to_xml()
    assert '<CutSetting type="Scan">' in xml
    assert '<CutSetting type="Cut">' in xml
    assert '<name Value="Engrave"/>' in xml
    assert '<name Value="Cut"/>' in xml


def test_adds_an_image_cut_setting_with_defaults() -> None:
    project = create_lbrn2_project()
    assert project.add_image_cut_setting() == 0
    xml = project.to_xml()
    assert '<CutSetting_Img type="Image">\n<index Value="0"/>' in xml
    assert '<name Value="Image"/>' in xml
    assert '<maxPower Value="20"/>' in xml
    assert '<speed Value="100"/>' in xml
    assert '<ditherMode Value="stucki"/>' in xml


def test_escapes_a_custom_dither_mode() -> None:
    project = create_lbrn2_project()
    project.add_image_cut_setting(ImageCutSettingSpec(dither_mode='"><Injected/>'))
    assert '<ditherMode Value="&quot;&gt;&lt;Injected/&gt;"/>' in project.to_xml()


def test_adds_shapes_referencing_their_cut_index() -> None:
    project = create_lbrn2_project()
    cut_index = project.add_cut_setting(
        CutSettingSpec(name="Cut", type="Cut", max_power=20, speed=100)
    )
    project.add_rect(cut_index, IDENTITY, 20, 10, 0)
    assert '<Shape Type="Rect" CutIndex="0" W="20" H="10" Cr="0">' in project.to_xml()


def test_places_shapes_after_cut_settings() -> None:
    project = create_lbrn2_project()
    cut_index = project.add_cut_setting(
        CutSettingSpec(name="Cut", type="Cut", max_power=20, speed=100)
    )
    project.add_ellipse(cut_index, IDENTITY, 10, 5)
    xml = project.to_xml()
    assert xml.index("<CutSetting") < xml.index("<Shape")


# Python-only checks.


def _replay(steps: list[list[Any]]) -> Lbrn2Project:
    project = Lbrn2Project()
    for method, arg in steps:
        if method == "addCutSetting":
            project.add_cut_setting(CutSettingSpec(**snake_case_options(arg)))
        elif method == "addImageCutSetting":
            project.add_image_cut_setting(
                None if arg is None else ImageCutSettingSpec(**snake_case_options(arg))
            )
        else:
            cut_index, m, *rest = arg
            matrix: Mat = tuple(m)
            if method == "addText":
                *text_args, options = rest
                project.add_text(
                    cut_index, matrix, *text_args, **snake_case_options(options)
                )
            else:
                adders: dict[str, Callable[..., None]] = {
                    "addRect": project.add_rect,
                    "addEllipse": project.add_ellipse,
                    "addPath": project.add_path,
                    "addBitmap": project.add_bitmap,
                }
                adders[method](cut_index, matrix, *rest)
    return project


def test_project_matches_typescript() -> None:
    assert _replay(CASES["project"]["steps"]).to_xml() == CASES["project"]["xml"]


def test_empty_project_matches_typescript() -> None:
    assert create_lbrn2_project().to_xml() == CASES["emptyProject"]


def test_whole_numbers_are_written_without_a_decimal_point() -> None:
    project = Lbrn2Project()
    project.add_cut_setting(name="Cut", type="Cut", max_power=50.0, speed=10.0)
    xml = project.to_xml()
    assert '<maxPower Value="50"/>' in xml
    assert '<speed Value="10"/>' in xml


def test_cut_setting_keywords_match_a_spec() -> None:
    by_spec = Lbrn2Project()
    by_spec.add_cut_setting(CutSettingSpec("Cut", "Cut", 80, 10))
    by_keywords = Lbrn2Project()
    by_keywords.add_cut_setting(name="Cut", type="Cut", max_power=80, speed=10)
    assert by_keywords.to_xml() == by_spec.to_xml()


def test_image_cut_setting_keywords_override_defaults() -> None:
    project = Lbrn2Project()
    project.add_image_cut_setting(speed=250, dither_mode="jarvis")
    xml = project.to_xml()
    assert '<name Value="Image"/>' in xml
    assert '<maxPower Value="20"/>' in xml
    assert '<speed Value="250"/>' in xml
    assert '<ditherMode Value="jarvis"/>' in xml


def test_cut_setting_requires_every_keyword() -> None:
    with pytest.raises(TypeError, match="missing max_power, speed"):
        Lbrn2Project().add_cut_setting(name="Cut", type="Cut")


def test_cut_setting_rejects_a_spec_and_keywords_together() -> None:
    spec = CutSettingSpec("Cut", "Cut", 80, 10)
    with pytest.raises(TypeError, match="not both"):
        Lbrn2Project().add_cut_setting(spec, speed=5)


def test_image_cut_setting_rejects_a_spec_and_keywords_together() -> None:
    with pytest.raises(TypeError, match="not both"):
        Lbrn2Project().add_image_cut_setting(ImageCutSettingSpec(), name="Photo")


def test_cut_setting_rejects_an_unknown_type() -> None:
    with pytest.raises(ValueError, match="type must be 'Cut' or 'Scan', got 'Fill'"):
        Lbrn2Project().add_cut_setting(CutSettingSpec("x", "Fill", 1, 1))  # type: ignore[arg-type]


def test_cut_setting_rejects_a_bool_power() -> None:
    with pytest.raises(TypeError, match="max_power must be a number, got True"):
        Lbrn2Project().add_cut_setting(CutSettingSpec("x", "Cut", True, 1))


def test_image_cut_setting_rejects_a_non_finite_speed() -> None:
    with pytest.raises(ValueError, match="add_image_cut_setting: speed"):
        Lbrn2Project().add_image_cut_setting(speed=float("inf"))


def test_a_failed_add_leaves_the_project_unchanged() -> None:
    project = Lbrn2Project()
    with pytest.raises(ValueError):
        project.add_cut_setting(CutSettingSpec("x", "Cut", float("nan"), 1))
    assert project.add_image_cut_setting() == 0
    assert project.to_xml() == _image_only_xml()


def _image_only_xml() -> str:
    project = Lbrn2Project()
    project.add_image_cut_setting()
    return project.to_xml()


def test_write_saves_utf8_without_bom_and_returns_the_path(tmp_path: Path) -> None:
    project = Lbrn2Project()
    index = project.add_cut_setting(
        name="Caf\N{LATIN SMALL LETTER E WITH ACUTE} \N{HOT BEVERAGE}",
        type="Cut",
        max_power=1,
        speed=1,
    )
    project.add_text(index, IDENTITY, "Line 1\nLine 2", "Arial", 5)
    target = tmp_path / "out.lbrn2"
    written = project.write(target)
    assert written == target
    data = target.read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in data
    assert data.decode("utf-8") == project.to_xml()


def test_write_accepts_a_string_path(tmp_path: Path) -> None:
    target = tmp_path / "string.lbrn2"
    assert Lbrn2Project().write(str(target)) == target
    assert target.read_text(encoding="utf-8") == Lbrn2Project().to_xml()


def test_add_path_rejects_odd_points_through_the_builder() -> None:
    with pytest.raises(ValueError, match="got 1 values"):
        Lbrn2Project().add_path(0, IDENTITY, [1])
