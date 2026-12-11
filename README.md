# Event Ticket Booking System

A full-stack event ticket booking application: FastAPI and PostgreSQL backend,
React and Tailwind frontend. Work in progress.

## Backend setup

Requires Python 3.11. Commands are for PowerShell, run from `backend/`.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env   # then set JWT_SECRET in .env
.\.venv\Scripts\python -m uvicorn app.main:create_app --factory --reload
```

Health check: <http://127.0.0.1:8000/api/health>. API docs: <http://127.0.0.1:8000/docs>.

## Tests

```powershell
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing
```
