from pathlib import Path

import psycopg

from src.config import settings


def get_connection():
    return psycopg.connect(
        host=settings.DATABASE_HOST,
        port=settings.DATABASE_PORT,
        dbname=settings.DATABASE_NAME,
        user=settings.DATABASE_USER,
        password=settings.DATABASE_PASSWORD,
    )


def create_schema():

    schema_path = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"

    sql = schema_path.read_text(encoding="utf-8")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)

        conn.commit()