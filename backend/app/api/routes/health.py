"""Health check endpoints."""

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {"status": "healthy", "service": "AI Startup Validator API"}


@router.get("/ready")
async def readiness_check():
    """Readiness probe for deployment."""
    return {"status": "ready"}
