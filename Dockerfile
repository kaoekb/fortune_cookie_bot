FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# tzdata нужно, чтобы корректно работал ZoneInfo и TZ
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY . /app

# SQLite файл будет писать сюда (см. volume в compose)
RUN mkdir -p /app/data

# Если хочешь жёстко зафиксировать путь к БД:
# можно в db.py заменить DB_PATH = "bot.db" на "/app/data/bot.db"
# или сделать симлинк — но проще поменять db.py (см. ниже).
CMD ["python", "main.py"]
