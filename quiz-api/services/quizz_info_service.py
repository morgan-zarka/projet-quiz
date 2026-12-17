import sqlite3

DB_PATH = "db.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn

def get_question_count():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM questions")
        count_row = cursor.fetchone()
        return count_row[0] if count_row else 0
    finally:
        conn.close()