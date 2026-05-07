from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.deps import get_book_service
from app.schemas.book import BookResponse, BookSlice
from app.services.book_service import BookService

router = APIRouter(prefix="/api/books", tags=["books"])

ServiceDep = Annotated[BookService, Depends(get_book_service)]


@router.get("", response_model=BookSlice | list[BookResponse])
def search_books(
    service: ServiceDep,
    keyword: Annotated[str | None, Query()] = None,
    id: Annotated[list[str] | None, Query()] = None,
    page: Annotated[int, Query(ge=0)] = 0,
    size: Annotated[int, Query(ge=1, le=50)] = 10,
) -> BookSlice | list[BookResponse]:
    """레거시 BookApi 동등 동작.

    - id 파라미터가 하나 이상 있으면 ID 일괄 조회 → list[BookResponse]
    - 그 외에는 keyword 필수 → BookSlice (Naver + mergeOrPersist)
    """
    if id:
        return service.find_by_ids(id)
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="keyword or id is required",
        )
    return service.search_by_keyword(keyword, display=size, start=page * size)


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: str, service: ServiceDep) -> BookResponse:
    return service.find_by_id(book_id)
