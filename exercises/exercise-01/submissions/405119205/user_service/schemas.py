"""Pydantic schemas for the User Service API."""

from pydantic import BaseModel


class LoginRequest(BaseModel):
    student_number: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class VerifyResponse(BaseModel):
    user_id: int
