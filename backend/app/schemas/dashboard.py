"""Dashboard statistics schemas."""

from pydantic import BaseModel


class DashboardStats(BaseModel):
    """Aggregated dashboard metrics."""

    total_startups: int
    total_reports: int
    total_analyses: int
    average_investor_score: float | None
    startups_by_industry: dict[str, int]
    analyses_by_type: dict[str, int]
    recent_activity: list[dict]
