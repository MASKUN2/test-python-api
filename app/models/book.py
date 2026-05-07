import uuid

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Book(Base):
    __tablename__ = "book"
    __table_args__ = (
        Index("idx_book_isbn", "isbn", unique=True),
        Index("idx_book_title", "title"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    isbn: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    author: Mapped[str | None] = mapped_column(String(500), nullable=True)
    thumbnail_image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    description: Mapped[str | None] = mapped_column(String(4000), nullable=True)
    external_link_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
