"""Startup ORM model."""

import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.analysis import Analysis
    from app.models.report import Report
    from app.models.user import User


class FundingStage(str, Enum):
    """Startup funding stage options."""

    PRE_SEED = "pre_seed"
    SEED = "seed"
    SERIES_A = "series_a"
    SERIES_B = "series_b"
    SERIES_C = "series_c"
    BOOTSTRAPPED = "bootstrapped"
    REVENUE_FUNDED = "revenue_funded"


class Startup(Base):
    """Startup submission for AI validation."""

    __tablename__ = "startups"
    __table_args__ = (
        Index("ix_startups_user_id", "user_id"),
        Index("ix_startups_name", "name"),
        Index("ix_startups_industry", "industry"),
        Index("ix_startups_created_at", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(255), nullable=False)
    target_audience: Mapped[str] = mapped_column(Text, nullable=False)
    problem_statement: Mapped[str] = mapped_column(Text, nullable=False)
    solution: Mapped[str] = mapped_column(Text, nullable=False)
    revenue_model: Mapped[str] = mapped_column(Text, nullable=False)
    funding_stage: Mapped[str] = mapped_column(String(50), nullable=False)
    team_size: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    investor_readiness_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    owner: Mapped["User"] = relationship("User", back_populates="startups")
    analyses: Mapped[List["Analysis"]] = relationship(
        "Analysis",
        back_populates="startup",
        cascade="all, delete-orphan",
    )
    reports: Mapped[List["Report"]] = relationship(
        "Report",
        back_populates="startup",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Startup id={self.id} name={self.name}>"
