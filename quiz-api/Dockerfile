FROM python:3.15-alpine

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

ENV FLASK_DEBUG=0 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    QUIZ_DB_PATH=/app/data/db.db

RUN addgroup -S -g 10001 quiz && adduser -S -u 10001 -G quiz quiz \
    && mkdir -p /app/data && chown 10001:10001 /app/data

COPY app.py jwt_utils.py default_questions.json ./
COPY models/ models/
COPY services/ services/

USER 10001:10001
EXPOSE 5000

# Initialisation sans effacer les données existantes, puis serveur de production.
CMD ["sh", "-c", "python -m services.database && exec gunicorn --bind 0.0.0.0:5000 --preload --access-logfile - app:app"]
