# Implementation Plan: `unofficial-lb-writer` for Python

[Back to README](./README.md)

| [Goal](#goal) | [Source Package Summary](#source-package-summary) | [Decisions](#decisions) | [API Mapping](#api-mapping) | [Parity Traps](#parity-traps) | [Project Layout](#project-layout) | [Testing](#testing) | [Packaging and Release](#packaging-and-release) | [Phases](#phases) | [Open Questions](#open-questions) |

## Goal

Port `@richardmcquiston01/unofficial-lb-writer` (TypeScript, v0.2.4) to a
zero-dependency, fully typed Python package published to PyPI. Its output
must match the TypeScript package's byte for byte.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Source Package Summary

The TypeScript package is small (about 400 lines of source in five modules)
and has no runtime dependencies.

| TS module         | Contents                                                                                       |
| ----------------- | ---------------------------------------------------------------------------------------------- |
| `matrix.ts`       | `Mat` (6-tuple affine), `IDENTITY`, `multiply`, `translation`, `rotation`, `flipYMatrix`, `applyToPoint` |
| `xml.ts`          | `escapeXml`, `fmt` (5-decimal number format), `xform`                                          |
| `shapes.ts`       | `rectShape`, `ellipseShape`, `pathShape`, `textShape`, `bitmapShape`, `TextShapeOptions`; text and bitmap un-mirror a reflected matrix |
| `project.ts`      | `createLbrn2Project()` builder: cut settings, shapes, `toXml()`                                |
| `substitution.ts` | `assertLbrn2Format`, `extractLbrn2Tokens`, `renderLbrn2File`, `Lbrn2Variable`                  |

There are 43 vitest cases (4 matrix, 5 XML, 11 shape, 6 project, 17 substitution). All of them will be ported.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Decisions

| Topic           | Decision                                                                                                   |
| --------------- | ---------------------------------------------------------------------------------------------------------- |
| PyPI name       | `unofficial-lb-writer` (free on PyPI as of 2026-12-14). Import name `unofficial_lb_writer`.               |
| Python versions | `>=3.10` (needed for `X \| None` and `match`). CI tests 3.10 to 3.14.                                      |
| Dependencies    | None at runtime, the same as the TS package.                                                               |
| Build backend   | `hatchling`, `src/` layout, PEP 621 `pyproject.toml`, PEP 639 `license = "Apache-2.0"`.                   |
| Dev tooling     | `uv` (env and lock), `ruff` (lint and format), `mypy --strict`, `pytest` and `pytest-cov`.                 |
| Typing          | Ship `py.typed`. Annotate the full public API.                                                             |
| Naming          | `snake_case` functions and arguments, `PascalCase` classes, `UPPER_CASE` constants.                       |
| Versioning      | Start at `0.1.0` with its own SemVer. The README states the TS version it matches ("parity with TS 0.2.4"). |
| Errors          | Raise `ValueError` subclasses with descriptive messages where TS throws. Add a bool-returning check next to each `assert_*`. |

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## API Mapping

| TypeScript                                        | Python                                                                                          |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `type Mat = [n, n, n, n, n, n]`                   | `Mat: TypeAlias = tuple[float, float, float, float, float, float]` (immutable)                 |
| `IDENTITY`                                        | `IDENTITY: Final[Mat]`                                                                          |
| `multiply`, `translation`, `rotation`             | Same names, snake_case where needed                                                             |
| `flipYMatrix(height)`                             | `flip_y_matrix(height)`                                                                         |
| `applyToPoint(m, x, y)`                           | `apply_to_point(m, x, y) -> tuple[float, float]`                                                |
| `escapeXml`, `fmt`, `xform`                       | `escape_xml`, `fmt`, `xform`                                                                    |
| `rectShape(...)` and the other shape functions    | `rect_shape(...)`, `ellipse_shape`, `path_shape`, `text_shape`, `bitmap_shape`                 |
| `TextShapeOptions { letterSpacing, lineSpacing, align }` | Keyword-only args: `letter_spacing=0`, `line_spacing=0`, `align: Literal["left", "center", "right"] = "left"` |
| `CutSettingSpec`, `ImageCutSettingSpec`           | `@dataclass(frozen=True, slots=True)` classes with the same defaults                            |
| `createLbrn2Project()` returning an interface     | `Lbrn2Project` class, plus a `create_lbrn2_project()` factory for parity                       |
| `builder.addCutSetting(spec) -> number`           | `add_cut_setting(spec) -> int`. Also accepts keyword args: `add_cut_setting(name=..., type=...)` |
| `builder.toXml()`                                 | `to_xml() -> str`. Also add `write(path)`, which writes UTF-8 with no BOM.                     |
| `Lbrn2Variable { token, defaultValue? }`          | `@dataclass(frozen=True) Lbrn2Variable(token: str, default_value: str \| None = None)`           |
| `assertLbrn2Format(xml)`                          | `assert_lbrn2_format(xml) -> None` raises `Lbrn2FormatError(ValueError)`. Also add `is_lbrn2_format(xml) -> bool`. |
| `extractLbrn2Tokens(xml) -> string[]`             | `extract_lbrn2_tokens(xml) -> list[str]` (first-seen order, unique)                             |
| `renderLbrn2File(xml, variables, values)`         | `render_lbrn2_file(xml, variables: Sequence[Lbrn2Variable], values: Mapping[str, str]) -> str` |

`path_shape` raises `ValueError` for odd-length points and includes the
length in the message. `__all__` in `__init__.py` lists the same exports as
`src/index.ts`, plus the new Python-only helpers.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Parity Traps

I checked each of these against Node and CPython in this session.

1. **`fmt` rounding ties.** JS `toFixed` rounds a tie away from zero.
   Python's `format` rounds a tie to even. For example, `0.015625` gives
   `0.01563` in JS but `0.01562` in Python. Use
   `Decimal(value).quantize(Decimal("0.00001"), ROUND_HALF_UP)`.
2. **`fmt` negative zero.** JS gives `"0"` for `-0.000001`. Python gives
   `"-0.00000"`. Strip trailing zeros and the dot, then map `-0` to `0`.
3. **`fmt` on large numbers.** JS prints `1e21` as `"1e+21"`. Treat that
   range as out of scope. Raise `ValueError` for NaN and infinity, where JS
   would emit `"NaN"` and `"Infinity"`. This is a deliberate difference and
   will be documented.
4. **Raw number interpolation.** `CutIndex`, `maxPower`, `speed` and `index`
   are written with `${}`, not `fmt`. Python would write `50.0` where JS
   writes `50`. Add a private `_js_num()` helper that writes ints as ints and
   floats with `repr`, dropping a trailing `.0`.
5. **`trimStart` and the BOM.** JS `trimStart()` strips a leading `﻿`
   but Python's `str.lstrip()` does not. A file saved with a BOM would pass
   in TS and fail in Python. Strip whitespace and `﻿` explicitly.
6. **`??` in `render_lbrn2_file`.** An empty string in `values` is kept and
   does not fall back to the default. Only a missing key or `None` falls back.
7. **Single-pass substitution.** Use `re.sub` with a callable and
   `re.escape`. Values are then inserted literally, with no rescanning. Keep
   the placeholder order the same as the variable order (dicts keep it).
8. **`bool` is an `int`.** Reject `bool` for `cut_index` so that `True` is
   never written as `CutIndex="True"`.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Project Layout

```text
pyproject.toml
uv.lock
src/unofficial_lb_writer/
  __init__.py        # public exports, __version__
  py.typed
  matrix.py
  xml.py             # escape_xml, fmt, xform
  _js_number.py      # JavaScript number-to-string and toFixed rules
  shapes.py
  project.py
  substitution.py
  errors.py          # Lbrn2FormatError
tests/
  test_matrix.py  test_xml.py  test_shapes.py  test_project.py  test_substitution.py
  test_parity.py     # golden-file comparison against the TS output
  fixtures/*.json    # number, shape and substitution cases from the TS package
  fixtures/golden/   # *.lbrn2 files generated by the TS package
scripts/
  package.json         # pins the TS package the fixtures come from
  generate_fixtures.mjs  # number, shape, project and substitution cases (phases 2 to 4)
  generate_golden.mjs  # full .lbrn2 scenarios (phase 5)
.github/workflows/
  ci.yml             # ruff, mypy, pytest matrix, parity check
  publish.yml        # PyPI release
API.md  EXAMPLES.md  CHANGELOG.md  README.md  CLAUDE.md
```

The module is named `xml.py` inside the package. This is safe because
imports are absolute (`unofficial_lb_writer.xml`). Rename it to
`_xml_utils.py` if it confuses tooling.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Testing

- **Unit tests.** Port each of the 43 vitest cases one to one, with the
  same names and assertions.
- **Golden parity tests.** `scripts/generate_golden.mjs` uses the
  pinned `@richardmcquiston01/unofficial-lb-writer@0.2.4` to write 13
  scenario files. The scenarios cover each shape, a rotated and
  Y-flipped layout, escaping, multi-line text and token rendering. The
  Python tests build the same scenarios and compare them byte for byte.
- **`fmt` table test.** Node generates a JSON table of awkward numbers
  (ties, negatives, tiny values, `-0`, large values), and `fmt` must match
  every entry.
- **CI parity job.** Re-runs the generator and fails on `git diff`, so the
  fixtures never drift from the TS package.
- **ASCII sources.** Ruff rules and a test keep hand-written files ASCII,
  so invisible characters cannot hide in strings. Non-ASCII test data is
  written as `\N{...}` escapes.
- **Coverage.** Aim for 100% line and branch coverage. The package is small
  enough for that.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Packaging and Release

- **`pyproject.toml` metadata.** Description, `readme = "README.md"`,
  keywords (`lightburn`, `lbrn2`, `laser`, `cnc`), classifiers (Typing ::
  Typed, OS Independent, Python 3.10 to 3.14), and `[project.urls]` for
  Homepage, Source, Issues, Changelog and Funding (Ko-fi).
- **Version.** Single source in `__init__.py`, read with hatch
  `dynamic = ["version"]`.
- **README on PyPI.** PyPI does not resolve relative links. Make links to
  `API.md`, `EXAMPLES.md` and `donate.svg` absolute GitHub URLs, or they
  break on the project page.
- **Publish workflow.** Runs on `release: published`, mirroring the npm
  workflow:
  1. Check that the tag matches `__version__`, that it is on `main`, and
     that `CHANGELOG.md` has the version. A manual `workflow_dispatch` run
     can only publish to TestPyPI, never to PyPI.
  2. `uv build`, then `twine check dist/*`.
  3. Run the tests against the built wheel.
  4. Publish with `pypa/gh-action-pypi-publish` and **Trusted Publishing
     (OIDC)**: no API token, `id-token: write`, and a GitHub environment
     `pypi` limited to `v*` tags (required reviewers optional). Attestations are on by default.
- **First release.** Publish to TestPyPI first, using a separate
  `testpypi` environment. Then do a clean-venv install smoke test, then
  publish to PyPI.
- **One-time manual setup (owner).** Create a PyPI pending trusted publisher
  for this repo, workflow `publish.yml` and environment `pypi`. Create the
  `pypi` environment in GitHub. Do the same on TestPyPI. The steps are in
  `RELEASING.md`.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Phases

| #   | Phase                  | Work                                                                                                                                                                  | Done when                                 |
| --- | ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| 0   | Repo housekeeping      | Create the `dev` branch (it already existed). Fix the `.github/rulesets/*` copied from `html-to-lvgl`, whose required checks name LVGL jobs that will block merges here. Fix the `ROADMAP.md` typo. Add `CLAUDE.md`. | Rulesets name this repo's CI jobs         |
| 1   | Scaffold               | `pyproject.toml`, `uv` lock, ruff and mypy config, empty package, `py.typed`, CI workflow (lint, type check, test matrix, and a `CI passed` gate job)                                             | CI is green on an empty package           |
| 2   | Core modules           | `matrix.py`, `xml.py` (with the [parity traps](#parity-traps) fixes) and their ported tests                                                                             | Ported tests pass, `fmt` table matches    |
| 3   | Shapes and builder     | `shapes.py`, `project.py`, dataclass specs, `write(path)`                                                                                                              | Ported tests pass                         |
| 4   | Substitution           | `substitution.py`, `Lbrn2FormatError`, `is_lbrn2_format`                                                                                                               | Ported tests pass                         |
| 5   | Parity                 | Golden generator, fixtures, `test_parity.py`, CI parity job                                                                                                            | Byte-identical output for all scenarios   |
| 6   | Docs                   | Fill in the README (Prerequisites, Installation, Usage, Examples). Port `API.md` and `EXAMPLES.md` to Python. Start `CHANGELOG.md` (Keep a Changelog).                | Docs reviewed, links absolute             |
| 7   | Release                | `publish.yml`, Trusted Publishing setup, TestPyPI dry run, tag `v0.1.0`, GitHub release                                                                               | `pip install unofficial-lb-writer` works  |

Each phase is a `feature/<name>` branch off `dev`, merged by PR (merge
commit). Then `dev` goes to `main` before the release tag.

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

## Open Questions

Each question has a recommended default. The plan goes ahead with the
default unless you choose otherwise.

1. **Import name.** `unofficial_lb_writer` (recommended), or something
   shorter such as `lbwriter`?
2. **Minimum Python.** 3.10 (recommended), or 3.9 for wider reach? 3.9 would
   need `from __future__ import annotations` and `Optional`.
3. **Python-only extras.** Should 0.1.0 include `write(path)` and
   `is_lbrn2_format()`, or should it be strict parity, with the extras added
   in 0.2.0?
4. **Version numbering.** Independent `0.1.0` (recommended), or start at
   `0.2.4` to match the TS version?
5. **`COPYRIGHT` wording.** The file says "All rights reserved", while
   `LICENSE` is Apache-2.0. The TS repo has the same wording. Keep it, or
   align it?

[Back to Top](#implementation-plan-unofficial-lb-writer-for-python)

---

[Back to README](./README.md)
