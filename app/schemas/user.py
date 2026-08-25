"""User request / response schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)


class UserCreate(UserBase):
    """Payload for POST /users."""


class UserUpdate(BaseModel):
    """Payload for PATCH /users/{id} - every field optional."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=255)


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    # Lets FastAPI build this straight from a SQLAlchemy row object.
    model_config = ConfigDict(from_attributes=True)
