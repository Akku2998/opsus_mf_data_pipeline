from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


@dataclass(frozen=True)
class SchemeMetadata:
    scheme_code: int
    amc_name: str
    sebi_category: str
    plan: str
    option: str


REQUIRED_COLUMNS = {
    "amfi_code",
    "amc_name",
    "sebi_category",
    "plan",
    "option",
}


def read_metadata(path: str | Path) -> Iterator[SchemeMetadata]:
    with Path(path).open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not REQUIRED_COLUMNS.issubset(reader.fieldnames or set()):
            missing = sorted(REQUIRED_COLUMNS - set(reader.fieldnames or []))
            raise ValueError(f"Metadata is missing columns: {', '.join(missing)}")

        for row_number, row in enumerate(reader, start=2):
            try:
                scheme_code = int(row["amfi_code"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Invalid amfi_code on metadata row {row_number}"
                ) from exc

            yield SchemeMetadata(
                scheme_code=scheme_code,
                amc_name=row["amc_name"].strip(),
                sebi_category=row["sebi_category"].strip(),
                plan=row["plan"].strip(),
                option=row["option"].strip(),
            )