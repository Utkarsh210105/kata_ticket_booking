# Stubly: Event Ticket Booking System

A full-stack event ticket booking application built test-first for the Incubyte TDD kata.
Customers find events, book tickets and cancel bookings; admins manage events and seats.

**Stack:** FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, JWT · React 19, TypeScript,
Tailwind CSS 4, React Router, Axios, Vite · pytest, Vitest, React Testing Library.

**Live demo:** https://stubly-51490737353.asia-southeast1.run.app (register to try it as a customer; an idle service takes
longer to answer the first request).

## Features

- Registration and login with bcrypt-hashed passwords and JWT; `admin` and `customer` roles
- Event listing, search and filtering by name, venue, category, date range and price range
- Booking that **cannot oversell**, even when many requests arrive at once
- Price fixed at booking time; cancellation by the owner before the event starts, restoring seats
- Admin dashboard: add, edit and delete events, add seats
- Responsive single-page app with loading, empty, error and server-unreachable states

## Screenshots

| Landing page | Event discovery |
|---|---|
| ![Landing page](docs/screenshots/01-landing.jpg) | ![Event list with search filters](docs/screenshots/03-events.jpg) |

| Booking | Confirmation |
|---|---|
| ![Booking dialog](docs/screenshots/04-book-tickets.jpg) | ![Booking confirmed](docs/screenshots/05-booking-confirmed.jpg) |

| My Bookings | Registration |
|---|---|
| ![My Bookings](docs/screenshots/06-my-bookings.jpg) | ![Registration form](docs/screenshots/02-register.jpg) |

| Admin dashboard | Add event |
|---|---|
| ![Admin dashboard](docs/screenshots/07-admin-dashboard.jpg) | ![Add event form](docs/screenshots/08-add-event.jpg) |

Mobile:

<img src="docs/screenshots/09-mobile.jpg" alt="Event list on a phone" width="260">

## Running locally

Prerequisites: **Python 3.10+**, **Node.js 20.19+ or 22.12+**, **Docker** (for PostgreSQL).
Commands are for Windows PowerShell; on macOS/Linux use `cp` and `.venv/bin/python`.

### 1. Configure and start the database

```powershell
copy .env.example .env
docker compose up -d
```

`.env.example` works as it is for local use. Before anything beyond that, change `JWT_SECRET` and
the passwords. If you change `POSTGRES_PASSWORD` or `POSTGRES_PORT`, update both database URLs to
match (a new password only applies to a freshly created volume).

### 2. Backend (http://localhost:8000)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m scripts.seed --demo
.venv\Scripts\python -m uvicorn app.main:app --reload
```

The seed step creates the admin from `ADMIN_EMAIL` / `ADMIN_PASSWORD` and, with `--demo`, adds
sample events. Registering in the app always creates a **customer**; seeding is the only way to
create an admin.

### 3. Frontend (http://localhost:5173)

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

The development server forwards `/api` to the backend on port 8000.

### Configuration

| Variable | Used by | Meaning |
|---|---|---|
| `DATABASE_URL` | backend | `postgresql+psycopg://user:password@host:port/database` |
| `TEST_DATABASE_URL` | tests | A **separate** database; tests drop and recreate its tables |
| `JWT_SECRET` | backend | Long random string that signs tokens (required) |
| `JWT_EXPIRE_MINUTES` | backend | Token lifetime, default 60 |
| `CORS_ORIGINS` | backend | Comma-separated allowed origins, default `http://localhost:5173` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | seed script | The admin account |
| `VITE_API_URL` | frontend build | Backend origin when not served behind the dev proxy |
| `POSTGRES_*` | Docker Compose | Local database credentials, names and port |

## Deployment

Google Cloud Run with a Supabase database (or Render and Vercel): [docs/deployment.md](docs/deployment.md).

## API

Full reference: [docs/api.md](docs/api.md). Interactive docs: http://localhost:8000/docs.

| Endpoint | Access |
|---|---|
| `POST /api/auth/register`, `POST /api/auth/login` | public |
| `GET /api/auth/me` | user |
| `GET /api/events`, `GET /api/events/search`, `GET /api/events/{id}` | user |
| `POST /api/events`, `PUT /api/events/{id}`, `DELETE /api/events/{id}` | admin |
| `POST /api/events/{id}/add-seats` | admin |
| `POST /api/events/{id}/book` | user |
| `GET /api/bookings/me` | user |
| `POST /api/bookings/{id}/cancel` | the booking's owner |

