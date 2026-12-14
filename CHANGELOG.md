# CHANGELOG

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `PLAN.md`, the plan for porting the TypeScript package to Python.
- `ROADMAP.md` phase tracker, which replaces the empty placeholder.
- `CLAUDE.md` with the project overview, decisions and conventions.

### Changed

- `.github/rulesets/*.json` no longer carry the IDs and source of the
  `html-to-lvgl` repo they were copied from. The `main` ruleset now requires
  this repo's single `CI passed` check instead of four LVGL checks that never
  run here.
