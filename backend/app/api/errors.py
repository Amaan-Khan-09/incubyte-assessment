"""Error responses shared by all routes."""

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def validation_error_without_input(_: Request, error: RequestValidationError) -> JSONResponse:
    """FastAPI's usual 422, minus the submitted values, which may be passwords."""
    details = [{key: item[key] for key in ("type", "loc", "msg")} for item in error.errors()]
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(details)})
