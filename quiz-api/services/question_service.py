import sqlite3
import json

DB_PATH = "db.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def insert_question(question_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("BEGIN")
        
        position = question_data["position"]
        
        cursor.execute(
            "UPDATE questions SET position = position + 1 WHERE position >= ?",
            (position,)
        )
        
        possible_answers_json = json.dumps(question_data["possibleAnswers"])
        
        cursor.execute(
            """
            INSERT INTO questions (titre, texte, img, position, possibleAnswers)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                question_data["title"],
                question_data["text"],
                question_data["image"],
                position,
                json.dumps(possible_answers_json)
            )
        )
        
        new_question_id = cursor.lastrowid
        conn.commit()
        return new_question_id
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()