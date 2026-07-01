"""Health-check endpoints for liveness and database readiness."""

from fastapi import APIRouter

from app.core.config import settings
from app.core.database import check_database_connection
from app.schemas.common import HealthResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
def liveness_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        database="not_checked",
    )


@router.get("/db", response_model=HealthResponse)
def readiness_check() -> HealthResponse:
    database_status = "connected" if check_database_connection() else "unavailable"
    return HealthResponse(
        status="healthy" if database_status == "connected" else "degraded",
        version=settings.APP_VERSION,
        database=database_status,
    )
