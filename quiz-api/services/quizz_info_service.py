from services.database import get_db_connection


def get_question_count():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM questions")
        count_row = cursor.fetchone()
        return count_row[0] if count_row else 0
    finally:
        conn.close()