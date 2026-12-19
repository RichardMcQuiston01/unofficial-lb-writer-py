import re
from pathlib import Path

import pytest

import unofficial_lb_writer

ROOT = Path(__file__).parent.parent

# Hand-written sources must be ASCII: write other characters as escapes
# ("\N{NO-BREAK SPACE}" in Python, "\u00a0" in JavaScript), so invisible
# ones such as a no-break space or byte order mark cannot hide in a string.
# Generated fixtures are exempt.
SOURCES = sorted(
    [
        *ROOT.glob("src/**/*.py"),
        *ROOT.glob("tests/*.py"),
        *ROOT.glob("scripts/*.mjs"),
    ]
)


def test_version_is_semver() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", unofficial_lb_writer.__version__)


def test_sources_are_found() -> None:
    names = {path.name for path in SOURCES}
    assert {"__init__.py", "test_package.py", "generate_golden.mjs"} <= names


@pytest.mark.parametrize("path", SOURCES, ids=lambda path: path.name)
def test_source_is_ascii(path: Path) -> None:
    for number, line in enumerate(path.read_text("utf-8").splitlines(), 1):
        bad = [f"U+{ord(char):04X}" for char in line if not char.isascii()]
        assert not bad, f"{path.relative_to(ROOT)}:{number} has {', '.join(bad)}"
