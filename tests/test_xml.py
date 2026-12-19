from typing import Any

import pytest

from conftest import load_number_cases
from unofficial_lb_writer import IDENTITY, escape_xml, fmt, xform

CASES = load_number_cases()


# Ported from src/xml.test.ts.


def test_escape_xml_escapes_special_characters() -> None:
    assert escape_xml('Tom & "Jerry"') == "Tom &amp; &quot;Jerry&quot;"


def test_escape_xml_normalizes_newlines() -> None:
    assert escape_xml("First\nSecond") == "First&#10;Second"


def test_escape_xml_normalizes_crlf_and_lone_cr() -> None:
    assert escape_xml("First\r\nSecond") == "First&#10;Second"
    assert escape_xml("First\rSecond") == "First&#10;Second"


def test_fmt_trims_trailing_zeros() -> None:
    assert fmt(20) == "20"
    assert fmt(1.5) == "1.5"


def test_xform_serializes_the_identity_matrix() -> None:
    assert xform(IDENTITY) == "<XForm>1 0 0 1 0 0</XForm>"


# Python-only checks for the JavaScript/Python differences in PLAN.md.


def test_fmt_rounds_ties_away_from_zero() -> None:
    assert fmt(0.015625) == "0.01563"
    assert fmt(-0.015625) == "-0.01563"


def test_fmt_writes_negative_zero_as_zero() -> None:
    assert fmt(-0.0) == "0"
    assert fmt(-0.000001) == "0"


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_fmt_rejects_non_finite_numbers(value: float) -> None:
    with pytest.raises(ValueError, match="expected a finite number"):
        fmt(value)


def test_xform_rejects_a_non_finite_entry() -> None:
    with pytest.raises(ValueError, match="nan"):
        xform((1, 0, 0, 1, float("nan"), 0))


@pytest.mark.parametrize("case", CASES["fmt"], ids=lambda case: case["input"])
def test_fmt_matches_typescript(case: dict[str, Any]) -> None:
    assert fmt(float(case["input"])) == case["output"]


@pytest.mark.parametrize(
    "case", CASES["escapeXml"], ids=lambda case: repr(case["input"])
)
def test_escape_xml_matches_typescript(case: dict[str, Any]) -> None:
    assert escape_xml(case["input"]) == case["output"]
