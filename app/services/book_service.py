from collections.abc import Sequence

from fastapi import HTTPException, status

from app.external.naver_book_client import NaverBookClient
from app.models.book import Book
from app.repositories.book_repository import BookRepository
from app.schemas.book import BookResponse, BookSlice, ExternalBook


class BookService:
    def __init__(self, repo: BookRepository, naver: NaverBookClient) -> None:
        self.repo = repo
        self.naver = naver

    def search_by_keyword(self, keyword: str, display: int = 10, start: int = 1) -> BookSlice:
        external = self.naver.search(keyword, display=display, start=start + 1)
        merged = self._merge_or_persist(external)
        has_next = len(external) == display
        return BookSlice(
            items=[BookResponse.model_validate(b) for b in merged],
            has_next=has_next,
        )

    def find_by_ids(self, ids: Sequence[str]) -> list[BookResponse]:
        rows = self.repo.find_by_ids(ids)
        return [BookResponse.model_validate(b) for b in rows]

    def find_by_id(self, book_id: str) -> BookResponse:
        row = self.repo.find_by_id(book_id)
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="book not found")
        return BookResponse.model_validate(row)

    def _merge_or_persist(self, externals: list[ExternalBook]) -> list[Book]:
        """레거시 BookQueryService.mergeOrPersist 동등 구현.

        1) 외부 결과의 ISBN 수집
        2) DB에서 해당 ISBN 보유 Book 조회
        3) (title, isbn) 키 맵 구성
        4) 외부 결과 순회: 맵에 있으면 업데이트, 없으면 신규 저장
        5) 외부 결과 순서를 유지한 병합 리스트 반환
        """
        if not externals:
            return []

        isbns = [e.isbn for e in externals]
        existing = self.repo.find_by_isbns(isbns)
        key_map: dict[tuple[str, str], Book] = {(b.title, b.isbn): b for b in existing}

        merged: list[Book] = []
        new_books: list[Book] = []
        for ext in externals:
            key = (ext.title, ext.isbn)
            if (hit := key_map.get(key)) is not None:
                hit.author = ext.author
                hit.thumbnail_image_url = ext.thumbnail_image_url
                hit.description = ext.description
                hit.external_link_url = ext.external_link_url
                merged.append(hit)
            else:
                fresh = Book(
                    title=ext.title,
                    isbn=ext.isbn,
                    author=ext.author,
                    thumbnail_image_url=ext.thumbnail_image_url,
                    description=ext.description,
                    external_link_url=ext.external_link_url,
                )
                new_books.append(fresh)
                merged.append(fresh)

        if new_books:
            self.repo.save_all(new_books)
        self.repo.commit()
        return merged
