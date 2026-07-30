"""Authentication and user-related Pydantic schemas."""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import UserRole
from app.schemas.common import ORMBase, TimestampSchema

PASSWORD_MIN_LENGTH = 8
PASSWORD_PATTERN = re.compile(r"^(?=.*[a-zA-Z])(?=.*\d).+$")


class UserRegisterRequest(BaseModel):
    email: EmailStr = Field(..., examples=["user@example.com"])
    password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, examples=["SecurePass1"])
    full_name: Optional[str] = Field(None, max_length=255, examples=["Jane Doe"])
    consent_data_processing: bool = Field(
        default=False,
        description="User consent for storing and processing financial data",
    )
    consent_ai_analysis: bool = Field(
        default=False,
        description="User consent for AI analysis of their documents",
    )

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        if len(value) < PASSWORD_MIN_LENGTH:
            raise ValueError(f"Password must be at least {PASSWORD_MIN_LENGTH} characters")
        if not PASSWORD_PATTERN.match(value):
            raise ValueError("Password must contain at least one letter and one number")
        return value


class UserLoginRequest(BaseModel):
    email: EmailStr = Field(..., examples=["user@example.com"])
    password: str = Field(..., examples=["SecurePass1"])


class TokenRefreshRequest(BaseModel):
    refresh_token: str = Field(..., description="Opaque refresh token from login/refresh")


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token TTL in seconds")


class UserResponse(ORMBase, TimestampSchema):
    id: str
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole
    is_active: bool
    is_verified: bool
    consent_data_processing: bool
    consent_ai_analysis: bool


class UserRoleUpdateRequest(BaseModel):
    role: UserRole = Field(..., examples=[UserRole.STAFF])


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int
