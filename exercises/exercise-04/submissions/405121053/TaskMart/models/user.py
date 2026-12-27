"""User Service models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from db_models.user import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2, max_length=100)
    phone: str | None = Field(default=None, pattern=r"^\+?[0-9]{10,15}$")


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, pattern=r"^\+?[0-9]{10,15}$")
    is_active: bool | None = None


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: str | None = None
    role: UserRole
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserPermissions(BaseModel):
    user_id: int
    email: str
    role: UserRole
    permissions: list[str] = []


class UserHealthCheck(BaseModel):
    service: str = "user-service"
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
