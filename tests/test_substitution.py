from typing import Any

import pytest

from conftest import load_substitution_cases
from unofficial_lb_writer import (
    Lbrn2FormatError,
    Lbrn2Variable,
    assert_lbrn2_format,
    extract_lbrn2_tokens,
    is_lbrn2_format,
    render_lbrn2_file,
)

CASES = load_substitution_cases()

SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<LightBurnProject AppVersion="1.0.00" FormatVersion="1">
  <Shape Type="Text" Str="Hello {{FirstName}} {{LastName}}" />
</LightBurnProject>"""


# Ported from src/substitution.test.ts ("assertLbrn2Format").


def test_assert_accepts_a_valid_document() -> None:
    assert_lbrn2_format(SAMPLE_XML)


def test_assert_accepts_a_document_with_no_xml_declaration() -> None:
    assert_lbrn2_format("<LightBurnProject></LightBurnProject>")


def test_assert_rejects_the_wrong_root_element() -> None:
    with pytest.raises(Lbrn2FormatError, match=r"Not a valid \.lbrn2 file"):
        assert_lbrn2_format("<svg></svg>")


def test_assert_rejects_non_xml_content() -> None:
    with pytest.raises(Lbrn2FormatError, match=r"Not a valid \.lbrn2 file"):
        assert_lbrn2_format("not xml at all")


# Ported from "extractLbrn2Tokens".


def test_extract_returns_unique_bare_token_names() -> None:
    assert sorted(extract_lbrn2_tokens(SAMPLE_XML)) == ["FirstName", "LastName"]


def test_extract_returns_each_token_once() -> None:
    assert extract_lbrn2_tokens("{{Name}} says hello, {{Name}}!") == ["Name"]


def test_extract_returns_an_empty_list_without_tokens() -> None:
    assert extract_lbrn2_tokens("<LightBurnProject></LightBurnProject>") == []


# Ported from "renderLbrn2File".


def test_render_substitutes_supplied_values() -> None:
    output = render_lbrn2_file(
        SAMPLE_XML,
        [Lbrn2Variable("FirstName"), Lbrn2Variable("LastName")],
        {"FirstName": "Jane", "LastName": "Smith"},
    )
    assert 'Str="Hello Jane Smith"' in output


def test_render_falls_back_to_the_default_value() -> None:
    output = render_lbrn2_file("{{Name}}", [Lbrn2Variable("Name", "Guest")], {})
    assert output == "Guest"


def test_render_falls_back_to_an_empty_string() -> None:
    assert render_lbrn2_file("{{Name}}", [Lbrn2Variable("Name")], {}) == ""


def test_render_replaces_every_occurrence() -> None:
    output = render_lbrn2_file(
        "{{Name}} and {{Name}} again", [Lbrn2Variable("Name")], {"Name": "Jane"}
    )
    assert output == "Jane and Jane again"


def test_render_escapes_regex_characters_in_the_token() -> None:
    output = render_lbrn2_file(
        "{{price($)}}", [Lbrn2Variable("price($)")], {"price($)": "10"}
    )
    assert output == "10"


def test_render_leaves_unrelated_text_untouched() -> None:
    output = render_lbrn2_file(
        SAMPLE_XML, [Lbrn2Variable("FirstName")], {"FirstName": "Jane"}
    )
    assert 'AppVersion="1.0.00"' in output
    assert "{{LastName}}" in output


def test_render_inserts_replacement_patterns_literally() -> None:
    output = render_lbrn2_file("a {{n}} b", [Lbrn2Variable("n")], {"n": "$' $$ $& $`"})
    assert output == "a $' $$ $& $` b"


def test_render_does_not_scan_inserted_values_for_later_tokens() -> None:
    output = render_lbrn2_file(
        "{{a}}|{{b}}",
        [Lbrn2Variable("a"), Lbrn2Variable("b")],
        {"a": "see {{b}}", "b": "SECRET"},
    )
    assert output == "see {{b}}|SECRET"


def test_render_ignores_variables_with_an_empty_token() -> None:
    output = render_lbrn2_file(
        "{{}} {{x}}", [Lbrn2Variable(""), Lbrn2Variable("x", "X")], {}
    )
    assert output == "{{}} X"


def test_render_leaves_placeholders_without_a_variable() -> None:
    assert (
        render_lbrn2_file("{{a}} {{z}}", [Lbrn2Variable("a")], {"a": "1"}) == "1 {{z}}"
    )


# Python-only checks.


@pytest.mark.parametrize(
    "case", CASES["assertFormat"], ids=lambda case: repr(case["input"][:30])
)
def test_format_check_matches_typescript(case: dict[str, Any]) -> None:
    assert is_lbrn2_format(case["input"]) is case["valid"]
    if case["valid"]:
        assert_lbrn2_format(case["input"])
    else:
        with pytest.raises(Lbrn2FormatError) as error:
            assert_lbrn2_format(case["input"])
        assert str(error.value).startswith(case["message"].rstrip("."))


@pytest.mark.parametrize(
    "case", CASES["extract"], ids=lambda case: repr(case["input"][:30])
)
def test_extract_matches_typescript(case: dict[str, Any]) -> None:
    assert extract_lbrn2_tokens(case["input"]) == case["tokens"]


@pytest.mark.parametrize(
    "case", CASES["render"], ids=lambda case: repr(case["xml"][:30])
)
def test_render_matches_typescript(case: dict[str, Any]) -> None:
    variables = [
        Lbrn2Variable(variable["token"], variable.get("defaultValue"))
        for variable in case["variables"]
    ]
    assert render_lbrn2_file(case["xml"], variables, case["values"]) == case["output"]


def test_assert_accepts_a_leading_byte_order_mark() -> None:
    assert_lbrn2_format('\ufeff<?xml version="1.0"?>\n<LightBurnProject/>')


def test_assert_error_shows_how_the_document_starts() -> None:
    with pytest.raises(Lbrn2FormatError, match="starts with '<svg"):
        assert_lbrn2_format("<svg></svg>")
    with pytest.raises(Lbrn2FormatError, match="it is empty"):
        assert_lbrn2_format("  ")


def test_format_error_is_a_value_error() -> None:
    assert issubclass(Lbrn2FormatError, ValueError)


def test_render_keeps_an_empty_string_value() -> None:
    output = render_lbrn2_file("[{{a}}]", [Lbrn2Variable("a", "default")], {"a": ""})
    assert output == "[]"


def test_render_does_not_expand_python_backreferences() -> None:
    output = render_lbrn2_file("{{n}}", [Lbrn2Variable("n")], {"n": r"\1 \g<0>"})
    assert output == r"\1 \g<0>"


@pytest.mark.parametrize(
    "function", [is_lbrn2_format, assert_lbrn2_format, extract_lbrn2_tokens]
)
def test_text_functions_reject_bytes(function: Any) -> None:
    with pytest.raises(TypeError, match=r"must be a str, got bytes \(decode bytes"):
        function(b"<LightBurnProject/>")


def test_render_rejects_non_str_content() -> None:
    with pytest.raises(
        TypeError, match="render_lbrn2_file: xml_content must be a str, got int"
    ):
        render_lbrn2_file(5, [], {})  # type: ignore[arg-type]


def test_render_rejects_a_non_str_value() -> None:
    with pytest.raises(TypeError, match="value for token 'n' must be a str, got int"):
        render_lbrn2_file("{{n}}", [Lbrn2Variable("n")], {"n": 5})  # type: ignore[dict-item]