## Design

```
backend/app/   routers (HTTP) → services (business rules) → repositories (queries) → models
frontend/src/  pages → components → api (typed client) · context (auth, toasts) · hooks
```

Decisions worth knowing:

- **No overselling.** Booking locks the event row (`SELECT … FOR UPDATE`), checks and takes seats,
  and records the booking in one transaction. Cancellation and add-seats take the same lock. A
  database `CHECK` keeps seats non-negative. The concurrency tests were verified to **fail** with
  the lock removed (20 of 20 requests succeeded for 5 seats).
- **Money** is `NUMERIC`, never floating point.
- **Booking history is never silently destroyed.** An event with confirmed bookings cannot be
  deleted. Deleting one whose bookings are all cancelled removes those records.
- **Editing an event does not overwrite seats** unless seats are sent, so a stale admin form cannot
  undo bookings.
- **All event endpoints require login**, following the assessment's "Events (Protected)".

## Tests and test report

The backend tests need the Docker database running.

```powershell
cd backend
.venv\Scripts\python -m pytest --cov=app --cov=scripts
```

```powershell
cd frontend
npm test
npm run coverage
```

| Suite | Tests | Result | Line coverage |
|---|---|---|---|
| Backend (pytest, real PostgreSQL) | 225 | all passed | 97% |
| Frontend (Vitest + React Testing Library) | 51 | all passed | 96% |

Full output: **[docs/test-report.md](docs/test-report.md)**.

Red and green steps are paired commits throughout: a `test:` commit adds failing tests and the
following `feat:` or `fix:` commit makes them pass. Most refactoring was not done after each pair
but as a separate pass once the features were complete (the `refactor:` commits), with the existing
tests unchanged and passing before and after. A few regression tests (the user journey and migration
checks) cover behaviour that already existed and are labelled as such in their commit.

## Known limitations

- No rate limiting on login, no refresh tokens and no server-side logout.
- The token is kept in `localStorage`, so an injected script could read it.
- The admin screen lists upcoming events only.
- Dialogs do not trap keyboard focus.
- The frontend tests mock the API; there is no automated browser end-to-end suite.
- Prices are displayed in Indian rupees; the currency is not configurable.
- The live demo runs on free allowances: one Cloud Run instance and a Supabase database that pauses
  after a period without activity.

## My AI Usage

### Tools

**Claude Code** (desktop app), using Anthropic's **Claude Sonnet 5.5** model. Every commit made
with its help carries a `Co-authored-by: Claude` trailer, which in this repository is every commit.

No other AI tools were used on this project.

### How I used it

I gave Claude the assessment and a brief setting the stack and rules: work in phases, test first,
small commits, honest AI attribution, and ask before major changes. It proposed the requirement
checklist, architecture, schema, API and commit plan, which I approved before any code was written,
and I then approved each phase before it started.

Claude wrote the application code, tests, demo data, documentation and commit messages, ran the
tests and checked the running app in a browser.

The session file is in [`prompts/`](prompts/), with secrets and personal details redacted as described
there.

### What the AI got wrong, and how it was caught

| Problem in AI-written work | Caught by |
|---|---|
| A nonsensical line in the first draft of the user model | Review before it was run or committed |
| First migration left PostgreSQL enum types behind on downgrade | Running upgrade, downgrade, upgrade |
| Some search tests passed before the feature existed | Checking the red run's pass count |
| Total price column too small for large orders | Design review, then a test |
| Huge ids and NUL characters returned 500 errors | Probing the running API |
| A server outage logged the user out; stale seat count in the booking dialog | Integration phase review and tests |
| Phone layout hid admin actions off-screen | Checking the app at 375px |

### A note on history

The first three commits were re-authored once, early in Phase 1, to set my git author name in place
of `unknown`. Their content, messages and AI trailers were not changed. The final documentation
commit was also amended once, before being shared, to remove generated coverage output that had
been staged by mistake.

### My reflection

AI helped me work faster by giving me suggestions, explaining concepts, generating test cases, and helping me debug issues. It made development more structured, but I didn't blindly accept everything it generated.

I reviewed the code, questioned the suggested approaches, checked whether the business logic was correct, and ran tests to verify the results. I learned more about writing test cases, handling edge cases, structuring a full-stack application, and using AI as a development assistant rather than relying on it completely.

Next time, I would spend more time planning the architecture before implementation, write tests earlier, and review each change more carefully. I also want to improve my ability to solve problems independently so I can better understand and explain every part of the application.
