from decimal import Decimal

from src.metrics import calculate_change_pct, calculate_median
from src.validation import validate_record


def test_calculate_change_pct():
    assert calculate_change_pct(Decimal("100"), Decimal("110")) == Decimal("10")


def test_calculate_median_for_even_values():
    values = [Decimal("1"), Decimal("3"), Decimal("5"), Decimal("7")]

    assert calculate_median(values) == Decimal("4")


def test_validate_record_rejects_large_move():
    reason = validate_record(1, "Example scheme", Decimal("100"), Decimal("151"))

    assert reason == "suspicious_one_day_change_51.0000_pct"