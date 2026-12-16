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
from unofficial_lb_writer.project import (
    CutSettingSpec,
    CutType,
    ImageCutSettingSpec,
    Lbrn2Project,
    create_lbrn2_project,
)
from unofficial_lb_writer.shapes import (
    TextAlign,
    bitmap_shape,
    ellipse_shape,
    path_shape,
    rect_shape,
    text_shape,
)
from unofficial_lb_writer.xml import escape_xml, fmt, xform

__version__ = "0.1.0"

__all__ = [
    "IDENTITY",
    "CutSettingSpec",
    "CutType",
    "ImageCutSettingSpec",
    "Lbrn2Project",
    "Mat",
    "TextAlign",
    "__version__",
    "apply_to_point",
    "bitmap_shape",
    "create_lbrn2_project",
    "ellipse_shape",
    "escape_xml",
    "flip_y_matrix",
    "fmt",
    "multiply",
    "path_shape",
    "rect_shape",
    "rotation",
    "text_shape",
    "translation",
    "xform",
]
