import json
from decimal import Decimal
from pathlib import Path

from src.database import get_connection
from src.metrics import calculate_change_pct, calculate_median
from src.validation import validate_record


def generate_report(output_path: str = "report.json"):

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT MIN(nav_date), MAX(nav_date)
                FROM nav_values
                """
            )
            day_1, day_2 = cur.fetchone()

            if day_1 is None or day_1 == day_2:
                raise RuntimeError("At least two NAV dates are required")

            cur.execute(
                """
                WITH candidates AS (
                    SELECT DISTINCT scheme_code
                    FROM nav_values
                    WHERE nav_date IN (%s, %s)
                )
                SELECT
                    s.scheme_code,
                    a.name AS amc_name,
                    s.scheme_name,
                    n1.nav AS nav_day_1,
                    n2.nav AS nav_day_2,
                    COALESCE(n1.is_duplicate, FALSE) AS duplicate_day_1,
                    COALESCE(n2.is_duplicate, FALSE) AS duplicate_day_2
                FROM candidates c
                JOIN schemes s
                    ON s.scheme_code = c.scheme_code

                JOIN amcs a
                    ON a.id = s.amc_id

                LEFT JOIN nav_values n1
                    ON n1.scheme_code = s.scheme_code
                    AND n1.nav_date = %s

                LEFT JOIN nav_values n2
                    ON n2.scheme_code = s.scheme_code
                    AND n2.nav_date = %s

                ORDER BY a.name, s.scheme_code
                """,
                (day_1, day_2, day_1, day_2),
            )

            rows = cur.fetchall()

    result = build_report(rows)

    Path(output_path).write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(f"Generated {output_path}")


def build_report(rows):
    by_amc: dict[str, list[Decimal]] = {}
    exclusions = []

    for (
        scheme_code,
        amc_name,
        scheme_name,
        nav_day_1,
        nav_day_2,
        duplicate_day_1,
        duplicate_day_2,
    ) in rows:
        reason = validate_record(
            scheme_code,
            scheme_name,
            nav_day_1,
            nav_day_2,
            duplicate_day_1,
            duplicate_day_2,
        )

        if reason:
            exclusions.append({"scheme_code": scheme_code, "reason": reason})
            continue

        change_pct = calculate_change_pct(nav_day_1, nav_day_2)
        by_amc.setdefault(amc_name, []).append(change_pct)

    report = []
    for amc_name in sorted(by_amc):
        changes = sorted(by_amc[amc_name])
        report.append(
            {
                "amc": amc_name,
                "scheme_count": len(changes),
                "median_1d_change_pct": float(round(calculate_median(changes), 4)),
            }
        )

    exclusions.sort(key=lambda item: item["scheme_code"])
    return {"report": report, "exclusions": exclusions}