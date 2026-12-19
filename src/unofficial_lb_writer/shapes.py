"""Serializers for each ``.lbrn2`` ``<Shape>`` element.

Each function takes a pre-composed transform ``m`` (see
:mod:`unofficial_lb_writer.matrix`) and returns one ``<Shape>`` element as a
string.
"""

from collections.abc import Sequence
from typing import Final, Literal, TypeAlias

from unofficial_lb_writer.matrix import IDENTITY, Mat, apply_to_point, multiply
from unofficial_lb_writer.xml import escape_xml, fmt, xform

TextAlign: TypeAlias = Literal["left", "center", "right"]
"""Horizontal text alignment, written as LightBurn's ``Ah`` anchor code."""

_ALIGN_CODES: Final[dict[str, int]] = {"left": 0, "center": 1, "right": 2}

# Mirrors the Y axis in place; used to un-reflect text and bitmaps.
_MIRROR_Y: Final[Mat] = (1, 0, 0, -1, 0, 0)


def _is_reflected(m: Mat) -> bool:
    """Return whether ``m`` has a negative determinant (mirrors its content)."""
    return m[0] * m[3] - m[1] * m[2] < 0


def _unmirror(m: Mat) -> Mat:
    """Undo a reflection in ``m`` so glyphs and pixels stay upright.

    Bitmaps and text draw through their ``<XForm>`` instead of as absolute
    vertices, so a reflected transform (for example a project-level Y flip)
    would mirror them.
    """
    return multiply(m, _MIRROR_Y) if _is_reflected(m) else m


def _cut_index_attr(cut_index: int, operation: str) -> str:
    """Return ``cut_index`` as attribute text, rejecting non-integers.

    The TypeScript package interpolates whatever number it gets. Python's
    ``bool`` is an ``int``, so ``True`` would otherwise become ``"True"``.

    Raises:
        TypeError: If ``cut_index`` is not an ``int`` or is a ``bool``.
    """
    if isinstance(cut_index, bool) or not isinstance(cut_index, int):
        raise TypeError(
            f"{operation}: cut_index must be an int, got {cut_index!r} "
            f"({type(cut_index).__name__})"
        )
    return str(cut_index)


def rect_shape(
    cut_index: int, m: Mat, width: float, height: float, corner_radius: float
) -> str:
    """Serialize a ``<Shape Type="Rect">`` centered on the origin of ``m``.

    Raises:
        TypeError: If ``cut_index`` is not an ``int``.
        ValueError: If a number is NaN or infinite.
    """
    index = _cut_index_attr(cut_index, "rect_shape")
    return (
        f'<Shape Type="Rect" CutIndex="{index}" W="{fmt(width)}" '
        f'H="{fmt(height)}" Cr="{fmt(corner_radius)}">{xform(m)}</Shape>'
    )


def ellipse_shape(cut_index: int, m: Mat, radius_x: float, radius_y: float) -> str:
    """Serialize a ``<Shape Type="Ellipse">`` centered on the origin of ``m``.

    Raises:
        TypeError: If ``cut_index`` is not an ``int``.
        ValueError: If a number is NaN or infinite.
    """
    index = _cut_index_attr(cut_index, "ellipse_shape")
    return (
        f'<Shape Type="Ellipse" CutIndex="{index}" Rx="{fmt(radius_x)}" '
        f'Ry="{fmt(radius_y)}">{xform(m)}</Shape>'
    )


