from __future__ import annotations

from decimal import Decimal

from src.metrics import calculate_change_pct


def validate_record(
    scheme_code: int,
    scheme_name: str,
    nav_day_1: Decimal | None,
    nav_day_2: Decimal | None,
    duplicate_day_1: bool = False,
    duplicate_day_2: bool = False,
) -> str | None:
    if nav_day_1 is None:
        return "missing_or_invalid_day_1_nav"

    if nav_day_2 is None:
        return "missing_or_invalid_day_2_nav"

    if nav_day_1 <= 0:
        return "non_positive_day_1_nav"

    if nav_day_2 <= 0:
        return "non_positive_day_2_nav"

    if duplicate_day_1:
        return "duplicate_day_1_nav"

    if duplicate_day_2:
        return "duplicate_day_2_nav"

    change_pct = calculate_change_pct(nav_day_1, nav_day_2)

    if abs(change_pct) > Decimal("50"):
        return f"suspicious_one_day_change_{round(change_pct, 4)}_pct"

    return None