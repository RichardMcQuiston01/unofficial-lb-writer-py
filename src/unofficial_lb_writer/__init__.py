"""Write LightBurn-compatible ``.lbrn2`` project files.

An unofficial Python port of the TypeScript package
``@richardmcquiston01/unofficial-lb-writer``.
"""

from unofficial_lb_writer.matrix import (
    IDENTITY,
    Mat,
    apply_to_point,
    flip_y_matrix,
    multiply,
    rotation,
    translation,
)
from unofficial_lb_writer.xml import escape_xml, fmt, xform

__version__ = "0.1.0"

__all__ = [
    "IDENTITY",
    "Mat",
    "__version__",
    "apply_to_point",
    "escape_xml",
    "flip_y_matrix",
    "fmt",
    "multiply",
    "rotation",
    "translation",
    "xform",
]
