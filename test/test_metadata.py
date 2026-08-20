from pathlib import Path

from src.metadata import read_metadata


def test_read_metadata_uses_amfi_code_as_identity():
    records = list(read_metadata(Path("data/scheme_meta.csv")))

    assert len(records) == 186
    assert records[0].scheme_code == 100104
    assert records[0].plan == "Regular"