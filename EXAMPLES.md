# Examples

[Back to README](./README.md)

| [A Minimal Project](#a-minimal-project) | [Placing and Rotating a Shape](#placing-and-rotating-a-shape) | [Many Layers](#many-layers) | [Embedding an Image](#embedding-an-image) | [Laying Out a Badge](#laying-out-a-badge) | [Filling In a Template](#filling-in-a-template) |

## A Minimal Project

One rectangle on one cut layer, saved to a file.

```python
from unofficial_lb_writer import IDENTITY, create_lbrn2_project

project = create_lbrn2_project()

cut_index = project.add_cut_setting(name="Cut", type="Cut", max_power=80, speed=10)

project.add_rect(cut_index, IDENTITY, 20, 10, 0)

project.write("rectangle.lbrn2")
```

`write()` saves UTF-8 text with `\n` line endings on every system. It returns the path it wrote.

[Back to Top](#examples)

## Placing and Rotating a Shape

Shapes are placed with LightBurn's own `<XForm>` matrices. Build one from the matrix helpers. First move to a spot on the bed. Then rotate. Rectangles, ellipses, and images are centered on the origin, so move to the shape's own center last.

```python
from unofficial_lb_writer import create_lbrn2_project, multiply, rotation, translation

project = create_lbrn2_project()
cut_index = project.add_cut_setting(
    name="Engrave", type="Scan", max_power=50, speed=300
)

width = 20
height = 10
m = multiply(
    translation(50, 25),  # spot on the bed, in millimeters
    multiply(rotation(45), translation(width / 2, height / 2)),
)

project.add_rect(cut_index, m, width, height, 0)
```

`multiply(m, n)` applies `n` first, then `m`.

[Back to Top](#examples)

## Many Layers

Each call to `add_cut_setting` adds a layer and returns its index. Call it once for each operation. Then pass that index to every shape on that layer.

```python
from unofficial_lb_writer import IDENTITY, CutSettingSpec, create_lbrn2_project

project = create_lbrn2_project()

engrave_index = project.add_cut_setting(
    name="Engrave", type="Scan", max_power=50, speed=300
)
cut_index = project.add_cut_setting(
    CutSettingSpec(name="Cut", type="Cut", max_power=80, speed=10)
)

project.add_text(engrave_index, IDENTITY, "Hello", "Arial", 10, align="center")
project.add_ellipse(cut_index, IDENTITY, 15, 15)

xml = project.to_xml()
```

A cut setting takes keyword arguments or a `CutSettingSpec`. Use a spec when you keep layer settings in a list or a config file.

[Back to Top](#examples)

## Embedding an Image

Image layers use `add_image_cut_setting`. With no arguments, it uses the name `Image`, power 20, speed 100, and the `stucki` dither mode.

```python
import base64
from pathlib import Path

from unofficial_lb_writer import IDENTITY, create_lbrn2_project

project = create_lbrn2_project()
image_index = project.add_image_cut_setting(max_power=25, dither_mode="jarvis")

png_base64 = base64.b64encode(Path("logo.png").read_bytes()).decode("ascii")
project.add_bitmap(image_index, IDENTITY, 100, 50, png_base64)

project.write("logo.lbrn2")
```

Pass only the base64 text. Do not add a `data:image/png;base64,` prefix.

[Back to Top](#examples)

## Laying Out a Badge

Many apps measure from the top left, with Y going down. LightBurn measures from the bottom left, with Y going up. `flip_y_matrix(height)` converts one to the other. Put it first in every matrix.

```python
from unofficial_lb_writer import (
    Mat,
    create_lbrn2_project,
    flip_y_matrix,
    multiply,
    translation,
)

BED_HEIGHT = 200
bed = flip_y_matrix(BED_HEIGHT)


def at(x: float, y: float) -> Mat:
    """Place a shape at (x, y), measured from the top left of the bed."""
    return multiply(bed, translation(x, y))


project = create_lbrn2_project()
engrave = project.add_cut_setting(name="Engrave", type="Scan", max_power=35, speed=400)
cut = project.add_cut_setting(name="Cut", type="Cut", max_power=90, speed=8)

project.add_rect(cut, at(48, 35.5), 76, 51, 4)  # outline with round corners
project.add_ellipse(cut, at(16, 16), 2.5, 2.5)  # hole for a clip
project.add_text(
    engrave,
    at(48, 32),
    "Jane Smith\nStaff",
    "Montserrat",
    7.5,
    align="center",
    line_spacing=1.2,
)

project.write("badge.lbrn2")
```

Text and images stay readable under a flipped matrix. The package un-mirrors them for you.

[Back to Top](#examples)

## Filling In a Template

A template is a `.lbrn2` file with `{{token}}` placeholders in its text. These functions work on the raw XML text. They do not use the builder.

```python
from pathlib import Path

from unofficial_lb_writer import (
    IDENTITY,
    Lbrn2FormatError,
    Lbrn2Variable,
    create_lbrn2_project,
    escape_xml,
    extract_lbrn2_tokens,
    is_lbrn2_format,
    render_lbrn2_file,
)

# Make a template. Usually you would design it in LightBurn instead.
template = create_lbrn2_project()
engrave = template.add_cut_setting(name="Engrave", type="Scan", max_power=30, speed=300)
template.add_text(engrave, IDENTITY, "{{FirstName}} {{LastName}}", "Arial", 8)
template.write("name-tag.lbrn2")

# Read bytes and decode them, so the line endings stay as they are.
xml = Path("name-tag.lbrn2").read_bytes().decode("utf-8")

if not is_lbrn2_format(xml):
    raise Lbrn2FormatError("name-tag.lbrn2 is not a LightBurn project")

print(extract_lbrn2_tokens(xml))  # ['FirstName', 'LastName']

output = render_lbrn2_file(
    xml,
    [Lbrn2Variable("FirstName", default_value="Guest"), Lbrn2Variable("LastName")],
    {"LastName": escape_xml("O'Brien & Sons")},
)
Path("guest.lbrn2").write_bytes(output.encode("utf-8"))
```

Here `FirstName` has no value, so it uses its default, `Guest`. A token with no value and no default becomes an empty string. A placeholder with no matching variable stays as it is.

Values go in as plain text. Escape any value that may contain `&`, `<`, `>`, or `"` with `escape_xml`, as above. Otherwise LightBurn may not open the file.

Use `assert_lbrn2_format(xml)` instead of `is_lbrn2_format` if you want the package to raise the error for you.

[Back to Top](#examples)

---

[Back to README](./README.md)
