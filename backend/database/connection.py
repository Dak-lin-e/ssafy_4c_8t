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

    return connection


def get_db() -> Generator[sqlite3.Connection, None, None]:

    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
