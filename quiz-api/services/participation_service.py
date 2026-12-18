import json
from contextlib import closing
from datetime import datetime

from services.database import ensure_participations_table, get_db_connection


def submit_participation(payload):
    if not isinstance(payload, dict):
        raise ValueError("Payload JSON invalide")

    player_name = payload.get("playerName")
    if not isinstance(player_name, str) or not player_name.strip():
        raise ValueError("Le nom du joueur est requis")

    answers = payload.get("answers")
    if not isinstance(answers, list):
        raise ValueError("Le champ 'answers' doit être une liste")

    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        ensure_participations_table(connection)

        questions = connection.execute(
            "SELECT possibleAnswers FROM questions ORDER BY position"
        ).fetchall()

        if not questions or len(answers) != len(questions):
            raise ValueError("Le joueur doit répondre à toutes les questions du quiz")

        summaries = []
        for answer, question in zip(answers, questions):
            possible_answers = json.loads(question["possibleAnswers"])
            if type(answer) is not int or not 1 <= answer <= len(possible_answers):
                raise ValueError("Position de réponse invalide")

            correct_position = next(
                (position for position, option in enumerate(possible_answers, 1)
                 if option["isCorrect"]),
                None,
            )
            if correct_position is None:
                raise ValueError("Une question du quiz ne possède pas de bonne réponse")

            summaries.append({
                "correctAnswerPosition": correct_position,
                "wasCorrect": answer == correct_position,
            })

        score = sum(summary["wasCorrect"] for summary in summaries)
        connection.execute(
            "INSERT INTO participations (player_name, score, date) VALUES (?, ?, ?)",
            (player_name, score, datetime.now().strftime("%d/%m/%Y %H:%M:%S")),
        )

        return {
            "playerName": player_name,
            "score": score,
            "answersSummaries": summaries,
        }


def delete_all_participations():
    with closing(get_db_connection()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        ensure_participations_table(connection)
        connection.execute("DELETE FROM participations")
