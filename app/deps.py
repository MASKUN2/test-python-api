from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.external.naver_book_client import NaverBookClient
from app.repositories.book_repository import BookRepository
from app.services.book_service import BookService

DbSession = Annotated[Session, Depends(get_db)]


def get_book_repository(db: DbSession) -> BookRepository:
    return BookRepository(db)


def get_naver_client() -> NaverBookClient:
    return NaverBookClient()


def get_book_service(
    repo: Annotated[BookRepository, Depends(get_book_repository)],
    naver: Annotated[NaverBookClient, Depends(get_naver_client)],
) -> BookService:
    return BookService(repo, naver)
