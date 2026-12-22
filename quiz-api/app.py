from functools import wraps
import os

from services.database import initialize_database, rebuild_database
from flask import Flask, request
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.security import check_password_hash, generate_password_hash

from jwt_utils import JwtError, build_token, decode_token
from services.participation_service import delete_all_participations, submit_participation
from services.question_service import QuestionNotFound, get_all_questions, delete_all_questions, delete_question, get_question_by_position, insert_question, get_question, update_question
from services.quizz_info_service import get_quiz_info

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1_000_000
CORS(app)
initialize_database()

ADMIN_PASSWORD_HASH = generate_password_hash(os.environ.get("QUIZ_ADMIN_PASSWORD", "admin1234"))


@app.before_request
def enforce_request_size():
    limit = app.config["MAX_CONTENT_LENGTH"]
    if request.content_length is None and "wsgi.input_terminated" in request.environ:
        # Lire un octet de plus pour détecter les corps sans Content-Length trop longs.
        request.max_content_length = limit + 1

    if len(request.get_data(cache=True)) > limit:
        raise RequestEntityTooLarge()


@app.errorhandler(RequestEntityTooLarge)
def request_too_large(error):
    return {"error": "La requête dépasse la limite de 1 Mo"}, 413


def require_admin(handler):
    @wraps(handler)
    def authenticated(*args, **kwargs):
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

        return handler(*args, **kwargs)

    return authenticated


@app.post("/rebuild-db")
@require_admin
def rebuild_db_route():
    rebuild_database()
    return "Ok", 200


@app.route('/')
def hello_world():
	x = 'world'
	return f"Hello, {x}"

@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
    return get_quiz_info(), 200


@app.post("/participations")
def post_participation_route():
    try:
        return submit_participation(request.get_json(silent=True)), 200
    except ValueError as e:
        return {"error": str(e)}, 400


@app.delete("/participations/all")
@require_admin
def delete_all_participations_route():
    delete_all_participations()
    return "", 204

@app.route('/login', methods=['POST'])
def login():
    payload = request.get_json(silent=True)
    
    if not isinstance(payload, dict) or not isinstance(payload.get("password"), str):
        return {"error": "Mot de passe manquant"}, 400

    password = payload['password']

    if check_password_hash(ADMIN_PASSWORD_HASH, password):
        token = build_token()
        return {"token": token}, 200

    return {"error": "Unauthorized"}, 401

@app.route("/questions", methods=["POST"])
@require_admin
def post_question_route():
    payload = request.get_json(silent=True)
    if not payload:
        return {"error": "Invalid payload"}, 400

    try:
        question_id = insert_question(payload)
        return {"id": question_id}, 200
    except ValueError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/<int:question_id>", methods=["DELETE"])
@require_admin
def delete_question_route(question_id):
    try:
        delete_question(question_id)
        return {}, 204
    except ValueError as e:
        return {"error": str(e)}, 404
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/questions/all", methods=["DELETE"])
@require_admin
def delete_all_questions_route():
    try:
        delete_all_questions()
        return {}, 204
    except Exception as e:
        return {"error": str(e)}, 500


@app.get("/questions/all")
@require_admin
def get_all_questions_route():
    return get_all_questions(), 200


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
@require_admin
def update_question_route(question_id):
    payload = request.get_json(silent=True)
    if not payload:
        return {"error": "Invalid payload"}, 400

    try:
        update_question(question_id, payload)

        return {"message": f"Question {question_id} mise à jour avec succès"}, 204
    except QuestionNotFound as e:
        return {"error": str(e)}, 404
    except ValueError as e:
        return {"error": str(e)}, 400
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == "__main__":
    app.run()
