from typing import Any

import pytest

from conftest import load_number_cases
from unofficial_lb_writer import (
    IDENTITY,
    apply_to_point,
    flip_y_matrix,
    multiply,
    rotation,
    translation,
    xform,
)

CASES = load_number_cases()


# Ported from src/matrix.test.ts ("matrix helpers").


def test_translates_points() -> None:
    assert apply_to_point(translation(10, 5), 1, 2) == (11, 7)


def test_rotates_points_around_the_origin() -> None:
    x, y = apply_to_point(rotation(90), 10, 0)
    assert x == pytest.approx(0, abs=1e-6)
    assert y == pytest.approx(10, abs=1e-6)


def test_flips_y_about_the_document_height() -> None:
    assert apply_to_point(flip_y_matrix(50), 10, 10) == (10, 40)


def test_composes_transforms_right_to_left() -> None:
    m = multiply(translation(10, 0), rotation(90))
    x, y = apply_to_point(m, 5, 0)
    assert x == pytest.approx(10, abs=1e-6)
    assert y == pytest.approx(5, abs=1e-6)


# Python-only checks.


def test_identity_leaves_points_unchanged() -> None:
    assert apply_to_point(IDENTITY, 3.5, -2) == (3.5, -2)
    assert multiply(IDENTITY, translation(4, 5)) == translation(4, 5)


@pytest.mark.parametrize("case", CASES["rotation"], ids=lambda case: str(case["deg"]))
def test_rotation_matches_typescript(case: dict[str, Any]) -> None:
    assert xform(rotation(case["deg"])) == case["xform"]


@pytest.mark.parametrize("case", CASES["composed"], ids=lambda case: str(case["deg"]))
def test_composed_transform_matches_typescript(case: dict[str, Any]) -> None:
    m = multiply(
        translation(50, 25), multiply(rotation(case["deg"]), translation(10, 5))
    )
    assert xform(m) == case["xform"]
