"""Common Pydantic schemas shared across endpoints."""

from datetime import datetime
from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ORMBase(BaseModel):
    """Base model with ORM mode enabled for SQLAlchemy objects."""

    model_config = ConfigDict(from_attributes=True)


class HealthResponse(BaseModel):
    """Health check payload."""

    status: str = Field(..., examples=["ok"])
    app: str = Field(..., examples=["Personal Finance Assistant RAG"])
    version: str = Field(..., examples=["0.1.0"])
    database: str = Field(..., examples=["connected"])


class MessageResponse(BaseModel):
    """Generic success message."""

    message: str = Field(..., examples=["Operation completed successfully"])


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated list wrapper."""

    items: List[T]
    total: int
    page: int = 1
    page_size: int = 20
    pages: int = 1


class TimestampSchema(BaseModel):
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IDSchema(BaseModel):
    id: str = Field(..., examples=["550e8400-e29b-41d4-a716-446655440000"])
