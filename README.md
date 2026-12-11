# Event Ticket Booking System

A full-stack event ticket booking application: FastAPI and PostgreSQL backend,
React and Tailwind frontend. Work in progress: registration and login work end to end.

## Backend setup

Requires Python 3.11 and PostgreSQL 17. Commands are for PowerShell, run from `backend/`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env   # then fill in the passwords and JWT_SECRET

# Create the development and test databases (prompts for the postgres password).
$pg = 'C:\Program Files\PostgreSQL\17\bin'
& "$pg\createdb.exe" -h localhost -U postgres tickets
& "$pg\createdb.exe" -h localhost -U postgres tickets_test

.\.venv\Scripts\python -m alembic upgrade head   # create the tables
.\.venv\Scripts\python -m app.seed_admin         # create the admin from ADMIN_EMAIL / ADMIN_PASSWORD
.\.venv\Scripts\python -m uvicorn app.main:create_app --factory --reload
```

Health check: <http://127.0.0.1:8000/api/health>. Interactive API docs: <http://127.0.0.1:8000/docs>.

## Frontend setup

Requires Node.js 22.22 or later. Start the backend first, then from `frontend/`:

```powershell
npm ci
npm run dev       # http://localhost:5173, forwards /api to http://127.0.0.1:8000
npm test          # component and unit tests
npm run coverage  # tests with a coverage report
npm run build     # type check and production build in dist/
```

## API so far

| Method and path | Body | Success | Errors |
|---|---|---|---|
| `POST /api/auth/register` | `email`, `password` (8-128) | 201, the user | 409 email taken, 422 invalid |
| `POST /api/auth/login` | `email`, `password` | 200, token and user | 401 wrong details, 422 invalid |
| `GET /api/health` | | 200 | |

Protected routes expect `Authorization: Bearer <token>`: 401 without a valid
token, 403 when an administrator is required.

## Tests

```powershell
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing
```

Database tests use `TEST_DATABASE_URL` and empty its tables.

## Hosting

Set `DATABASE_URL` and `JWT_SECRET` in the platform's environment, then:

- Release step: `alembic upgrade head`
- Once, with `ADMIN_EMAIL` and `ADMIN_PASSWORD` set: `python -m app.seed_admin`
- Start: `uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT`
