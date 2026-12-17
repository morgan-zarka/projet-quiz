from flask import Flask, request
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

from jwt_utils import JwtError, build_token, decode_token
from services.question_service import delete_all_questions, delete_question, get_question_by_position, insert_question, get_question, update_question
from services.quizz_info_service import get_question_count

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD_HASH = generate_password_hash("admin1234")

@app.route('/')
def hello_world():
	x = 'world'
	return f"Hello, {x}"

@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
	return {
        "size": get_question_count(),
        "scores": []
    }, 200

@app.route('/login', methods=['POST'])
def login():
    payload = request.get_json(silent=True)
    
    if not payload or 'password' not in payload:
        return {"error": "Mot de passe manquant"}, 400

    password = payload['password']

    if check_password_hash(ADMIN_PASSWORD_HASH, password):
        token = build_token()
        return {"token": token}, 200

    return {"error": "Unauthorized"}, 401

@app.route("/questions", methods=["POST"])
def post_question_route():
    auth_header = request.headers.get("Authorization", "")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return {"error": "Unauthorized"}, 401

    token = parts[1]
    try:
        subject = decode_token(token)
    except JwtError as e:
        return {"error": str(e)}, 401

    if subject != "quiz-app-admin":
        return {"error": "Forbidden"}, 403

    payload = request.get_json(silent=True)
    if not payload:
        return {"error": "Invalid payload"}, 400

    try:
        question_id = insert_question(payload)
        return {"id": question_id}, 200
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/<int:question_id>", methods=["DELETE"])
def delete_question_route(question_id):
    auth_header = request.headers.get("Authorization", "")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return {"error": "Unauthorized"}, 401

    token = parts[1]
    try:
        subject = decode_token(token)
    except JwtError as e:
        return {"error": str(e)}, 401

    if subject != "quiz-app-admin":
        return {"error": "Forbidden"}, 403

    try:
        delete_question(question_id)
        return {}, 204
    except ValueError as e:
        return {"error": str(e)}, 404
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/all", methods=["DELETE"])
def delete_all_questions_route():
    auth_header = request.headers.get("Authorization", "")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return {"error": "Unauthorized"}, 401

    token = parts[1]
    try:
        subject = decode_token(token)
    except JwtError as e:
        return {"error": str(e)}, 401

    if subject != "quiz-app-admin":
        return {"error": "Forbidden"}, 403

    try:
        delete_all_questions()
        return {}, 204
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions", methods=["GET"])
def get_question_by_position_route():
    try:
        position = request.args.get("position", type=int)

        if position is None:
            return {"error": "Le paramètre 'position' est manquant"}, 400

        question = get_question_by_position(position)
        if question is None:
            return {"error": f"Question at position {position} not found"}, 404
        return question, 200
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/<int:question_id>", methods=["GET"])
def get_question_route(question_id):
    try:
        question = get_question(question_id)

        if question is None:
            return {"error": f"Question {question_id} non trouvée"}, 404

        return question, 200
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/<int:question_id>", methods=["PUT"])
def update_question_route(question_id):
    auth_header = request.headers.get("Authorization", "")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return {"error": "Unauthorized"}, 401

    token = parts[1]
    try:
        subject = decode_token(token)
    except JwtError as e:
        return {"error": str(e)}, 401

    if subject != "quiz-app-admin":
        return {"error": "Forbidden"}, 403

    payload = request.get_json(silent=True)
    if not payload:
        return {"error": "Invalid payload"}, 400

    try:
        update_question(question_id, payload)

        return {"message": f"Question {question_id} mise à jour avec succès"}, 204
    except ValueError as e:
        return {"error": str(e)}, 404
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == "__main__":
    app.run()