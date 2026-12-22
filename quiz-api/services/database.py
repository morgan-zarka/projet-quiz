import json
import sqlite3
import os
from contextlib import closing
from pathlib import Path

from models.question import Question

DB_PATH = Path(os.environ.get("QUIZ_DB_PATH", Path(__file__).resolve().parents[1] / "db.db"))
DEFAULT_QUESTIONS_PATH = Path(__file__).resolve().parents[1] / "default_questions.json"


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


def question_sql_values(question):
    return (
        question.title,
        question.text,
        question.image,
        question.position,
        json.dumps(question.possible_answers),
    )


def insert_question_row(cursor, question):
    cursor.execute(
        """
        INSERT INTO questions (titre, texte, img, position, possibleAnswers)
        VALUES (?, ?, ?, ?, ?)
        """,
        question_sql_values(question),
    )
    return cursor.lastrowid


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        ensure_questions_table(connection)
        ensure_participations_table(connection)

        #En gros on check si la DB a déjà été initialisé une fois
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version != 0:
            return

        if connection.execute("SELECT 1 FROM questions LIMIT 1").fetchone() is None:
            questions = json.loads(DEFAULT_QUESTIONS_PATH.read_text(encoding="utf-8"))
            cursor = connection.cursor()
            for payload in questions:
                insert_question_row(cursor, Question.from_json(payload))

        connection.execute("PRAGMA user_version = 1")


def rebuild_database():
    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("DROP TABLE IF EXISTS participations")
        connection.execute("DROP TABLE IF EXISTS questions")
        ensure_questions_table(connection)
        ensure_participations_table(connection)


if __name__ == "__main__":
    initialize_database()
