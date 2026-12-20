"""DTOs: HTTP contract + input validation (Pydantic). Separate from domain & ORM."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def _bcrypt_limit(cls, v: str) -> str:
        if len(v.encode()) > 72:  # bcrypt only uses the first 72 bytes
            raise ValueError("password must be at most 72 bytes")
        return v


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PaperCreate(BaseModel):
    title: str = Field(min_length=3, max_length=300)
    abstract: str = Field(default="", max_length=5000)
    authors: list[str] = Field(min_length=1)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = []


class PaperUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=300)
    abstract: str | None = Field(default=None, max_length=5000)
    authors: list[str] | None = Field(default=None, min_length=1)
    year: int | None = Field(default=None, ge=1900, le=2100)
    tags: list[str] | None = None


class PaperOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    abstract: str
    year: int
    authors: list[str]
    tags: list[str]
    owner_id: int | None
    created_at: datetime


class PaperPage(BaseModel):
    items: list[PaperOut]
    total: int
    limit: int
    offset: int
