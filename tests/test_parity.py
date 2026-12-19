"""Build whole projects and compare them byte for byte with the TS output.

Each builder here mirrors a scenario in ``scripts/generate_golden.mjs``,
written the way a Python user would call the API. The golden files are
rebuilt with ``npm --prefix scripts run generate``.
"""

import math
from collections.abc import Callable
from pathlib import Path

import pytest

from unofficial_lb_writer import (
    IDENTITY,
    Lbrn2Project,
    Lbrn2Variable,
    Mat,
    create_lbrn2_project,
    flip_y_matrix,
    multiply,
    render_lbrn2_file,
    rotation,
    translation,
)

GOLDEN = Path(__file__).parent / "fixtures" / "golden"

# A 1x1 PNG, so the bitmap scenarios embed real image data.
PNG_1X1 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGA"
    "WjR9awAAAABJRU5ErkJggg=="
)


def place(x: float, y: float, deg: float, width: float, height: float) -> Mat:
    """Move to (x, y), rotate, then move to the shape's own center."""
    return multiply(
        translation(x, y),
        multiply(rotation(deg), translation(width / 2, height / 2)),
    )


def minimal_rect() -> str:
    project = create_lbrn2_project()
    cut = project.add_cut_setting(name="Cut", type="Cut", max_power=80, speed=10)
    project.add_rect(cut, IDENTITY, 20, 10, 0)
    return project.to_xml()


def rotated_rect() -> str:
    project = create_lbrn2_project()
    engrave = project.add_cut_setting(
        name="Engrave", type="Scan", max_power=50, speed=300
    )
    project.add_rect(engrave, place(50, 25, 45, 20, 10), 20, 10, 0)
    return project.to_xml()


def multi_layer() -> str:
    project = create_lbrn2_project()
    engrave = project.add_cut_setting(
        name="Engrave", type="Scan", max_power=50, speed=300
    )
    cut = project.add_cut_setting(name="Cut", type="Cut", max_power=80, speed=10)
    project.add_text(engrave, IDENTITY, "Hello", "Arial", 10, align="center")
    project.add_ellipse(cut, IDENTITY, 15, 15)
    return project.to_xml()


def embedded_bitmap() -> str:
    project = create_lbrn2_project()
    image = project.add_image_cut_setting()
    project.add_bitmap(image, IDENTITY, 100, 50, PNG_1X1)
    return project.to_xml()


def name_badge() -> str:
    bed = flip_y_matrix(200)
    project = create_lbrn2_project()
    engrave = project.add_cut_setting(
        name="Engrave", type="Scan", max_power=35, speed=400
    )
    score = project.add_cut_setting(name="Score", type="Cut", max_power=15, speed=120)
    cut = project.add_cut_setting(name="Cut", type="Cut", max_power=90, speed=8)

    def at(x: float, y: float) -> Mat:
        return multiply(bed, translation(x, y))

    project.add_rect(cut, at(48, 35.5), 76, 51, 4)
    project.add_ellipse(cut, at(16, 16), 2.5, 2.5)
    project.add_ellipse(cut, at(80, 16), 2.5, 2.5)
    project.add_text(
        engrave,
        at(48, 32),
        "Jane Smith\nStaff",
        "Montserrat",
        7.5,
        align="center",
        line_spacing=1.2,
    )
    project.add_path(score, at(14, 50), [0, 0, 68, 0])
    project.add_path(engrave, at(18, 40), [0, 0, 4, -6, 8, 0, 0, 0])
    return project.to_xml()


def rotated_mirrored_bitmap() -> str:
    design = multiply(flip_y_matrix(300), multiply(translation(150, 120), rotation(30)))
    project = create_lbrn2_project()
    photo = project.add_image_cut_setting(
        name="Photo", max_power=25, speed=200, dither_mode="jarvis"
    )
    engrave = project.add_cut_setting(
        name="Engrave", type="Scan", max_power=40, speed=350
    )
    project.add_bitmap(photo, multiply(design, (1, 0, 0, -1, 0, 0)), 120, 80, PNG_1X1)
    project.add_text(
        engrave,
        multiply(design, translation(0, 45)),
        "Mirrored caption",
        "Georgia",
        6,
        align="center",
        letter_spacing=0.3,
    )
    project.add_text(
        engrave,
        multiply(design, (-1, 0, 0, 1, -50, -45)),
        "Left edge",
        "Georgia",
        4,
        align="left",
    )
    project.add_rect(engrave, design, 124, 84, 2)
    return project.to_xml()


