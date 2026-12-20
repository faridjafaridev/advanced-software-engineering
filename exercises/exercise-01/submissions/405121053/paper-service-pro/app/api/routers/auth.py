from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import get_auth_service, get_current_user
from app.api.schemas import Token, UserCreate, UserOut
from app.domain.models import User
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate, svc: AuthService = Depends(get_auth_service)):
    return UserOut.model_validate(svc.register(body.email, body.password))


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(), svc: AuthService = Depends(get_auth_service)
):
    # OAuth2 form uses the field name "username"; we treat it as the email.
    return Token(access_token=svc.login(form.username, form.password))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return UserOut.model_validate(user)
