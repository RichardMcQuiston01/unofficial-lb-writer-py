"""JavaScript-compatible number formatting.

The TypeScript package writes numbers with JavaScript's ``Number`` to-string
rules. Python's ``repr`` and ``format`` differ in exponent thresholds,
negative zero and rounding of ties, so output that must match byte for byte
goes through these helpers instead.
"""

import math
from decimal import ROUND_HALF_UP, Decimal, localcontext

# JavaScript prints numbers at or above this magnitude in exponent notation,
# and ``toFixed`` falls back to the plain to-string conversion for them.
_JS_EXPONENT_THRESHOLD = 1e21


def _require_finite(value: float, operation: str) -> None:
    """Raise ``ValueError`` when ``value`` is NaN or infinite."""
    if not math.isfinite(value):
        raise ValueError(f"{operation}: expected a finite number, got {value!r}")


def js_number_to_string(value: float) -> str:
    """Format ``value`` the way JavaScript's ``String(number)`` does.

    Raises:
        ValueError: If ``value`` is NaN or infinite. JavaScript would write
            ``NaN`` or ``Infinity``, which LightBurn cannot read.
    """
    number = float(value)
    _require_finite(number, "js_number_to_string")
    if number == 0:
        return "0"  # JavaScript writes negative zero as "0".

    # Python's repr and JavaScript both produce the shortest digit string that
    # round-trips to the same double, so only the layout differs.
    _, digit_tuple, exponent = Decimal(repr(abs(number))).as_tuple()
    assert isinstance(exponent, int)  # Finite values always have one.
    all_digits = "".join(map(str, digit_tuple))
    digits = all_digits.rstrip("0")
    # abs(value) == 0.<digits> * 10**point: the "n" of the ECMAScript
    # Number::toString algorithm.
    point = exponent + len(all_digits)
    prefix = "-" if number < 0 else ""

    if len(digits) <= point <= 21:
        return prefix + digits + "0" * (point - len(digits))
    if 0 < point <= 21:
        return prefix + digits[:point] + "." + digits[point:]
    if -6 < point <= 0:
        return prefix + "0." + "0" * -point + digits
    exponent_sign = "+" if point - 1 >= 0 else "-"
    mantissa = digits if len(digits) == 1 else digits[0] + "." + digits[1:]
    return f"{prefix}{mantissa}e{exponent_sign}{abs(point - 1)}"


def js_to_fixed_number(value: float, digits: int) -> float:
    """Return ``Number(value.toFixed(digits))`` as JavaScript computes it.

    ``toFixed`` rounds the exact binary value, and a tie goes away from zero.
    Python's ``round`` and ``format`` send a tie to the even digit instead, so
    ``0.015625`` would give ``0.01562`` where JavaScript gives ``0.01563``.

    Raises:
        ValueError: If ``value`` is NaN or infinite.
    """
    number = float(value)
    _require_finite(number, "js_to_fixed_number")
    if abs(number) >= _JS_EXPONENT_THRESHOLD:
        return number
    with localcontext() as context:
        context.prec = 60  # Enough for any value below 1e21 at 100 places.
        quantum = Decimal(1).scaleb(-digits)
        rounded = Decimal(number).quantize(quantum, rounding=ROUND_HALF_UP)
    return float(rounded)
