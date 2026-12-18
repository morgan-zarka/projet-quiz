from contextlib import closing

from services.database import ensure_participations_table, get_db_connection


def get_quiz_info():
    with closing(get_db_connection()) as connection, connection:
        ensure_participations_table(connection)
        connection.execute("BEGIN")

        size = connection.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        scores = connection.execute("""
            SELECT player_name AS playerName, score, date
            FROM participations
            ORDER BY score DESC, id ASC
        """).fetchall()

        return {"size": size, "scores": [dict(score) for score in scores]}
