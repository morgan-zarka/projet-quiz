import json
from services.database import get_db_connection


class QuestionNotFound(ValueError):
    pass


def _validate_question(question_data):
    if not isinstance(question_data, dict):
        raise ValueError("Payload JSON invalide")

    position = question_data.get("position")
    if isinstance(position, bool) or not isinstance(position, int) or position < 1:
        raise ValueError("Le champ 'position' doit être un entier >= 1")

    for field in ("title", "text"):
        if not isinstance(question_data.get(field), str) or not question_data[field].strip():
            raise ValueError(f"Le champ '{field}' est requis")

    possible_answers = question_data.get("possibleAnswers")
    if not isinstance(possible_answers, list) or not possible_answers:
        raise ValueError("Le champ 'possibleAnswers' doit être une liste non vide")

    for answer in possible_answers:
        if (
            not isinstance(answer, dict)
            or not isinstance(answer.get("text"), str)
            or not answer["text"].strip()
            or not isinstance(answer.get("isCorrect"), bool)
        ):
            raise ValueError("Chaque réponse doit contenir un texte et un booléen 'isCorrect'")

    if sum(answer["isCorrect"] for answer in possible_answers) != 1:
        raise ValueError("Une question doit avoir exactement une bonne réponse")

    image = question_data.get("image")
    if image is not None and not isinstance(image, str):
        raise ValueError("Le champ 'image' doit être une chaîne ou null")

    return position, question_data["title"], question_data["text"], image, possible_answers


def insert_question(question_data):
    position, title, text, image, possible_answers = _validate_question(question_data)
    possible_answers_json = json.dumps(possible_answers)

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
            (title, text, image, position, possible_answers_json),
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

        question = {
            "id": question_row["id"],
            "position": question_row["position"],
            "title": question_row["titre"],
            "text": question_row["texte"],
            "image": question_row["img"],
            "possibleAnswers": json.loads(question_row["possibleAnswers"]),
        }

        return question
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

        question = {
            "id": question_row["id"],
            "position": question_row["position"],
            "title": question_row["titre"],
            "text": question_row["texte"],
            "image": question_row["img"],
            "possibleAnswers": json.loads(question_row["possibleAnswers"]),
        }

        return question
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

        old_pos = question_row["position"]
        new_pos, title, text, image, possible_answers = _validate_question({
            "position": payload.get("position", old_pos),
            "title": payload.get("title", question_row["titre"]),
            "text": payload.get("text", question_row["texte"]),
            "image": payload.get("image", question_row["img"]),
            "possibleAnswers": payload.get("possibleAnswers", json.loads(question_row["possibleAnswers"])),
        })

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
               SET titre = ?, texte = ?, img = ?, possibleAnswers = ?, position = ? 
               WHERE id = ?""",
            (
                title,
                text,
                image,
                json.dumps(possible_answers),
                new_pos,
                question_id,
            ),
        )

        cursor.execute("COMMIT")
    except Exception:
        if conn.in_transaction:
            cursor.execute("ROLLBACK")
        raise
    finally:
        conn.close()
