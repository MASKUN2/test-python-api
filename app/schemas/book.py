from pydantic import BaseModel, ConfigDict


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    isbn: str
    author: str | None = None
    thumbnail_image_url: str | None = None
    description: str | None = None
    external_link_url: str | None = None


class BookSlice(BaseModel):
    """Spring Slice<T> 대응. has_next로 다음 페이지 존재 여부만 표현."""

    items: list[BookResponse]
    has_next: bool


class ExternalBook(BaseModel):
    """외부 API(Naver)에서 변환된 정규화 모델. DB 저장 직전 단계."""

    title: str
    isbn: str
    author: str | None = None
    thumbnail_image_url: str | None = None
    description: str | None = None
    external_link_url: str | None = None
