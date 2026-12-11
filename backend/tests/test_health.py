"""Hosting platforms poll a health endpoint to decide whether the API is up."""

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_health_reports_ok_without_authentication():
    settings = Settings(
        _env_file=None,
        database_url="postgresql://user:password@localhost:5432/tickets",
        jwt_secret="x" * 32,
    )
    client = TestClient(create_app(settings))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
