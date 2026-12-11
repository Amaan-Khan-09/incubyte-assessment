"""Application factory for the Event Ticket Booking API."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api import auth
from app.api.errors import validation_error_without_input
from app.config import Settings
from app.database import create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the FastAPI application.

    Tests pass explicit settings; the server loads them from the environment.
    """
    app = FastAPI(title="Event Ticket Booking API")
    app.state.settings = settings or Settings()
    app.state.session_factory = create_session_factory(
        app.state.settings.database_url.get_secret_value()
    )

    app.add_exception_handler(RequestValidationError, validation_error_without_input)
    app.include_router(auth.router)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Report that the process is up. Used by hosting health checks."""
        return {"status": "ok"}

    return app
