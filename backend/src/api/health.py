"""
Health Check Endpoint
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str
    database: str = "not_configured"
    qdrant: str = "not_configured"


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns the current status of the API and its dependencies.
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        database="not_configured",
        qdrant="not_configured",
    )
