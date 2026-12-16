# CHANGELOG

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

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
