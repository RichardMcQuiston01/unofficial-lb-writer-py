"""Affine matrix helpers for positioning shapes with LightBurn ``<XForm>``."""

import math
from typing import Final, TypeAlias

Mat: TypeAlias = tuple[float, float, float, float, float, float]
"""Row-major 2D affine matrix ``(a, b, c, d, tx, ty)``.

It matches LightBurn's ``<XForm>`` element: ``x' = a*x + c*y + tx`` and
``y' = b*x + d*y + ty``.
"""

IDENTITY: Final[Mat] = (1, 0, 0, 1, 0, 0)
"""The identity transform: no translation, rotation or scale."""


def multiply(m: Mat, n: Mat) -> Mat:
    """Compose two transforms: apply ``n`` first, then ``m``."""
    return (
        m[0] * n[0] + m[2] * n[1],
        m[1] * n[0] + m[3] * n[1],
        m[0] * n[2] + m[2] * n[3],
        m[1] * n[2] + m[3] * n[3],
        m[0] * n[4] + m[2] * n[5] + m[4],
        m[1] * n[4] + m[3] * n[5] + m[5],
    )


def translation(tx: float, ty: float) -> Mat:
    """Return a transform that moves by ``(tx, ty)``."""
    return (1, 0, 0, 1, tx, ty)


def rotation(deg: float) -> Mat:
    """Return a transform that rotates ``deg`` degrees clockwise about the origin."""
    # Same operation order as the TypeScript package. math.radians computes
    # deg * (pi / 180), which can differ from it in the last bit.
    rad = (deg * math.pi) / 180
    cos = math.cos(rad)
    sin = math.sin(rad)
    return (cos, sin, -sin, cos, 0, 0)


def flip_y_matrix(height: float) -> Mat:
    """Return a transform that mirrors the Y axis about ``height``.

    It turns Y-down content into LightBurn's Y-up space.
    """
    return (1, 0, 0, -1, 0, height)


def apply_to_point(m: Mat, x: float, y: float) -> tuple[float, float]:
    """Apply transform ``m`` to the point ``(x, y)``."""
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])
