from dataclasses import dataclass
from typing import Literal

from app.security import hash_password

Role = Literal["member", "librarian"]


@dataclass
class User:
    username: str
    password_hash: str
    role: Role


class UserStore:
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, username: str, password: str, role: Role = "member") -> User:
        user = User(username=username, password_hash=hash_password(password), role=role)
        self._users[username.casefold()] = user
        return user

    def get(self, username: str) -> User | None:
        return self._users.get(username.casefold())
