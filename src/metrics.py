from decimal import Decimal
from typing import Sequence


def calculate_change_pct(nav_start: Decimal, nav_end: Decimal) -> Decimal:
    return (nav_end - nav_start) / nav_start * Decimal("100")


def calculate_median(values: Sequence[Decimal]) -> Decimal:
    count = len(values)

    if count == 0:
        return Decimal("0")

    middle = count // 2

    if count % 2:
        return values[middle]

    return (values[middle - 1] + values[middle]) / Decimal("2")