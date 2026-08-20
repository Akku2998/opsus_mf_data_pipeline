from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator


@dataclass
class NavRecord:
    scheme_code: int
    isin_div_payout_growth: str | None
    isin_div_reinvestment: str | None
    scheme_name: str
    nav: Decimal | None
    nav_date: date
    amc_name: str
    category: str
    source_file: str


def parse_category(line: str) -> str | None:
    prefix = "Open Ended Schemes("

    if not line.startswith(prefix):
        return None

    if not line.endswith(")"):
        return None

    return line[len(prefix):-1].strip()


def parse_nav(line: str) -> Decimal | None:
    value = line.strip()

    if not value or value.upper() == "N.A.":
        return None

    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def parse_row(
    line: str,
    amc_name: str,
    category: str,
    nav_date: date,
    source_file: str,
) -> NavRecord | None:

    parts = line.split(";")

    if len(parts) != 6:
        return None

    scheme_code_raw = parts[0].strip()

    try:
        scheme_code = int(scheme_code_raw)
    except ValueError:
        return None

    isin_div = parts[1].strip() or None
    isin_reinvestment = parts[2].strip() or None
    scheme_name = parts[3].strip()

    if not scheme_name:
        return None

    nav = parse_nav(parts[4])

    return NavRecord(
        scheme_code=scheme_code,
        isin_div_payout_growth=isin_div,
        isin_div_reinvestment=isin_reinvestment,
        scheme_name=scheme_name,
        nav=nav,
        nav_date=nav_date,
        amc_name=amc_name,
        category=category,
        source_file=source_file,
    )


def parse_nav_file(path: str | Path) -> Iterator[NavRecord]:

    path = Path(path)

    current_amc: str | None = None
    current_category: str | None = None

    with path.open("r", encoding="utf-8-sig") as file:

        for raw_line in file:

            line = raw_line.strip()

            if not line:
                continue

            if line.startswith("Scheme Code;"):
                continue

            category = parse_category(line)

            if category:
                current_category = category
                continue

            # AMC names appear after category headers.
            #
            # A robust parser should not assume every arbitrary text line
            # is an AMC. We only treat lines as AMC names while they occur
            # between category and data rows.
            if (
                current_category
                and ";" not in line
                and not line.startswith("Open Ended")
            ):
                current_amc = line
                continue

            if ";" not in line:
                continue

            if not current_amc or not current_category:
                continue

            record = parse_row(
                line=line,
                amc_name=current_amc,
                category=current_category,
                nav_date=_extract_date(path),
                source_file=path.name,
            )

            if record:
                yield record


def _extract_date(path: Path) -> date:
    # nav_2026-06-29.txt
    date_part = path.stem.replace("nav_", "")

    year, month, day = map(int, date_part.split("-"))

    return date(year, month, day)