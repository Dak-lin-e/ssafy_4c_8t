import sqlite3
from pathlib import Path
from typing import Generator


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "tourpjt.db"


def get_connection() -> sqlite3.Connection:


    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
    )

    connection.row_factory = sqlite3.Row

    return connection


def get_db() -> Generator[sqlite3.Connection, None, None]:

    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()