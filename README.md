# Event Ticket Booking System

A full-stack event ticket booking application: FastAPI and PostgreSQL backend,
React and Tailwind frontend. People register, search upcoming events, book
tickets and cancel their own bookings. Administrators manage events, seats and
categories.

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

### Demo events (optional)

```powershell
.\.venv\Scripts\python -m app.seed_demo_events
```

Adds 27 made-up events in eight categories, including free, nearly full and
sold-out ones, with dates counted from the day it runs. Two are on that same
day, and are left out if their time has already passed. An event whose code is
already used is skipped, so running it again changes nothing.
Nothing runs this command automatically; do not add it to a release or start step.

## Frontend setup

Requires Node.js 22.22 or later. Start the backend first, then from `frontend/`:

```powershell
npm ci
npm run dev       # http://localhost:5173, forwards /api to http://127.0.0.1:8000
npm test          # component and unit tests
npm run coverage  # tests with a coverage report
npm run build     # type check and production build in dist/
```

## Screenshots

| Upcoming events | My bookings |
|---|---|
| ![Event list with free and sold-out events](docs/screenshots/events.png) | ![A confirmed booking](docs/screenshots/my-bookings.png) |

| Confirming a booking |
|---|
| ![Window showing the event, its ID and code, tickets and total](docs/screenshots/confirm-booking.png) |

| Administrator | Login error | Mobile |
|---|---|---|
| ![Administrator view with Add event](docs/screenshots/admin-events.png) | ![Login form naming an unknown email](docs/screenshots/login-unknown-email.png) | ![Event search on a phone](docs/screenshots/mobile-events.png) |

## API

Every event and booking route needs a token; those marked *admin* need an administrator.

| Method and path | Body | Success | Errors |
|---|---|---|---|
| `POST /api/auth/register` | `email`, `password` (8-128) | 201, the user | 409 email taken, 422 invalid |
| `POST /api/auth/login` | `email`, `password` | 200, token and user | 401 unknown email or incorrect password, 422 invalid |
| `GET /api/events` | | 200, upcoming events, soonest first | |
| `GET /api/events/categories` | | 200, categories of upcoming events | |
| `GET /api/events/search` | query: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` | 200, matching upcoming events | 422 invalid filter or range |
| `POST /api/events` (*admin*) | `code`, `name`, `venue`, `category`, `starts_at`, `price`, `seats_available` | 201, the event | 409 code in use, 422 invalid |
| `PUT /api/events/{id}` (*admin*) | all of the above except `seats_available` | 200, the event | 404, 409, 422 |
| `DELETE /api/events/{id}` (*admin*) | | 204 | 404, 409 has confirmed bookings |
| `POST /api/events/{id}/add-seats` (*admin*) | `seats` | 200, the event | 404, 422 |
| `POST /api/events/{id}/book` | `tickets` | 201, the booking | 404, 409 started or too few seats, 422 invalid |
| `GET /api/bookings/me` | | 200, your bookings, newest first | |
| `POST /api/bookings/{id}/cancel` | | 200, the booking | 403 not yours, 404, 409 started or already cancelled |
| `GET /api/health` | | 200 | |

Protected routes expect `Authorization: Bearer <token>`: 401 without a valid
token, 403 when an administrator is required.

### Event rules

- `category` is any name of up to 30 characters that an administrator chooses,
  stored in lowercase with single spaces.
- `code` ignores case and surrounding spaces. A deleted event keeps its code.
- `starts_at`, `date_from` and `date_to` are ISO 8601 with a time zone. Times are returned in UTC.
- New or changed start times must be in the future, and no later than 2100.
- `price` is in rupees with up to two decimals, stored as whole paise.
- Search filters combine with AND, ranges include both ends, and name and venue match partially.
- Deleting hides an event and keeps its record. An event with confirmed bookings cannot be deleted.

### Booking rules

- `tickets` is a whole number of at least 1 and no more than the seats left.
- An event has started at its exact start time. From then on it cannot be booked
  and its bookings cannot be cancelled.
- A booking's total is the ticket price at the time of booking times the number of tickets.
- Only the person who made a booking can cancel it, once, which returns its seats.
- Seats change in the same transaction as the booking, using conditional
  updates, so simultaneous requests cannot oversell or return seats twice.

Registering asks for the password twice and then opens the login form.
Booking opens a confirmation window before anything is reserved.

## Tests

```powershell
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing
```

Database tests use `TEST_DATABASE_URL` and empty its tables.
The latest full run is in the [test report](docs/TEST_REPORT.md).

## My AI Usage

### Tool

Claude Sonnet 5.5 with high reasoning effort, used through Claude Code in VS Code.
The saved session history is in [`prompts/`](prompts/).

### How I used it

- **Planning:** turning the assessment into stages, and laying out the choices for
  stack, data rules and design. I made the decisions, such as FastAPI with
  PostgreSQL, how deletion treats bookings, closing started events to changes,
  separate login error messages, admin-named categories and the booking
  confirmation window.
- **Test-driven development:** Claude wrote the failing tests first and then the
  code to pass them, committing each step with a co-author line.
- **Debugging:** finding and fixing problems such as a crash on a NUL character in
  the login email, a crash on dates near the year 9999, and a database URL broken
  by a special character in the password.
- **Checking:** running the suites, driving the app in a headless browser and
  checking the assessment's requirements from a clean clone.
- **Documentation:** drafting this README, the screenshots and the test report.

My part was to direct the work, review the tests and code, try the application and
accept or change what was built, one stage at a time.

### Reflection

Claude did most of the typing, which let me spend my time on behaviour: what
should happen when two people take the last seat, or when an event has already
started. Writing the tests first made that practical, because I could read them as
a list of rules and question them before trusting the code.

It still needed watching. Some early test expectations were wrong and were
corrected along the way, a few test runs failed for reasons unrelated to the code
and had to be redone, and one error message exposed part of my database password
in the chat. Stopping after each stage to review is what kept problems like these
small. I would work this way again, while keeping decisions and acceptance for
myself and keeping credentials away from anything that gets logged.

## Hosting

Set `DATABASE_URL` and `JWT_SECRET` in the platform's environment, then:

- Release step: `alembic upgrade head`
- Once, with `ADMIN_EMAIL` and `ADMIN_PASSWORD` set: `python -m app.seed_admin`
- Start: `uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT`
