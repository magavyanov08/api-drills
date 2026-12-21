from app.schemas import BookCreate, BookRead, BookUpdate


class BookStore:
    def __init__(self) -> None:
        self._books: dict[int, BookRead] = {}
        self._next_id = 1

    def list(self, q: str | None, author: str | None) -> list[BookRead]:
        books = sorted(self._books.values(), key=lambda book: book.id)
        if q:
            books = [book for book in books if q.casefold() in book.title.casefold()]
        if author:
            books = [book for book in books if book.author.casefold() == author.casefold()]
        return books

    def get(self, book_id: int) -> BookRead | None:
        return self._books.get(book_id)

    def create(self, data: BookCreate) -> BookRead:
        book = BookRead(id=self._next_id, **data.model_dump())
        self._books[book.id] = book
        self._next_id += 1
        return book

    def update(self, book_id: int, patch: BookUpdate) -> BookRead | None:
        current = self._books.get(book_id)
        if current is None:
            return None
        updated = current.model_copy(update=patch.model_dump(exclude_unset=True))
        self._books[book_id] = updated
        return updated

    def delete(self, book_id: int) -> bool:
        return self._books.pop(book_id, None) is not None
