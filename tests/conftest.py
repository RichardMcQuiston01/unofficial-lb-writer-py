import json
from pathlib import Path
from typing import Any

FIXTURES = Path(__file__).parent / "fixtures"


def load_number_cases() -> dict[str, Any]:
    """Load the cases generated from the TypeScript package.

    Rebuild them with ``npm --prefix scripts run generate``.
    """
    with (FIXTURES / "number_cases.json").open(encoding="utf-8") as file:
        cases: dict[str, Any] = json.load(file)
    return cases
