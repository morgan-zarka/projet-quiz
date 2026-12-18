import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "db.db"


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


def rebuild_database():
    with closing(get_db_connection()) as connection:
        connection.executescript("""
            BEGIN IMMEDIATE;
            DROP TABLE IF EXISTS participations;
            DROP TABLE IF EXISTS questions;
            CREATE TABLE questions (
                id INTEGER PRIMARY KEY,
                titre TEXT NOT NULL,
                texte TEXT NOT NULL,
                img TEXT,
                position INTEGER NOT NULL UNIQUE,
                possibleAnswers TEXT NOT NULL
            );
        """)
        ensure_participations_table(connection)
        connection.commit()
