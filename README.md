# Unofficial Lightburn Exporter Library for Python

- Author: [Richard McQuiston](mailto:richard.mcquiston01@gmail.com)
- Website: https://richardmcquiston.com/

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/P1V529Z7ZP)

## Table of Contents

| [Overview](#overview) | [Getting Started](#getting-started) | [API Reference](#api-reference) | [Development](#development) | [More Information](#more-information) | [Buy Me a Coffee](#buy-me-a-coffee) | [License](#license) | [Copyright](#copyright) |

## Overview

This is an unofficial Python package that writes LightBurn project files (`.lbrn2`). LightBurn is software for laser cutters and engravers. This project is not tied to or endorsed by LightBurn Software.

The package is a low-level writer. You map your own data onto its builder. It has no runtime dependencies. It also fills in `{{token}}` placeholders in an existing `.lbrn2` file.

It is a port of the TypeScript package [@richardmcquiston01/unofficial-lb-writer](https://github.com/RichardMcQuiston01/unofficial-lb-writer). Version 0.1.0 matches TypeScript version 0.2.4. Both write the same bytes for the same input, and the tests check this.

[Back to Top](#table-of-contents)

## Getting Started

### Prerequisites

- Python 3.10 or newer

### Installation

Install it from the Python Package Index (PyPI):

```bash
pip install unofficial-lb-writer
```

To try the latest changes before they are released, install from GitHub:

```bash
pip install "git+https://github.com/RichardMcQuiston01/unofficial-lb-writer-py@dev"
```

### Usage

Create a project, add a cut setting, add a shape, and save the file.

```python
from unofficial_lb_writer import IDENTITY, create_lbrn2_project

project = create_lbrn2_project()

cut_index = project.add_cut_setting(name="Cut", type="Cut", max_power=80, speed=10)

project.add_rect(cut_index, IDENTITY, 20, 10, 0)

project.write("rectangle.lbrn2")
```

Open `rectangle.lbrn2` in LightBurn. To get the text instead of a file, call `project.to_xml()`.

Each cut setting returns an index. Shapes use that index to pick their layer. The package keeps cut settings in the order you add them. It does not remove duplicates. Each shape is placed with a matrix, which is LightBurn's own `<XForm>` format.

To fill in an existing template, use the template functions:

```python
from pathlib import Path

from unofficial_lb_writer import (
    Lbrn2Variable,
    assert_lbrn2_format,
    extract_lbrn2_tokens,
    render_lbrn2_file,
)

xml = Path("name-tag.lbrn2").read_bytes().decode("utf-8")

assert_lbrn2_format(xml)  # raises Lbrn2FormatError if it is not a .lbrn2 file

tokens = extract_lbrn2_tokens(xml)  # ['FirstName', 'LastName', 'Event', 'Date']

output = render_lbrn2_file(
    xml,
    [Lbrn2Variable("FirstName", default_value="Guest"), Lbrn2Variable("LastName")],
    {"FirstName": "Jane", "LastName": "Smith"},
)
Path("jane.lbrn2").write_bytes(output.encode("utf-8"))
```

Values go in as plain text. They are not escaped for XML. If a value may contain `&`, `<`, `>`, or `"`, pass it through `escape_xml` first.

### Examples

See [EXAMPLES.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/EXAMPLES.md) for more examples. They cover moving and turning shapes, using many layers, adding images, laying out a badge, and filling in templates.

[Back to Top](#table-of-contents)

## API Reference

See [API.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/API.md) for every function and class. It also lists the few places where the Python package differs from the TypeScript one.

[Back to Top](#table-of-contents)

## Development

You need [uv](https://docs.astral.sh/uv/). Install the packages, then run the checks:

```bash
uv sync
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest --cov
uv build
```

The tests compare the output with files made by the TypeScript package. To make those files again, you need Node.js 20 or newer:

```bash
npm --prefix scripts ci
npm --prefix scripts run generate
```

[Back to Top](#table-of-contents)

## More Information

- [CHANGELOG.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/CHANGELOG.md) lists the changes in each version.
- [ROADMAP.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/ROADMAP.md) shows the status of each phase.
- [RELEASING.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/RELEASING.md) is the checklist for publishing a new version.
- [PLAN.md](https://github.com/RichardMcQuiston01/unofficial-lb-writer-py/blob/main/PLAN.md) explains how the port was planned and how it stays in step with TypeScript.

[Back to Top](#table-of-contents)

## Buy Me a Coffee

If this app, code, or repository has helped you or someone you know, please consider donating. I appreciate any help to offset the costs of development and/or AI Credits.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/P1V529Z7ZP)

[Back to Top](#table-of-contents)

## License

Apache 2

[Back to Top](#table-of-contents)

## Copyright

(c)2026 Richard McQuiston. All rights reserved.

[Back to Top](#table-of-contents)
