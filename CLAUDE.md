# CLAUDE.md

This file guides Claude Code when it works in this repository.

## Project Overview

`unofficial-lb-writer` (import name `unofficial_lb_writer`) is a Python port
of the TypeScript package `@richardmcquiston01/unofficial-lb-writer`
(https://github.com/RichardMcQuiston01/unofficial-lb-writer). It writes
LightBurn `.lbrn2` project files and fills `{{token}}` placeholders in
existing ones. It will be published to PyPI.

The output must match the TypeScript package byte for byte. The TS version
this port targets is **0.2.4**. `PLAN.md` has the API mapping, the known
JS/Python differences ("Parity Traps") and the phases. `ROADMAP.md` tracks
which phase is in progress.

## Decisions

- Python `>=3.10`, no runtime dependencies, `src/` layout, `py.typed`.
- Tooling: `hatchling`, `uv`, `ruff` (lint and format), `mypy --strict`,
  `pytest`.
- Versioning: independent SemVer, starting at `0.1.0`. The README names the
  TS version it matches.
- `write(path)` and `is_lbrn2_format()` are Python-only additions in 0.1.0.
  Everything else mirrors the TS API in `snake_case`.
- Functions raise `ValueError` subclasses with messages that name the
  operation and the bad value, where the TS package throws. A value of the
  wrong type (for example `True` as a cut index) raises `TypeError`.

## Commands

```bash
uv sync                       # create .venv with dev dependencies
uv run ruff check             # lint
uv run ruff format            # format
uv run mypy                   # strict type check of src and tests
uv run pytest --cov           # tests; coverage must stay at 100%
uv build                      # sdist and wheel into dist/
```

To rebuild `tests/fixtures/*.json` from the pinned TypeScript package
(Node 20 or later):

```bash
npm --prefix scripts ci
npm --prefix scripts run generate
```

This writes the JSON cases and the golden `.lbrn2` files in
`tests/fixtures/golden/`. A new golden scenario needs a matching builder in
`tests/test_parity.py`. Never edit fixture files by hand: they are the
reference output. CI regenerates them and fails if anything changed.

CI (`.github/workflows/ci.yml`) runs the same commands.
`.github/workflows/publish.yml` publishes a GitHub release to PyPI;
`RELEASING.md` has the steps. Actions are
pinned to commit SHAs with the version in a comment.

## Repository Conventions

- Source files are ASCII. Write other characters as escapes
  (`"\N{HOT BEVERAGE}"` in Python, `'\u2615'` in JavaScript).
  `tests/test_package.py` enforces this.
- Style: follow the `python-style` skill (PEP 8, ruff, 88 columns, full type
  annotations, docstrings on public API).
- Tests live in `tests/` as `test_<module>.py`. Each TS vitest case has a
  matching pytest case.
- Update `CHANGELOG.md` with every change and `README.md` with every feature
  change. Usage examples go in `EXAMPLES.md`; the API reference goes in
  `API.md`.
- README links must be absolute GitHub URLs, because PyPI does not resolve
  relative links.
- Branches follow the `git-workflow` skill: `feature/<name>` off `dev`, PR to
  `dev`, then `dev` to `main`. Merge commits only. Conventional Commits.
- `.github/rulesets/main-branch.json` requires a status check named exactly
  `CI passed`. The CI workflow must keep a gate job with that name, which
  needs every other job, so that adding or renaming jobs never changes the
  required check.
