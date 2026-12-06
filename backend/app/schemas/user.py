"""User and authentication Pydantic v2 schemas."""

import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


def validate_email_format(v: str) -> str:
    """Validate email string format without requiring external email-validator package."""
    clean = v.strip().lower()
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    if not re.match(pattern, clean):
        raise ValueError("Invalid email format.")
    return clean


class UserBase(BaseModel):
    """Shared user properties."""
    email: str = Field(description="User email address")
    full_name: Optional[str] = None
    target_role: Optional[str] = "Software Development Engineer"
    college: Optional[str] = None
    bio: Optional[str] = None

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return validate_email_format(v)


class UserCreate(BaseModel):
    """Payload for user registration."""
    email: str = Field(description="User email address")
    password: str = Field(min_length=6, max_length=128)
    full_name: Optional[str] = None
    target_role: Optional[str] = "Software Development Engineer"
    college: Optional[str] = None
    bio: Optional[str] = None

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return validate_email_format(v)


class UserUpdate(BaseModel):
    """Payload for user profile updates."""
    full_name: Optional[str] = None
    target_role: Optional[str] = None
    college: Optional[str] = None
    bio: Optional[str] = None


class UserResponse(UserBase):
    """Public user profile response."""
    id: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """Authentication token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenRefresh(BaseModel):
    """Refresh token exchange request."""
    refresh_token: str


class LoginRequest(BaseModel):
    """Direct JSON login payload."""
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str) -> str:
        return validate_email_format(v)
