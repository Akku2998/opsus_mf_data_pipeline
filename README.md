# AMFI NAV Pipeline

This pipeline loads the two AMFI-style NAV feeds and their scheme metadata into
PostgreSQL, then writes an AMC-level median one-day NAV change report.

## Requirements

- Docker with Docker Compose
- Python 3.11+

## Setup

```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
docker compose up -d
```

The supplied defaults match `docker-compose.yml`. The `.env` file is local and
must not be committed.

## Run

From the repository root:

```sh
./.venv/bin/python -m src.main
```

This creates the schema, loads `data/scheme_meta.csv` and every
`data/nav_*.txt` file, and writes `report.json`. The command can be run again;
the database upserts and report generation are idempotent.

## Test

```sh
./.venv/bin/python -m pytest -q
```

The report excludes missing, non-positive, duplicate, and greater-than-50%
one-day NAV changes. Every exclusion includes the scheme code and a reason.
