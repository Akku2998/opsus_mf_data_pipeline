import sys
from pathlib import Path

from src.database import create_schema
from src.loader import load_dataset
from src.report import generate_report


def main():

    root = Path(__file__).resolve().parent.parent

    data_dir = root / "data"

    nav_files = sorted(data_dir.glob("nav_*.txt"))

    if not nav_files:
        raise RuntimeError(
            "No nav_*.txt files found in data/"
        )

    metadata_path = data_dir / "scheme_meta.csv"
    if not metadata_path.exists():
        raise RuntimeError("Missing data/scheme_meta.csv")

    print("Creating database schema...")
    create_schema()

    print("\nLoading metadata and NAV files...")
    load_dataset(nav_files, metadata_path)

    print("\nGenerating report...")

    generate_report(
        output_path=str(root / "report.json")
    )

    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Pipeline failed: {exc}", file=sys.stderr)
        sys.exit(1)