def escaping_project() -> Lbrn2Project:
    project = create_lbrn2_project()
    engrave = project.add_cut_setting(
        name='Fill & "Shade" <fast>', type="Scan", max_power=45, speed=500
    )
    project.add_image_cut_setting(name="Tom's <photo>", dither_mode="a&b")
    project.add_text(
        engrave,
        translation(10, 80),
        "Fish & Chips <\N{POUND SIGN}4.50>",
        'Font "Q" & Co',
        5,
    )
    project.add_text(
        engrave,
        translation(10, 60),
        "Line 1\r\nLine 2\rLine 3\nIt's done",
        "Arial",
        4,
        align="right",
    )
    project.add_text(
        engrave,
        translation(10, 40),
        "Caf\N{LATIN SMALL LETTER E WITH ACUTE} \N{HOT BEVERAGE} "
        "\N{GRINNING FACE} "
        "\N{CJK UNIFIED IDEOGRAPH-4E2D}\N{CJK UNIFIED IDEOGRAPH-6587}",
        "Noto Sans",
        6,
    )
    return project


def escaping() -> str:
    return escaping_project().to_xml()


def star_path() -> str:
    points: list[float] = []
    for i in range(11):
        radius = 20 if i % 2 == 0 else 8
        angle = (i * math.pi) / 5 - math.pi / 2
        points += [radius * math.cos(angle), radius * math.sin(angle)]
    project = create_lbrn2_project()
    cut = project.add_cut_setting(name="Cut", type="Cut", max_power=75, speed=12)
    project.add_path(cut, multiply(translation(60, 60), (1.5, 0, 0, 1.5, 0, 0)), points)
    project.add_path(
        cut,
        multiply(translation(120, 60), rotation(-12.5)),
        [0, 0, 30, 0, 30, 15, 15, 25, 0, 15, 0, 0],
    )
    return project.to_xml()


def number_edges() -> str:
    project = create_lbrn2_project()
    odd = project.add_cut_setting(
        name="Odd", type="Scan", max_power=0.1 + 0.2, speed=1e-7
    )
    big = project.add_cut_setting(name="Big", type="Cut", max_power=100, speed=1e21)
    project.add_rect(odd, (1, 0, 0, 1, 1.000005, -0.000004), 0.015625, 2.675, 1e-6)
    project.add_ellipse(big, translation(123456789.123456, -1e15), 1 / 3, 2 / 3)
    project.add_path(
        odd,
        (0.5, 0, 0, 0.5, -0.0, 0),
        [1.005, -1.005, 2.5e-5, -7.5e-5, 1e20, 1e21],
    )
    return project.to_xml()


def image_settings() -> str:
    project = create_lbrn2_project()
    indexes = [
        project.add_image_cut_setting(),
        project.add_image_cut_setting(name="Grayscale", dither_mode="grayscale"),
        project.add_image_cut_setting(max_power=60.5),
        project.add_image_cut_setting(speed=1500),
        project.add_image_cut_setting(
            name="Threshold", max_power=30, speed=800, dither_mode="threshold"
        ),
    ]
    for i, index in enumerate(indexes):
        project.add_bitmap(index, translation(30 * i, 0), 25, 25, PNG_1X1)
    return project.to_xml()


def template() -> str:
    project = create_lbrn2_project()
    engrave = project.add_cut_setting(
        name="Engrave", type="Scan", max_power=30, speed=300
    )
    project.add_text(
        engrave,
        translation(40, 30),
        "{{FirstName}} {{LastName}}",
        "Arial",
        8,
        align="center",
    )
    project.add_text(
        engrave,
        translation(40, 20),
        "Welcome to {{Event}}\n{{Date}}",
        "Arial",
        5,
        align="center",
    )
    return project.to_xml()


def template_filled() -> str:
    return render_lbrn2_file(
        template(),
        [
            Lbrn2Variable("FirstName", default_value="Guest"),
            Lbrn2Variable("LastName"),
            Lbrn2Variable("Event", default_value="Open Day"),
        ],
        {"LastName": "O'Brien"},
    )


def empty() -> str:
    return create_lbrn2_project().to_xml()


SCENARIOS: dict[str, Callable[[], str]] = {
    build.__name__: build
    for build in (
        minimal_rect,
        rotated_rect,
        multi_layer,
        embedded_bitmap,
        name_badge,
        rotated_mirrored_bitmap,
        escaping,
        star_path,
        number_edges,
        image_settings,
        template,
        template_filled,
        empty,
    )
}


def test_every_golden_file_has_a_scenario() -> None:
    golden = {path.stem for path in GOLDEN.glob("*.lbrn2")}
    assert golden == set(SCENARIOS)


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_scenario_matches_typescript_output(name: str) -> None:
    expected = (GOLDEN / f"{name}.lbrn2").read_bytes()
    assert SCENARIOS[name]().encode("utf-8") == expected


def test_written_file_matches_typescript_output(tmp_path: Path) -> None:
    # CRLF in the text and non-ASCII characters: write() must not change
    # line endings or add a byte order mark on any platform.
    target = escaping_project().write(tmp_path / "escaping.lbrn2")
    assert target.read_bytes() == (GOLDEN / "escaping.lbrn2").read_bytes()
