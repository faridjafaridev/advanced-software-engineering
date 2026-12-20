"""Dependency injection: builds Session -> Repository -> Service for each request."""
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.domain.models import User
from app.repositories.sqlalchemy_repo import SqlAlchemyPaperRepository, SqlAlchemyUserRepository
from app.services.auth_service import AuthService
from app.services.paper_service import PaperService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_paper_service(db: Session = Depends(get_db)) -> PaperService:
    return PaperService(SqlAlchemyPaperRepository(db))


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SqlAlchemyUserRepository(db))


def get_current_user(
    token: str = Depends(oauth2_scheme), auth: AuthService = Depends(get_auth_service)
) -> User:
    return auth.user_from_token(token)
