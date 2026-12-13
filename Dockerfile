# One image with the website and the API, for Cloud Run.

FROM node:24-alpine AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# VITE_API_URL stays unset: the page calls the API on its own origin.
RUN npm run build

FROM python:3.10-slim
ENV PYTHONUNBUFFERED=1 STATIC_DIR=/srv/static
WORKDIR /srv/backend
COPY backend/ ./
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -e .
COPY --from=frontend /build/dist /srv/static
RUN useradd --create-home app
USER app
# Migrations and seeding are safe to repeat: seeding only adds what is missing.
CMD ["sh", "-c", "alembic upgrade head && python -m scripts.seed --demo && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
