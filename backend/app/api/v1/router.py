"""
Aggregates all v1 endpoint routers into a single router.

When we add auth, users, and validations, we register them here:
    api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
"""

from fastapi import APIRouter

from app.api.v1.endpoints import health

api_router = APIRouter()
api_router.include_router(health.router)
