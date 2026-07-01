"""Analysis Pydantic schemas."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class AnalysisTypeEnum(str, Enum):
    """AI analysis module types."""

    COMPETITOR = "competitor_analysis"
    SWOT = "swot_analysis"
    MARKET = "market_analysis"
    REVENUE_MODEL = "revenue_model_suggestions"
    CUSTOMER_PERSONA = "customer_persona"
    GTM = "go_to_market_strategy"
    MVP_ROADMAP = "mvp_roadmap"
    PRICING = "pricing_strategy"
    FUNDING = "funding_suggestions"
    RISK = "risk_analysis"
    SCALING = "scaling_strategy"
    INVESTOR_READINESS = "investor_readiness_score"


class AnalysisRequest(BaseModel):
    """Request to run a specific AI analysis module."""

    analysis_type: AnalysisTypeEnum


class AnalysisResponse(BaseModel):
    """Analysis result response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    startup_id: uuid.UUID
    analysis_type: str
    title: str
    summary: Optional[str] = None
    content: dict[str, Any]
    score: Optional[int] = None
    model_used: Optional[str] = None
    created_at: datetime


class RunAllAnalysesResponse(BaseModel):
    """Response when running all analysis modules."""

    startup_id: uuid.UUID
    analyses: list[AnalysisResponse]
    investor_readiness_score: Optional[int] = None
