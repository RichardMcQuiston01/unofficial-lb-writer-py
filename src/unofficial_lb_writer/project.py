"""A stateful builder for whole ``.lbrn2`` projects."""

import os
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TypeAlias

from unofficial_lb_writer._js_number import js_number_to_string
from unofficial_lb_writer.matrix import Mat
from unofficial_lb_writer.shapes import (
    TextAlign,
    bitmap_shape,
    ellipse_shape,
    path_shape,
    rect_shape,
    text_shape,
)
from unofficial_lb_writer.xml import escape_xml

CutType: TypeAlias = Literal["Cut", "Scan"]
"""LightBurn operation: ``Cut`` follows the line, ``Scan`` fills or engraves."""

_XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>'
_PROJECT_OPEN = (
    '<LightBurnProject AppVersion="1.4.00" FormatVersion="0" MaterialHeight="0" '
    'MirrorX="False" MirrorY="False">'
)
_PROJECT_CLOSE = "</LightBurnProject>"


@dataclass(frozen=True, slots=True)
class CutSettingSpec:
    """A vector layer for :meth:`Lbrn2Project.add_cut_setting`."""

    name: str
    type: CutType
    max_power: float
    speed: float


@dataclass(frozen=True, slots=True)
class ImageCutSettingSpec:
    """An image layer for :meth:`Lbrn2Project.add_image_cut_setting`."""

    name: str = "Image"
    max_power: float = 20
    speed: float = 100
    dither_mode: str = "stucki"


def _number(value: float, operation: str, field: str) -> str:
    """Write ``value`` as JavaScript would, naming the field on failure.

    The TypeScript package interpolates these numbers directly instead of
    calling ``fmt``, so ``50`` stays ``50`` and ``50.123456`` keeps its digits.

    Raises:
        TypeError: If ``value`` is a ``bool`` or not a number.
        ValueError: If ``value`` is NaN or infinite.
    """
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"{operation}: {field} must be a number, got {value!r}")
    try:
        return js_number_to_string(value)
    except ValueError as error:
        raise ValueError(f"{operation}: {field} {error}") from error


