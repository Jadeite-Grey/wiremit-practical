from decimal import Decimal
import pytest
from app.fees import calculate_fee

@pytest.mark.parametrize("amount, expected", [
    ("10.00", "2.00"),
    ("50.00", "2.00"),
    ("66.67", "2.00"),
    ("100.00", "3.00"),
    ("1000.00", "30.00"),
    ("101.50", "3.05"),
    ("999.99", "30.00"),
])
def test_fee_matches_expected(amount, expected):
    assert calculate_fee(amount) == Decimal(expected)

@pytest.mark.parametrize("amount", [100, 100.0, "100"])
def test_accepts_different_input_types(amount):
    assert calculate_fee(amount) == Decimal("3.00")

def test_fee_has_two_decimal_places():
    assert calculate_fee("100").as_tuple().exponent == -2

@pytest.mark.parametrize("amount", ["0", "-5"])
def test_rejects_non_positive_amounts(amount):
    with pytest.raises(ValueError):
        calculate_fee(amount)