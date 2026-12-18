import sqlite3
import os
from contextlib import closing
from pathlib import Path

DB_PATH = Path(os.environ.get("QUIZ_DB_PATH", Path(__file__).resolve().parents[1] / "db.db"))


def get_db_connection():
    connection = sqlite3.connect(DB_PATH, isolation_level=None)
    connection.row_factory = sqlite3.Row
    return connection


def ensure_participations_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS participations (
            id INTEGER PRIMARY KEY,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL CHECK (score >= 0),
            date TEXT NOT NULL
        )
    """)


def ensure_questions_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY,
            titre TEXT NOT NULL,
            texte TEXT NOT NULL,
            img TEXT,
            position INTEGER NOT NULL UNIQUE,
            possibleAnswers TEXT NOT NULL
        )
    """)


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        ensure_questions_table(connection)
        ensure_participations_table(connection)


def rebuild_database():
    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("DROP TABLE IF EXISTS participations")
        connection.execute("DROP TABLE IF EXISTS questions")
        ensure_questions_table(connection)
        ensure_participations_table(connection)


if __name__ == "__main__":
    initialize_database()
