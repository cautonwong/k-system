FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    KSYSTEM_HOST=0.0.0.0 \
    KSYSTEM_PORT=8080 \
    KSYSTEM_DB_PATH=/app/data/k_system.db

WORKDIR /app

# Install system packages & local JetBrains Mono font for offline LAN rendering
RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-jetbrains-mono \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY backend /app/backend
COPY data/seed /app/data/seed
COPY docs /app/docs

EXPOSE 8080

CMD ["sh", "-c", "python -m backend.app.seed_math_v1 && uvicorn backend.app.main:app --host ${KSYSTEM_HOST:-0.0.0.0} --port ${KSYSTEM_PORT:-8080}"]
