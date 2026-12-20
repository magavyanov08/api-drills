from datetime import timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app.errors import ApiError
from app.security import create_token, decode_token, verify_password
from app.users import Role, User

router = APIRouter(tags=["auth"])
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/token")
UNAUTHORIZED = {"WWW-Authenticate": "Bearer"}


class RegisterBody(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=72)


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = Field(default="bearer")


class Me(BaseModel):
    username: str
    role: Role


def current_user(request: Request, token: Annotated[str, Depends(oauth2)]) -> User:
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "token_expired", "Срок действия токена истёк", UNAUTHORIZED) from None
    except jwt.InvalidTokenError:
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "invalid_token", "Недействительный токен", UNAUTHORIZED) from None
    user = request.app.state.users.get(payload["sub"])
    if user is None:
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "invalid_token", "Пользователь не найден", UNAUTHORIZED)
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_role(role: Role):
    def checker(user: CurrentUser) -> User:
        if user.role != role:
            raise ApiError(status.HTTP_403_FORBIDDEN, "forbidden", "Недостаточно прав")
        return user

    return checker


def _pair(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_token(user.username, user.role),
        refresh_token=create_token(user.username, user.role, kind="refresh", ttl=timedelta(days=7)),
    )


@router.post("/auth/register", response_model=Me, status_code=status.HTTP_201_CREATED)
def register(request: Request, body: RegisterBody) -> Me:
    users = request.app.state.users
    if users.get(body.username) is not None:
        raise ApiError(status.HTTP_409_CONFLICT, "username_taken", "Имя пользователя занято")
    user = users.add(body.username, body.password)
    return Me(username=user.username, role=user.role)


@router.post("/auth/token", response_model=TokenPair)
def login(request: Request, form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> TokenPair:
    user = request.app.state.users.get(form.username)
    if user is None or not verify_password(form.password, user.password_hash):
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "bad_credentials", "Неверное имя или пароль", UNAUTHORIZED)
    return _pair(user)


class RefreshBody(BaseModel):
    refresh_token: str


@router.post("/auth/refresh", response_model=TokenPair)
def refresh(request: Request, body: RefreshBody) -> TokenPair:
    try:
        payload = decode_token(body.refresh_token, kind="refresh")
    except jwt.InvalidTokenError:
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "invalid_token", "Недействительный refresh-токен", UNAUTHORIZED) from None
    user = request.app.state.users.get(payload["sub"])
    if user is None:
        raise ApiError(status.HTTP_401_UNAUTHORIZED, "invalid_token", "Пользователь не найден", UNAUTHORIZED)
    return _pair(user)


@router.get("/me", response_model=Me)
def me(user: CurrentUser) -> Me:
    return Me(username=user.username, role=user.role)


@router.get("/admin/stats")
def stats(request: Request, _: Annotated[User, Depends(require_role("librarian"))]) -> dict[str, int]:
    return {"books": len(request.app.state.books.list(None, None))}
