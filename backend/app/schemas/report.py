"""Report Pydantic schemas."""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class ReportCreate(BaseModel):
    """Create report from existing analyses."""

    title: str = Field(min_length=2, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    include_analyses: list[str] = Field(default_factory=list)


class ReportResponse(BaseModel):
    """Report API response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    startup_id: uuid.UUID
    title: str
    description: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    report_data: dict[str, Any]
    created_at: datetime


class ReportListResponse(BaseModel):
    """Paginated report list."""

    items: list[ReportResponse]
    total: int
    page: int
    page_size: int


class ReportFilterParams(BaseModel):
    """Report search/filter parameters."""

    search: Optional[str] = None
    startup_id: Optional[uuid.UUID] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
