import json
from contextlib import closing

from models.question import Question
from services.database import get_db_connection


class QuestionNotFound(ValueError):
    pass


def _question_from_row(row):
    return Question(
        id=row["id"],
        position=row["position"],
        title=row["titre"],
        text=row["texte"],
        image=row["img"],
        possible_answers=json.loads(row["possibleAnswers"]),
    )


def _question_sql_values(question):
    return (
        question.title,
        question.text,
        question.image,
        question.position,
        json.dumps(question.possible_answers),
    )


def get_all_questions():
    with closing(get_db_connection()) as conn:
        rows = conn.execute(
            "SELECT id, position, titre AS title FROM questions ORDER BY position"
        ).fetchall()
        return [dict(row) for row in rows]


def insert_question(question_data):
    question = Question.from_json(question_data)
    position = question.position

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        count = cursor.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        if position > count + 1:
            raise ValueError("La position dépasse la taille du quiz")

        cursor.execute(
            "UPDATE questions SET position = -(position + 1) WHERE position >= ?",
            (position,),
        )
        cursor.execute(
            "UPDATE questions SET position = -position WHERE position < 0"
        )

        cursor.execute(
            """
            INSERT INTO questions (titre, texte, img, position, possibleAnswers)
            VALUES (?, ?, ?, ?, ?)
            """,
            _question_sql_values(question),
        )

        new_question_id = cursor.lastrowid
        cursor.execute("COMMIT")
        return new_question_id
    except Exception:
        if conn.in_transaction:
            cursor.execute("ROLLBACK")
        raise
    finally:
        conn.close()

def get_question(question_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM questions WHERE id = ?",
            (question_id,),
        )
        question_row = cursor.fetchone()

        if question_row is None:
            return None

        return _question_from_row(question_row).to_json()
    finally:
        conn.close()

def get_question_by_position(position):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM questions WHERE position = ?",
            (position,),
        )
        question_row = cursor.fetchone()

        if question_row is None:
            return None

        return _question_from_row(question_row).to_json()
    finally:
        conn.close()

def delete_question(question_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        position = cursor.execute(
            "SELECT position FROM questions WHERE id = ?",
            (question_id,),
        ).fetchone()

        cursor.execute(
            "DELETE FROM questions WHERE id = ?",
            (question_id,),
        )

        if cursor.rowcount == 0:
            raise ValueError(f"Question {question_id} non trouvée")

        cursor.execute(
            "UPDATE questions SET position = -(position - 1) WHERE position > ?",
            (position["position"],),
        )

        cursor.execute(
            "UPDATE questions SET position = -position WHERE position < 0"
        )

        cursor.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            cursor.execute("ROLLBACK")
        raise
    finally:
        conn.close()

def delete_all_questions():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")
        cursor.execute("DELETE FROM questions")
        cursor.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            cursor.execute("ROLLBACK")
        raise
    finally:
        conn.close()

def update_question(question_id, payload):
    if not isinstance(payload, dict):
        raise ValueError("Payload JSON invalide")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("SELECT * FROM questions WHERE id = ?", (question_id,))
        question_row = cursor.fetchone()

        if question_row is None:
            raise QuestionNotFound(f"Question {question_id} non trouvée")

        existing_question = _question_from_row(question_row)
        updated_question = Question.from_json(existing_question.to_json() | payload)
        old_pos = existing_question.position
        new_pos = updated_question.position

        count = cursor.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        if new_pos > count:
            raise ValueError("La position dépasse la taille du quiz")

        if new_pos != old_pos:
            cursor.execute("UPDATE questions SET position = 0 WHERE id = ?", (question_id,))

            if new_pos < old_pos:
                cursor.execute(
                    "UPDATE questions SET position = -(position + 1) WHERE position >= ? AND position < ?",
                    (new_pos, old_pos),
                )
            else:
                cursor.execute(
                    "UPDATE questions SET position = -(position - 1) WHERE position > ? AND position <= ?",
                    (old_pos, new_pos),
                )

            cursor.execute(
                "UPDATE questions SET position = -position WHERE position < 0 AND id != ?",
                (question_id,),
            )

        cursor.execute(
            """UPDATE questions
               SET titre = ?, texte = ?, img = ?, position = ?, possibleAnswers = ?
               WHERE id = ?""",
            (*_question_sql_values(updated_question), question_id),
        )

        cursor.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            cursor.execute("ROLLBACK")
        raise
    finally:
        conn.close()