class Lbrn2Project:
    """Builds a ``.lbrn2`` project step by step.

    Register cut settings first: each ``add_*cut_setting`` call returns the
    index that shapes pass as ``cut_index``. Then add shapes and serialize
    with :meth:`to_xml` or :meth:`write`.

    Settings keep the order they were added in, with no deduplication. If you
    need a specific order (for example engrave before cut), add them in that
    order.
    """

    def __init__(self) -> None:
        """Create an empty project."""
        self._cut_settings: list[str] = []
        self._shapes: list[str] = []

    def add_cut_setting(
        self,
        spec: CutSettingSpec | None = None,
        /,
        *,
        name: str | None = None,
        type: CutType | None = None,
        max_power: float | None = None,
        speed: float | None = None,
    ) -> int:
        """Register a vector ``<CutSetting>`` and return its index.

        Pass either a :class:`CutSettingSpec` or all four keyword arguments.

        Raises:
            TypeError: If both or neither forms are given, a keyword is
                missing, or a number has the wrong type.
            ValueError: If ``type`` is not ``"Cut"`` or ``"Scan"``, or a number
                is NaN or infinite.
        """
        keywords = {"name": name, "type": type, "max_power": max_power, "speed": speed}
        if spec is None:
            missing = [key for key, value in keywords.items() if value is None]
            if missing:
                raise TypeError(
                    "add_cut_setting: pass a CutSettingSpec or every keyword; "
                    f"missing {', '.join(missing)}"
                )
            assert name is not None and type is not None
            assert max_power is not None and speed is not None
            spec = CutSettingSpec(name, type, max_power, speed)
        elif any(value is not None for value in keywords.values()):
            raise TypeError(
                "add_cut_setting: pass a CutSettingSpec or keywords, not both"
            )
        if spec.type not in ("Cut", "Scan"):
            raise ValueError(
                f"add_cut_setting: type must be 'Cut' or 'Scan', got {spec.type!r}"
            )

        operation = "add_cut_setting"
        index = len(self._cut_settings)
        self._cut_settings.append(
            f'<CutSetting type="{spec.type}">\n'
            f'<index Value="{index}"/>\n'
            f'<name Value="{escape_xml(spec.name)}"/>\n'
            f'<maxPower Value="{_number(spec.max_power, operation, "max_power")}"/>\n'
            f'<speed Value="{_number(spec.speed, operation, "speed")}"/>\n'
            "</CutSetting>"
        )
        return index

    def add_image_cut_setting(
        self,
        spec: ImageCutSettingSpec | None = None,
        /,
        *,
        name: str | None = None,
        max_power: float | None = None,
        speed: float | None = None,
        dither_mode: str | None = None,
    ) -> int:
        """Register an image ``<CutSetting_Img>`` and return its index.

        Pass an :class:`ImageCutSettingSpec`, or keywords for the fields to
        change. The defaults are ``Image``, power 20, speed 100 and the
        ``stucki`` dither.

        Raises:
            TypeError: If both a spec and keywords are given, or a number has
                the wrong type.
            ValueError: If a number is NaN or infinite.
        """
        keywords = (name, max_power, speed, dither_mode)
        if spec is None:
            defaults = ImageCutSettingSpec()
            spec = ImageCutSettingSpec(
                name=defaults.name if name is None else name,
                max_power=defaults.max_power if max_power is None else max_power,
                speed=defaults.speed if speed is None else speed,
                dither_mode=(
                    defaults.dither_mode if dither_mode is None else dither_mode
                ),
            )
        elif any(value is not None for value in keywords):
            raise TypeError(
                "add_image_cut_setting: pass an ImageCutSettingSpec or keywords, "
                "not both"
            )

        operation = "add_image_cut_setting"
        index = len(self._cut_settings)
        self._cut_settings.append(
            '<CutSetting_Img type="Image">\n'
            f'<index Value="{index}"/>\n'
            f'<name Value="{escape_xml(spec.name)}"/>\n'
            f'<maxPower Value="{_number(spec.max_power, operation, "max_power")}"/>\n'
            f'<speed Value="{_number(spec.speed, operation, "speed")}"/>\n'
            f'<ditherMode Value="{escape_xml(spec.dither_mode)}"/>\n'
            "</CutSetting_Img>"
        )
        return index

    def add_rect(
        self, cut_index: int, m: Mat, width: float, height: float, corner_radius: float
    ) -> None:
        """Add a rectangle centered on the origin of ``m``."""
        self._shapes.append(rect_shape(cut_index, m, width, height, corner_radius))

    def add_ellipse(
        self, cut_index: int, m: Mat, radius_x: float, radius_y: float
    ) -> None:
        """Add an ellipse centered on the origin of ``m``."""
        self._shapes.append(ellipse_shape(cut_index, m, radius_x, radius_y))

    def add_path(self, cut_index: int, m: Mat, points: Sequence[float]) -> None:
        """Add a path of straight lines through ``[x0, y0, x1, y1, ...]``."""
        self._shapes.append(path_shape(cut_index, m, points))

    def add_text(
        self,
        cut_index: int,
        m: Mat,
        text: str,
        font: str,
        font_size_mm: float,
        *,
        letter_spacing: float = 0,
        line_spacing: float = 0,
        align: TextAlign = "left",
    ) -> None:
        """Add text anchored at the origin of ``m``. See :func:`text_shape`."""
        self._shapes.append(
            text_shape(
                cut_index,
                m,
                text,
                font,
                font_size_mm,
                letter_spacing=letter_spacing,
                line_spacing=line_spacing,
                align=align,
            )
        )

    def add_bitmap(
        self, cut_index: int, m: Mat, width_mm: float, height_mm: float, base64: str
    ) -> None:
        """Add an embedded PNG centered on the origin of ``m``.

        ``base64`` is the PNG data without a ``data:`` prefix.
        """
        self._shapes.append(bitmap_shape(cut_index, m, width_mm, height_mm, base64))

    def to_xml(self) -> str:
        """Return the project as ``.lbrn2`` XML text."""
        return "\n".join(
            [
                _XML_DECLARATION,
                _PROJECT_OPEN,
                *self._cut_settings,
                *self._shapes,
                _PROJECT_CLOSE,
            ]
        )

    def write(self, path: str | os.PathLike[str]) -> Path:
        r"""Write the project to ``path`` and return the path written.

        The file is UTF-8 without a byte order mark, with ``\n`` line endings
        on every platform, exactly as :meth:`to_xml` returns it.

        Raises:
            OSError: If the file cannot be written.
        """
        target = Path(path)
        target.write_bytes(self.to_xml().encode("utf-8"))
        return target


def create_lbrn2_project() -> Lbrn2Project:
    """Create an empty project builder (the TypeScript factory's name)."""
    return Lbrn2Project()
