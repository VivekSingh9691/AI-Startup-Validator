"""Main API router aggregating all route modules."""

from fastapi import APIRouter

from app.api.routes import analysis, auth, dashboard, health, reports, startups, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(startups.router)
api_router.include_router(analysis.router)
api_router.include_router(reports.router)
api_router.include_router(dashboard.router)
