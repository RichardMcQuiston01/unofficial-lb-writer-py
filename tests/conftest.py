import json
from pathlib import Path
from typing import Any

FIXTURES = Path(__file__).parent / "fixtures"


def _load(name: str) -> dict[str, Any]:
    with (FIXTURES / name).open(encoding="utf-8") as file:
        cases: dict[str, Any] = json.load(file)
    return cases


def load_number_cases() -> dict[str, Any]:
    """Load the number cases generated from the TypeScript package.

    Rebuild them with ``npm --prefix scripts run generate``.
    """
    return _load("number_cases.json")


def load_shape_cases() -> dict[str, Any]:
    """Load the shape and project cases generated from the TypeScript package."""
    return _load("shape_cases.json")


def snake_case_options(options: dict[str, Any] | None) -> dict[str, Any]:
    """Convert TypeScript option names (``letterSpacing``) to Python keywords."""
    names = {
        "letterSpacing": "letter_spacing",
        "lineSpacing": "line_spacing",
        "align": "align",
        "maxPower": "max_power",
        "speed": "speed",
        "name": "name",
        "type": "type",
        "ditherMode": "dither_mode",
    }
    return {names[key]: value for key, value in (options or {}).items()}


def load_substitution_cases() -> dict[str, Any]:
    """Load the format, token and render cases generated from TypeScript."""
    return _load("substitution_cases.json")
