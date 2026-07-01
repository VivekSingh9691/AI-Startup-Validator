"""Shared response schemas used across multiple endpoints."""

from pydantic import BaseModel, Field


class MessageResponse(BaseModel):
    """Simple message payload — useful for root and status endpoints."""

    message: str


class HealthResponse(BaseModel):
    """Health-check response returned by monitoring tools and load balancers."""

    status: str = Field(..., examples=["healthy"])
    version: str
    database: str = Field(..., examples=["connected", "unavailable"])
