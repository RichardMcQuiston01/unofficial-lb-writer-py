"""Low-level XML helpers for writing ``.lbrn2`` markup."""

import re

from unofficial_lb_writer._js_number import js_number_to_string, js_to_fixed_number
from unofficial_lb_writer.matrix import Mat

_NEWLINE = re.compile(r"\r\n?|\n")


def escape_xml(value: str) -> str:
    r"""Escape ``value`` for use inside an XML attribute value.

    Line breaks (``\n``, ``\r\n`` and a lone ``\r``) become ``&#10;``,
    because XML parsers otherwise collapse them to spaces in attributes.
    """
    escaped = (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )
    return _NEWLINE.sub("&#10;", escaped)


def fmt(value: float) -> str:
    """Format a number the way LightBurn expects: at most 5 decimals, no padding.

    Matches the TypeScript ``Number(value.toFixed(5)).toString()``, including
    rounding a tie away from zero and writing negative zero as ``0``.

    Raises:
        ValueError: If ``value`` is NaN or infinite.
    """
    return js_number_to_string(js_to_fixed_number(value, 5))


def xform(m: Mat) -> str:
    """Serialize an affine matrix as a LightBurn ``<XForm>`` element.

    Raises:
        ValueError: If any matrix entry is NaN or infinite.
    """
    return f"<XForm>{' '.join(fmt(entry) for entry in m)}</XForm>"