def path_shape(cut_index: int, m: Mat, points: Sequence[float]) -> str:
    """Serialize a ``<Shape Type="Path">`` of straight lines through ``points``.

    ``points`` is flat: ``[x0, y0, x1, y1, ...]`` in local coordinates. ``m``
    moves each vertex directly, so the written ``<XForm>`` is always identity.

    Raises:
        TypeError: If ``cut_index`` is not an ``int``.
        ValueError: If ``points`` has an odd length, or a number is NaN or
            infinite.
    """
    index = _cut_index_attr(cut_index, "path_shape")
    if len(points) % 2 != 0:
        raise ValueError(
            "path_shape: points must contain complete x/y coordinate pairs, "
            f"got {len(points)} values"
        )
    vertices: list[str] = []
    primitives: list[str] = []
    for point_index in range(len(points) // 2):
        vx, vy = apply_to_point(m, points[2 * point_index], points[2 * point_index + 1])
        vertices.append(f'<V vx="{fmt(vx)}" vy="{fmt(vy)}"/>')
        if point_index > 0:
            primitives.append(f'<P T="L" p0="{point_index - 1}" p1="{point_index}"/>')
    return (
        f'<Shape Type="Path" CutIndex="{index}">{xform(IDENTITY)}'
        f"{''.join(vertices)}{''.join(primitives)}</Shape>"
    )


def text_shape(
    cut_index: int,
    m: Mat,
    text: str,
    font: str,
    font_size_mm: float,
    *,
    letter_spacing: float = 0,
    line_spacing: float = 0,
    align: TextAlign = "left",
) -> str:
    """Serialize a ``<Shape Type="Text">``.

    LightBurn anchors text at the origin of ``m``, so ``m`` should already
    include the offset for ``align``; this only writes the matching ``Ah``
    code. A reflected ``m`` is un-mirrored so the text stays readable.

    Args:
        cut_index: Index returned when the cut setting was added.
        m: Transform that places the text anchor.
        text: The text. Line breaks are kept as ``&#10;``.
        font: Font family name as LightBurn shows it.
        font_size_mm: Text height in millimeters.
        letter_spacing: Extra space between characters, in millimeters.
        line_spacing: Extra space beyond the font's line height, in millimeters.
        align: Horizontal alignment.

    Raises:
        TypeError: If ``cut_index`` is not an ``int``.
        ValueError: If ``align`` is not ``"left"``, ``"center"`` or
            ``"right"``, or a number is NaN or infinite.
    """
    index = _cut_index_attr(cut_index, "text_shape")
    if align not in _ALIGN_CODES:
        raise ValueError(
            f"text_shape: align must be 'left', 'center' or 'right', got {align!r}"
        )
    return (
        f'<Shape Type="Text" CutIndex="{index}" Str="{escape_xml(text)}" '
        f'Font="{escape_xml(font)}" H="{fmt(font_size_mm)}" '
        f'LS="{fmt(letter_spacing)}" LnS="{fmt(line_spacing)}" '
        f'Ah="{_ALIGN_CODES[align]}" Av="1">{xform(_unmirror(m))}</Shape>'
    )


def bitmap_shape(
    cut_index: int, m: Mat, width_mm: float, height_mm: float, base64: str
) -> str:
    """Serialize a ``<Shape Type="Bitmap">`` with an embedded image.

    ``m`` places the bitmap's center, like a rectangle. A reflected ``m`` is
    un-mirrored so the image stays the right way round.

    Args:
        cut_index: Index returned when the image cut setting was added.
        m: Transform that places the bitmap's center.
        width_mm: Width in millimeters.
        height_mm: Height in millimeters.
        base64: PNG data in base64, without a ``data:`` prefix.

    Raises:
        TypeError: If ``cut_index`` is not an ``int``.
        ValueError: If a number is NaN or infinite.
    """
    index = _cut_index_attr(cut_index, "bitmap_shape")
    return (
        f'<Shape Type="Bitmap" CutIndex="{index}" W="{fmt(width_mm)}" '
        f'H="{fmt(height_mm)}" Gamma="1" Contrast="0" Brightness="0" '
        'EnhanceAmount="0" EnhanceRadius="0" EnhanceDenoise="0" File="" '
        f'SourceHash="0" Data="{escape_xml(base64)}">{xform(_unmirror(m))}</Shape>'
    )
