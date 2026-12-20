from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.domain.exceptions import EmailAlreadyRegistered, InvalidCredentials
from app.domain.models import User
from app.repositories.base import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, email: str, password: str) -> User:
        email = email.lower()
        if self._users.get_by_email(email):
            raise EmailAlreadyRegistered(email)
        return self._users.add(User(email=email, hashed_password=hash_password(password)))

    def login(self, email: str, password: str) -> str:
        user = self._users.get_by_email(email.lower())
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentials("Incorrect email or password")
        return create_access_token(str(user.id))

    def user_from_token(self, token: str) -> User:
        subject = decode_access_token(token)
        user = self._users.get(int(subject)) if subject and subject.isdigit() else None
        if user is None:
            raise InvalidCredentials("Invalid or expired token")
        return user
