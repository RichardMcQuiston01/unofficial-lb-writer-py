# CHANGELOG

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- `RELEASING.md` explains that `publish.yml` must be on `main` before the
  first TestPyPI dry run, because GitHub only lists workflows from the
  default branch.
- `ROADMAP.md` marks phase 7 done: 0.1.0 is on PyPI.

## [0.1.0] - 2026-12-19

First release. It matches version 0.2.4 of the TypeScript package
`@richardmcquiston01/unofficial-lb-writer` byte for byte.

### Added

- Publish workflow (`.github/workflows/publish.yml`): a published GitHub
  release uploads to PyPI, and a manual run uploads to TestPyPI. It uses
  Trusted Publishing, so no API token is stored. Before it builds, it checks
  that the tag is `v` plus the package version, that the tag is on `main`,
  and that this changelog has a section for the version. It runs the full
  test suite against the built wheel before uploading.
- `RELEASING.md`, the release checklist.
- Docs: the README now has an overview, prerequisites, installation, usage
  and development steps. `API.md` lists every function and class and the
  differences from TypeScript. `EXAMPLES.md` has six examples, including a
  badge laid out from the top left and a filled-in template. README links
  are absolute, so they work on PyPI.
- `tests/test_docs.py` runs every Python example in the docs and checks
  that the README has no relative links. `ruff format` also formats the
  examples.
- Golden parity tests: `scripts/generate_golden.mjs` builds 13 whole
  projects with the TypeScript package (name badge, rotated design with a
  mirrored bitmap, escaping, number edge cases, a filled-in template and
  more), and `tests/test_parity.py` builds the same projects in Python and
  compares them byte for byte, including a file saved with `write()`.
- CI job "Fixtures match TypeScript": it regenerates every fixture from the
  pinned TypeScript package and fails if any file changed. The `CI passed`
  gate now needs it.
- Source files must be ASCII. Ruff now flags non-ASCII names, bidirectional
  overrides and unescaped control or zero-width characters, and a test
  fails on any other non-ASCII character in `src`, `tests` or `scripts`.
  Generated fixtures are exempt.
- `.gitattributes` keeps `.lbrn2` files byte for byte on every platform.
- `substitution` module: `assert_lbrn2_format`, `extract_lbrn2_tokens`,
  `render_lbrn2_file` and the `Lbrn2Variable` dataclass, ported from the
  TypeScript package, plus the Python-only `is_lbrn2_format()`, which
  returns a `bool`.
- `Lbrn2FormatError`, a `ValueError` subclass raised by
  `assert_lbrn2_format`. Its message also shows how the document starts.
- The format check skips exactly the whitespace JavaScript's `trimStart()`
  does, so a file that starts with a byte order mark passes, as in
  TypeScript. Python's own whitespace rules would reject it.
- Substitution fixtures from the TypeScript package: 23 format checks,
  6 token extractions and 12 renders, matched exactly.
- The substitution functions raise `TypeError` for `bytes` (with a hint
  to decode them) and for non-`str` values.
- `shapes` module: `rect_shape`, `ellipse_shape`, `path_shape`, `text_shape`
  and `bitmap_shape`. Text and bitmaps un-mirror a reflected transform so
  they stay readable. Text options are keyword-only arguments
  (`letter_spacing`, `line_spacing`, `align`).
- `Lbrn2Project` builder and the `create_lbrn2_project()` factory, with
  `CutSettingSpec` and `ImageCutSettingSpec` dataclasses. The
  `add_*cut_setting` methods take a spec or keyword arguments.
- `Lbrn2Project.write(path)` (Python only): writes UTF-8 without a BOM and
  with `\n` line endings on every platform, and returns the path.
- Shape and project fixtures from the TypeScript package: 66 shapes under
  six transforms (including reflected ones) and a full nine-step project,
  matched byte for byte.
- Input checks the TypeScript package does not make: a `bool` or non-`int`
  cut index and a non-numeric power or speed raise `TypeError`; an unknown
  `align` or cut type raises `ValueError`. These stop Python values such as
  `True` or `50.0` from being written as `True` or `50.0`.
- `matrix` module: `Mat`, `IDENTITY`, `multiply`, `translation`,
  `rotation`, `flip_y_matrix` and `apply_to_point`, ported from the
  TypeScript package.
- `xml` module: `escape_xml`, `fmt` and `xform`. `fmt` matches JavaScript's
  `Number(value.toFixed(5)).toString()` exactly: a tie rounds away from
  zero (`0.015625` gives `0.01563`), negative zero is written as `0`, and
  large values follow JavaScript's digits and exponent notation. It raises
  `ValueError` for NaN and infinity, which JavaScript would write as text
  that LightBurn cannot read.
- Parity fixtures generated from the published TypeScript package
  (`scripts/generate_number_cases.mjs`): 248 `fmt` inputs, 1,087 rotations,
  79 composed transforms and 11 `escapeXml` strings, all matched byte for
  byte.
- Project scaffold: `pyproject.toml` (hatchling, version read from
  `__init__.py`), `uv.lock`, ruff, mypy strict, pytest with 100% branch
  coverage, and an empty typed package (`py.typed`).
- CI workflow: lint and type check, tests on Python 3.10 to 3.14, a
  package build with `twine check` and a wheel import test, and the
  `CI passed` gate job that the `main` ruleset requires.
- `.coderabbit.yaml` so CodeRabbit also reviews PRs into `dev` and
  `staging`.
- `PLAN.md`, the plan for porting the TypeScript package to Python.
- `ROADMAP.md` phase tracker, which replaces the empty placeholder.
- `CLAUDE.md` with the project overview, decisions and conventions.

### Changed

- `.github/rulesets/*.json` no longer carry the IDs and source of the
  `html-to-lvgl` repo they were copied from. The `main` ruleset now requires
  this repo's single `CI passed` check instead of four LVGL checks that never
  run here.
