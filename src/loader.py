from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Iterable

from src.database import get_connection
from src.metadata import SchemeMetadata, read_metadata
from src.parser import NavRecord, parse_nav_file


def load_records(
    records: Iterable[NavRecord],
    metadata: Iterable[SchemeMetadata] = (),
):
    records = list(records)
    metadata_by_code = {item.scheme_code: item for item in metadata}

    if not records:
        return

    grouped_records = defaultdict(list)
    for record in records:
        grouped_records[(record.scheme_code, record.nav_date)].append(record)

    with get_connection() as conn:
        with conn.cursor() as cur:
            amc_ids = {}
            amc_names = {
                metadata_by_code.get(record.scheme_code, record).amc_name
                for record in records
            }

            for amc_name in amc_names:
                cur.execute(
                    """
                    INSERT INTO amcs (name)
                    VALUES (%s)
                    ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id
                    """,
                    (amc_name,),
                )
                amc_ids[amc_name] = cur.fetchone()[0]

            for record in records:
                scheme_metadata = metadata_by_code.get(record.scheme_code)
                amc_name = scheme_metadata.amc_name if scheme_metadata else record.amc_name
                category = (
                    scheme_metadata.sebi_category
                    if scheme_metadata
                    else record.category
                )
                plan = scheme_metadata.plan if scheme_metadata else None
                option = scheme_metadata.option if scheme_metadata else None

                cur.execute(
                    """
                    INSERT INTO schemes (
                        scheme_code, amc_id, isin_div_payout_growth,
                        isin_div_reinvestment, scheme_name, sebi_category,
                        plan, option
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (scheme_code) DO UPDATE SET
                        amc_id = EXCLUDED.amc_id,
                        isin_div_payout_growth = EXCLUDED.isin_div_payout_growth,
                        isin_div_reinvestment = EXCLUDED.isin_div_reinvestment,
                        scheme_name = EXCLUDED.scheme_name,
                        sebi_category = EXCLUDED.sebi_category,
                        plan = EXCLUDED.plan,
                        option = EXCLUDED.option
                    """,
                    (
                        record.scheme_code,
                        amc_ids[amc_name],
                        record.isin_div_payout_growth,
                        record.isin_div_reinvestment,
                        record.scheme_name,
                        category,
                        plan,
                        option,
                    ),
                )

            for (scheme_code, nav_date), duplicate_records in grouped_records.items():
                record = duplicate_records[-1]
                cur.execute(
                    """
                    INSERT INTO nav_values (
                        scheme_code, nav_date, nav, source_file, is_duplicate
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (scheme_code, nav_date) DO UPDATE SET
                        nav = EXCLUDED.nav,
                        source_file = EXCLUDED.source_file,
                        is_duplicate = EXCLUDED.is_duplicate
                    """,
                    (
                        scheme_code,
                        nav_date,
                        record.nav,
                        record.source_file,
                        len(duplicate_records) > 1,
                    ),
                )

        conn.commit()


def load_file(path: str | Path, metadata: Iterable[SchemeMetadata] = ()):
    records = list(parse_nav_file(path))
    print(f"{Path(path).name}: parsed {len(records)} records")
    load_records(records, metadata)
    return records


def load_dataset(
    nav_paths: Iterable[str | Path],
    metadata_path: str | Path,
):
    metadata = list(read_metadata(metadata_path))
    records = []

    for path in nav_paths:
        parsed = list(parse_nav_file(path))
        print(f"{Path(path).name}: parsed {len(parsed)} records")
        records.extend(parsed)

    load_records(records, metadata)
    return records