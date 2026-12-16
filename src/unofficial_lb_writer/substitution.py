"""Fill ``{{token}}`` placeholders in an existing ``.lbrn2`` file.

These functions work on the raw XML text. A ``.lbrn2`` file is plain XML, not
a ZIP archive, and LightBurn draws its own fonts from the stored text, so
there is no outline data to rebuild when a value changes.
"""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Final

from unofficial_lb_writer.errors import Lbrn2FormatError

_TOKEN: Final = re.compile(r"\{\{([^}]+)\}\}")

# The characters JavaScript's trimStart() and regex \s treat as whitespace.
# Python's str.isspace() and \s also match \x1c-\x1f and \x85 but not the
# byte order mark \ufeff, so a file that starts with a BOM would otherwise fail.
_JS_WHITESPACE: Final = (
    "\t\n\v\f\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
)
_LEADING = re.compile(f"[{_JS_WHITESPACE}]*(?:<\\?xml[^>]*\\?>[{_JS_WHITESPACE}]*)?")
_ROOT_PREFIX: Final = "<LightBurnProject"
_PREVIEW_LENGTH: Final = 40


@dataclass(frozen=True, slots=True)
class Lbrn2Variable:
    """A ``{{token}}`` placeholder for :func:`render_lbrn2_file`.

    Attributes:
        token: Name without braces, for example ``"LastName"`` for
            ``{{LastName}}``.
        default_value: Text to use when no value is passed for the token.
            ``None`` means an empty string.
    """

    token: str
    default_value: str | None = None


def _require_text(xml_content: object, operation: str) -> str:
    """Return ``xml_content`` if it is a ``str``; otherwise raise ``TypeError``."""
    if not isinstance(xml_content, str):
        hint = (
            " (decode bytes first, e.g. .decode('utf-8'))"
            if isinstance(xml_content, bytes | bytearray)
            else ""
        )
        raise TypeError(
            f"{operation}: xml_content must be a str, got "
            f"{type(xml_content).__name__}{hint}"
        )
    return xml_content


def _without_declaration(xml_content: str) -> str:
    """Drop leading whitespace and one ``<?xml ...?>`` declaration, as TS does."""
    match = _LEADING.match(xml_content)
    assert match is not None  # Every part of the pattern is optional.
    return xml_content[match.end() :]


def is_lbrn2_format(xml_content: str) -> bool:
    """Return whether ``xml_content`` looks like a ``.lbrn2`` file.

    The check is the same as :func:`assert_lbrn2_format`: the root element,
    after leading whitespace and an optional XML declaration, must start
    with ``<LightBurnProject``.

    Raises:
        TypeError: If ``xml_content`` is not a ``str``.
    """
    text = _require_text(xml_content, "is_lbrn2_format")
    return _without_declaration(text).startswith(_ROOT_PREFIX)


def assert_lbrn2_format(xml_content: str) -> None:
    """Raise unless ``xml_content`` looks like a ``.lbrn2`` file.

    This is a quick check of the root element, not full XML validation: the
    document is not parsed, and no other element is checked.

    Raises:
        Lbrn2FormatError: If the root element is not ``<LightBurnProject>``.
            It is a ``ValueError``.
        TypeError: If ``xml_content`` is not a ``str``.
    """
    text = _require_text(xml_content, "assert_lbrn2_format")
    remainder = _without_declaration(text)
    if not remainder.startswith(_ROOT_PREFIX):
        preview = remainder[:_PREVIEW_LENGTH]
        found = f"the document starts with {preview!r}" if preview else "it is empty"
        raise Lbrn2FormatError(
            "Not a valid .lbrn2 file: missing <LightBurnProject> root element; "
            f"{found}."
        )


def extract_lbrn2_tokens(xml_content: str) -> list[str]:
    """Return each ``{{token}}`` name in ``xml_content`` once, in order found.

    Names are returned without braces.

    Raises:
        TypeError: If ``xml_content`` is not a ``str``.
    """
    text = _require_text(xml_content, "extract_lbrn2_tokens")
    return list(dict.fromkeys(_TOKEN.findall(text)))


def render_lbrn2_file(
    xml_content: str,
    variables: Sequence[Lbrn2Variable],
    values: Mapping[str, str],
) -> str:
    """Replace ``{{token}}`` placeholders and return the new XML text.

    Each variable's placeholder gets ``values[token]``, then the variable's
    ``default_value``, then an empty string. An empty string in ``values`` is
    used as is. If a token is listed twice, the later variable wins.

    Replacement is one pass and literal: text inserted for one variable is
    never searched for another variable's placeholder, and backslashes or
    ``$`` in values are not expanded. Variables with an empty token are
    ignored, and placeholders with no matching variable are left as they are.

    Values are not XML-escaped. Pass them through
    :func:`~unofficial_lb_writer.xml.escape_xml` first if they may contain
    ``&``, ``<``, ``>`` or ``"``.

    Raises:
        TypeError: If ``xml_content``, a value or a default is not a ``str``.
    """
    text = _require_text(xml_content, "render_lbrn2_file")
    replacements: dict[str, str] = {}
    for variable in variables:
        if not variable.token:
            continue
        value = values.get(variable.token)
        if value is None:
            value = variable.default_value
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise TypeError(
                f"render_lbrn2_file: value for token {variable.token!r} must be "
                f"a str, got {type(value).__name__}"
            )
        replacements[f"{{{{{variable.token}}}}}"] = value
    if not replacements:
        return text

    pattern = re.compile("|".join(map(re.escape, replacements)))
    return pattern.sub(lambda match: replacements[match.group(0)], text)
