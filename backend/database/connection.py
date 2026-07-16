import sqlite3
from pathlib import Path
from typing import Generator


DATABASE_DIR = Path(__file__).resolve().parent
DB_PATH = DATABASE_DIR / "tourpjt.db"


def get_connection() -> sqlite3.Connection:


    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
    )

    connection.row_factory = sqlite3.Row

    # The supplied database contains an older Review table.  Add the fields
    # needed by the HTTP API without discarding existing team data.
    columns = {
        row["name"]
        for row in connection.execute('PRAGMA table_info("Review")').fetchall()
    }
    migrations = {
        "content_id": "ALTER TABLE Review ADD COLUMN content_id TEXT",
        "nickname": "ALTER TABLE Review ADD COLUMN nickname TEXT DEFAULT '익명 여행자'",
        "updated_at": "ALTER TABLE Review ADD COLUMN updated_at TEXT",
    }
    for name, statement in migrations.items():
        if name not in columns:
            connection.execute(statement)
    connection.commit()

    return connection


def get_db() -> Generator[sqlite3.Connection, None, None]:

    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
