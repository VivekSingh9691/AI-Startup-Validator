"""Startup Pydantic schemas."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FundingStageEnum(str, Enum):
    """Funding stage enum for API validation."""

    PRE_SEED = "pre_seed"
    SEED = "seed"
    SERIES_A = "series_a"
    SERIES_B = "series_b"
    SERIES_C = "series_c"
    BOOTSTRAPPED = "bootstrapped"
    REVENUE_FUNDED = "revenue_funded"


class StartupCreate(BaseModel):
    """Startup submission form payload."""

    name: str = Field(min_length=2, max_length=255)
    industry: str = Field(min_length=2, max_length=255)
    target_audience: str = Field(min_length=10, max_length=5000)
    problem_statement: str = Field(min_length=10, max_length=5000)
    solution: str = Field(min_length=10, max_length=5000)
    revenue_model: str = Field(min_length=5, max_length=5000)
    funding_stage: FundingStageEnum
    team_size: int = Field(ge=1, le=10000)


class StartupUpdate(BaseModel):
    """Partial startup update."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    industry: Optional[str] = Field(default=None, min_length=2, max_length=255)
    target_audience: Optional[str] = Field(default=None, min_length=10, max_length=5000)
    problem_statement: Optional[str] = Field(default=None, min_length=10, max_length=5000)
    solution: Optional[str] = Field(default=None, min_length=10, max_length=5000)
    revenue_model: Optional[str] = Field(default=None, min_length=5, max_length=5000)
    funding_stage: Optional[FundingStageEnum] = None
    team_size: Optional[int] = Field(default=None, ge=1, le=10000)
    status: Optional[str] = Field(default=None, max_length=50)


class StartupResponse(BaseModel):
    """Startup API response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    industry: str
    target_audience: str
    problem_statement: str
    solution: str
    revenue_model: str
    funding_stage: str
    team_size: int
    status: str
    investor_readiness_score: Optional[int] = None
    created_at: datetime
    updated_at: datetime


class StartupListResponse(BaseModel):
    """Paginated startup list."""

    items: list[StartupResponse]
    total: int
    page: int
    page_size: int
