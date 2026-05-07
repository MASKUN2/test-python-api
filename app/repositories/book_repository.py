from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def find_by_id(self, book_id: str) -> Book | None:
        return self.db.get(Book, book_id)

    def find_by_ids(self, book_ids: Sequence[str]) -> list[Book]:
        if not book_ids:
            return []
        stmt = select(Book).where(Book.id.in_(book_ids))
        return list(self.db.scalars(stmt).all())

    def find_by_isbns(self, isbns: Sequence[str]) -> list[Book]:
        if not isbns:
            return []
        stmt = select(Book).where(Book.isbn.in_(isbns))
        return list(self.db.scalars(stmt).all())

    def save_all(self, books: Sequence[Book]) -> None:
        self.db.add_all(books)

    def flush(self) -> None:
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()
