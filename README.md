# Event Ticket Booking System

A full-stack event ticket booking application: FastAPI and PostgreSQL backend,
React and Tailwind frontend. Work in progress: login, event management and search work end to end; booking is next.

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

Every event route needs a token; those marked *admin* need an administrator.

| Method and path | Body | Success | Errors |
|---|---|---|---|
| `POST /api/auth/register` | `email`, `password` (8-128) | 201, the user | 409 email taken, 422 invalid |
| `POST /api/auth/login` | `email`, `password` | 200, token and user | 401 wrong details, 422 invalid |
| `GET /api/events` | | 200, upcoming events, soonest first | |
| `GET /api/events/search` | query: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` | 200, matching upcoming events | 422 invalid filter or range |
| `POST /api/events` (*admin*) | `code`, `name`, `venue`, `category`, `starts_at`, `price`, `seats_available` | 201, the event | 409 code in use, 422 invalid |
| `PUT /api/events/{id}` (*admin*) | all of the above except `seats_available` | 200, the event | 404, 409, 422 |
| `DELETE /api/events/{id}` (*admin*) | | 204 | 404 |
| `POST /api/events/{id}/add-seats` (*admin*) | `seats` | 200, the event | 404, 422 |
| `GET /api/health` | | 200 | |

Protected routes expect `Authorization: Bearer <token>`: 401 without a valid
token, 403 when an administrator is required.

### Event rules

- `category` is one of `concert`, `conference`, `sports`, `theatre`, `other`.
- `code` ignores case and surrounding spaces. A deleted event keeps its code.
- `starts_at`, `date_from` and `date_to` are ISO 8601 with a time zone. Times are returned in UTC.
- New or changed start times must be in the future, and no later than 2100.
- `price` is in rupees with up to two decimals, stored as whole paise.
- Search filters combine with AND, ranges include both ends, and name and venue match partially.
- Deleting hides an event and keeps its record.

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
