from typing import Annotated

from fastapi import APIRouter, Query, Request, Response, status

from app.dependencies import PaginationDep
from app.errors import ApiError
from app.schemas import BookCreate, BookRead, BookUpdate, ErrorBody, Page

router = APIRouter(prefix="/books", tags=["books"])
NOT_FOUND = {404: {"model": ErrorBody, "description": "Книга не найдена"}}


def _store(request: Request):
    return request.app.state.books


def _not_found(book_id: int) -> ApiError:
    return ApiError(status.HTTP_404_NOT_FOUND, "book_not_found", f"Книга {book_id} не найдена")


@router.get("", response_model=Page[BookRead])
def list_books(
    request: Request,
    pagination: PaginationDep,
    q: Annotated[str | None, Query(min_length=2, max_length=100)] = None,
    author: Annotated[str | None, Query(max_length=120)] = None,
) -> Page[BookRead]:
    books = _store(request).list(q, author)
    items = books[pagination.offset : pagination.offset + pagination.size]
    return Page[BookRead](items=items, total=len(books), page=pagination.page, size=pagination.size)


@router.get("/{book_id}", response_model=BookRead, responses=NOT_FOUND)
def get_book(request: Request, book_id: int) -> BookRead:
    book = _store(request).get(book_id)
    if book is None:
        raise _not_found(book_id)
    return book


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(request: Request, response: Response, data: BookCreate) -> BookRead:
    book = _store(request).create(data)
    response.headers["Location"] = f"/books/{book.id}"
    return book


@router.patch("/{book_id}", response_model=BookRead, responses=NOT_FOUND)
def update_book(request: Request, book_id: int, patch: BookUpdate) -> BookRead:
    book = _store(request).update(book_id, patch)
    if book is None:
        raise _not_found(book_id)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND)
def delete_book(request: Request, book_id: int) -> Response:
    if not _store(request).delete(book_id):
        raise _not_found(book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
