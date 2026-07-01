"""Analysis ORM model for AI module results."""

import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.startup import Startup


class AnalysisType(str, Enum):
    """Supported AI analysis module types."""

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


class Analysis(Base):
    """Stored AI analysis result for a startup."""

    __tablename__ = "analyses"
    __table_args__ = (
        Index("ix_analyses_startup_id", "startup_id"),
        Index("ix_analyses_type", "analysis_type"),
        Index("ix_analyses_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    startup_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("startups.id", ondelete="CASCADE"),
        nullable=False,
    )
    analysis_type: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    score: Mapped[Optional[int]] = mapped_column(nullable=True)
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    startup: Mapped["Startup"] = relationship("Startup", back_populates="analyses")

    def __repr__(self) -> str:
        return f"<Analysis id={self.id} type={self.analysis_type}>"
