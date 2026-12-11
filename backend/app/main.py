"""Application factory for the Event Ticket Booking API."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    """Build the FastAPI application."""
    return FastAPI(title="Event Ticket Booking API")
