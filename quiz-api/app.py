from flask import Flask, request
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

from jwt_utils import build_token

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD_HASH = generate_password_hash("admin1234")

@app.route('/')
def hello_world():
	x = 'world'
	return f"Hello, {x}"

@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
	return {"size": 0, "scores": []}, 200

@app.route('/login', methods=['POST'])
def login():
    payload = request.get_json(silent=True)
    
    if not payload or 'password' not in payload:
        return {"error": "Mot de passe manquant"}, 400

    password = payload['password']

    if check_password_hash(ADMIN_PASSWORD_HASH, password):
        token = build_token()
        return {"access_token": token}, 200

    return {"error": "Unauthorized"}, 401

@app.route('/questions', methods=['POST'])
def post_question():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return {"error": "Unauthorized"}, 401
    
    token = auth_header.split(" ")[1]
    try:
        decode_token(token)
    except Exception: # Ou votre exception spécifique JwtError
        return {"error": "Invalid token"}, 401

    payload = request.get_json()
    if not payload:
        return {"error": "Invalid payload"}, 400

    try:
        question_id = insert_question(payload)
        return {"id": question_id}, 200
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == "__main__":
    app.run()