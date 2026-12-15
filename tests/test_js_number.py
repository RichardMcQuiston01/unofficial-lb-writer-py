import pytest

from unofficial_lb_writer._js_number import js_number_to_string, js_to_fixed_number


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0.0, "0"),
        (-0.0, "0"),
        (7, "7"),
        (-2.5, "-2.5"),
        (1e20, "100000000000000000000"),
        (1e21, "1e+21"),
        (1.5e22, "1.5e+22"),
        (-1.5e22, "-1.5e+22"),
        (1e-6, "0.000001"),
        (1.25e-6, "0.00000125"),
        (1e-7, "1e-7"),
        (1.5e-7, "1.5e-7"),
        (123456789012345.12345, "123456789012345.12"),
    ],
)
def test_js_number_to_string(value: float, expected: str) -> None:
    assert js_number_to_string(value) == expected


def test_js_number_to_string_rejects_nan() -> None:
    with pytest.raises(ValueError, match=r"js_number_to_string: .*nan"):
        js_number_to_string(float("nan"))


def test_js_to_fixed_number_keeps_values_beyond_the_exponent_threshold() -> None:
    assert js_to_fixed_number(1.5e22, 5) == 1.5e22


def test_js_to_fixed_number_rejects_infinity() -> None:
    with pytest.raises(ValueError, match=r"js_to_fixed_number: .*inf"):
        js_to_fixed_number(float("inf"), 5)
