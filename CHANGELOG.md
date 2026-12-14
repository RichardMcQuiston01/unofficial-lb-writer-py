# CHANGELOG

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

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
