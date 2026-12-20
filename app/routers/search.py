import sqlite3
from typing import Annotated

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

router = APIRouter(prefix="/search", tags=["search"])


class Hit(BaseModel):
    id: int
    title: str


def create_catalog() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.execute("CREATE TABLE catalog (id INTEGER PRIMARY KEY, title TEXT NOT NULL, hidden INTEGER NOT NULL DEFAULT 0)")
    connection.executemany(
        "INSERT INTO catalog (title, hidden) VALUES (?, ?)",
        [("Дюна", 0), ("Солярис", 0), ("Хоббит", 0), ("Служебная запись", 1)],
    )
    return connection


@router.get("", response_model=list[Hit])
def search(request: Request, q: Annotated[str, Query(min_length=1, max_length=100)]) -> list[Hit]:
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    rows = request.app.state.catalog.execute(
        "SELECT id, title FROM catalog WHERE hidden = 0 AND title LIKE ? ESCAPE '\\' ORDER BY id",
        (f"%{escaped}%",),
    ).fetchall()
    return [Hit(id=row[0], title=row[1]) for row in rows]
