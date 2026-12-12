# Event Ticket Booking System

A full-stack event ticket booking platform (FastAPI + PostgreSQL + React/TypeScript/Tailwind),
built test-first as the Incubyte TDD kata.

> Work in progress. API docs, screenshots, the test report and the
> "My AI Usage" section will be completed in the documentation phase.

## Quickstart (development)

Prerequisites: Python 3.10+, Node 20+, Docker.

```powershell
copy .env.example .env          # then edit secrets
docker compose up -d            # PostgreSQL (dev + test databases)

cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m pytest  # run backend tests
.venv\Scripts\python -m alembic upgrade head      # create the tables
.venv\Scripts\python -m scripts.seed              # admin from ADMIN_EMAIL / ADMIN_PASSWORD
.venv\Scripts\python -m uvicorn app.main:app --reload   # http://localhost:8000/docs

cd ..\frontend
npm install
npm run dev                     # http://localhost:5173
```

Registration always creates a **customer**. The only way to create an admin is the seed
script, which reads `ADMIN_EMAIL` and `ADMIN_PASSWORD` from `.env`.
