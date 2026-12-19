# API Reference

[Back to README](./README.md)

| [Project Builder](#project-builder) | [Matrix Helpers](#matrix-helpers) | [Template Functions](#template-functions) | [Errors](#errors) | [Lower-Level Functions](#lower-level-functions) | [Differences From TypeScript](#differences-from-typescript) |

## Project Builder

`create_lbrn2_project()` returns an empty `Lbrn2Project`. You can also call `Lbrn2Project()` directly. It has these methods:

| Method | Description |
| --- | --- |
| `add_cut_setting(spec=None, /, *, name, type, max_power, speed)` | Adds a vector layer. `type` is `"Cut"` or `"Scan"`. Pass a `CutSettingSpec` or all four keywords. |
| `add_image_cut_setting(spec=None, /, *, name, max_power, speed, dither_mode)` | Adds an image layer. Pass an `ImageCutSettingSpec`, or keywords for the fields to change. Defaults: `"Image"`, 20, 100, `"stucki"`. |
| `add_rect(cut_index, m, width, height, corner_radius)` | Adds a rectangle centered on the origin of `m`. |
| `add_ellipse(cut_index, m, radius_x, radius_y)` | Adds an ellipse centered on the origin of `m`. |
| `add_path(cut_index, m, points)` | Adds straight lines through `[x0, y0, x1, y1, ...]`. |
| `add_text(cut_index, m, text, font, font_size_mm, *, letter_spacing=0, line_spacing=0, align="left")` | Adds text. `align` is `"left"`, `"center"`, or `"right"`. |
| `add_bitmap(cut_index, m, width_mm, height_mm, base64)` | Adds an embedded PNG. Pass base64 text with no `data:` prefix. |
| `to_xml()` | Returns the project as `.lbrn2` XML text. |
| `write(path)` | Saves the project as UTF-8 with `\n` line endings, and returns the path as a `Path`. |

Both `add_*cut_setting` methods return the index that shapes use as `cut_index`. Sizes and positions are in millimeters.

`CutSettingSpec(name, type, max_power, speed)` and `ImageCutSettingSpec(name="Image", max_power=20, speed=100, dither_mode="stucki")` are frozen dataclasses. `CutType` is the type `Literal["Cut", "Scan"]`, and `TextAlign` is `Literal["left", "center", "right"]`.

[Back to Top](#api-reference)

## Matrix Helpers

`Mat` is a tuple of six numbers, `(a, b, c, d, tx, ty)`. It is an affine matrix in LightBurn's `<XForm>` order.

| Name | Description |
| --- | --- |
| `IDENTITY` | No move, turn, or scale. |
| `multiply(m, n)` | Applies `n` first, then `m`. |
| `translation(tx, ty)` | Moves a shape, in millimeters. |
| `rotation(deg)` | Turns a shape around the origin by `deg` degrees. |
| `flip_y_matrix(height)` | Turns a Y-down layout of the given height into LightBurn's Y-up layout. |
| `apply_to_point(m, x, y)` | Moves one point with a matrix and returns `(x, y)`. |

[Back to Top](#api-reference)

## Template Functions

These work on the raw XML text of an existing `.lbrn2` file. A `.lbrn2` file is plain XML, not a ZIP archive.

| Name | Description |
| --- | --- |
| `assert_lbrn2_format(xml_content)` | Raises `Lbrn2FormatError` unless the root element is `<LightBurnProject>`. |
| `is_lbrn2_format(xml_content)` | Returns `True` or `False` for the same check. |
| `extract_lbrn2_tokens(xml_content)` | Returns each `{{token}}` name found, once, in the order found. |
| `render_lbrn2_file(xml_content, variables, values)` | Replaces tokens and returns the new text. |
| `Lbrn2Variable(token, default_value=None)` | A token to replace, such as `"LastName"` for `{{LastName}}`. |

`render_lbrn2_file` uses the value in `values`, then `default_value`, then an empty string. It replaces everything in one pass and inserts values as plain text. A value that holds another `{{token}}` is not replaced again. Placeholders with no matching variable stay as they are.

Values are not escaped for XML. Pass them through `escape_xml` first if they may contain `&`, `<`, `>`, or `"`. LightBurn draws its own fonts from the stored text, so there is no outline data to rebuild.

`assert_lbrn2_format` is a quick check of the root element. It is not full XML validation. It skips any leading whitespace and a byte order mark, as the TypeScript package does.

[Back to Top](#api-reference)

## Errors

| Error | Raised when |
| --- | --- |
| `Lbrn2FormatError` | `assert_lbrn2_format` gets text that is not a `.lbrn2` file. It is a subclass of `ValueError`. |
| `ValueError` | A value is wrong. Examples: a cut type other than `"Cut"` or `"Scan"`, an unknown `align`, an odd number of path points, or a number that is NaN (not a number) or infinite. |
| `TypeError` | A value has the wrong type. Examples: `True` or `1.0` as a cut index, `bytes` instead of `str` for XML text, or both a spec and keywords for a cut setting. |

Every message names the function and the bad value.

[Back to Top](#api-reference)

## Lower-Level Functions

You can build the XML yourself with `rect_shape`, `ellipse_shape`, `path_shape`, `text_shape`, and `bitmap_shape`. Each one takes the same arguments as the matching `add_*` method and returns one `<Shape>` element as text.

The package also exports these helpers:

| Name | Description |
| --- | --- |
| `escape_xml(value)` | Escapes text for an XML attribute. Line breaks become `&#10;`. |
| `fmt(value)` | Writes a number with at most 5 decimals and no extra zeros, as LightBurn expects. |
| `xform(m)` | Writes a matrix as an `<XForm>` element. |

[Back to Top](#api-reference)

## Differences From TypeScript

The Python package writes the same bytes as TypeScript version 0.2.4. Names use `snake_case`, so `addRect` becomes `add_rect`. These are the other differences:

- `Lbrn2Project.write(path)` and `is_lbrn2_format()` exist only in Python.
- Text options are keyword arguments, such as `align="center"`, not an options object.
- Cut settings take a dataclass or keyword arguments, not an object.
- Python checks some values that TypeScript does not. A `bool` or non-`int` cut index raises `TypeError`, because `True` would be written as `True`. NaN and infinite numbers raise `ValueError`, because LightBurn cannot read them.

[Back to Top](#api-reference)

---

[Back to README](./README.md)
