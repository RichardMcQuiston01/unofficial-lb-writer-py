"""Run every Python example in the docs, so they cannot go out of date."""

import re
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
DOCS = ("README.md", "EXAMPLES.md", "API.md")
_BLOCK = re.compile(r"^```python\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# A 1x1 PNG, for the examples that read "logo.png".
_PNG_1X1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c63f8cfc0f01f0005000201a5f6e45a"
    "0000000049454e44ae426082"
)

EXAMPLES = [
    pytest.param(code, id=f"{doc}-{number}")
    for doc in DOCS
    for number, code in enumerate(_BLOCK.findall((ROOT / doc).read_text("utf-8")), 1)
]


def test_docs_have_examples() -> None:
    assert len(EXAMPLES) >= 8


@pytest.mark.parametrize("code", EXAMPLES)
def test_example_runs(
    code: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "logo.png").write_bytes(_PNG_1X1)
    shutil.copy(
        ROOT / "tests" / "fixtures" / "golden" / "template.lbrn2",
        tmp_path / "name-tag.lbrn2",
    )
    monkeypatch.chdir(tmp_path)
    exec(compile(code, "<doc example>", "exec"), {"__name__": "__doc_example__"})


def test_readme_links_are_absolute() -> None:
    # PyPI shows the README but cannot follow links to other files in the repo.
    readme = (ROOT / "README.md").read_text("utf-8")
    relative = re.findall(r"\]\((?!https?://|mailto:|#)([^)]+)\)", readme)
    assert relative == []
