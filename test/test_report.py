from decimal import Decimal

from src.report import build_report


def test_build_report_excludes_missing_and_duplicate_records():
    rows = [
        (1, "Example AMC", "Reliable", Decimal("100"), Decimal("101"), False, False),
        (2, "Example AMC", "Missing", None, Decimal("101"), False, False),
        (3, "Example AMC", "Duplicate", Decimal("100"), Decimal("101"), True, False),
    ]

    result = build_report(rows)

    assert result == {
        "report": [
            {
                "amc": "Example AMC",
                "scheme_count": 1,
                "median_1d_change_pct": 1.0,
            }
        ],
        "exclusions": [
            {"scheme_code": 2, "reason": "missing_or_invalid_day_1_nav"},
            {"scheme_code": 3, "reason": "duplicate_day_1_nav"},
        ],
    }