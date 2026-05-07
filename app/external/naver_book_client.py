import re

import httpx
from fastapi import HTTPException, status

from app.core.config import settings
from app.schemas.book import ExternalBook

NAVER_BOOK_SEARCH_URL = "https://openapi.naver.com/v1/search/book.json"
_HTML_TAG = re.compile(r"<[^>]+>")


def _strip_tags(s: str) -> str:
    return _HTML_TAG.sub("", s)


class NaverBookClient:
    def __init__(self, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(timeout=5.0)

    def search(self, keyword: str, display: int = 10, start: int = 1) -> list[ExternalBook]:
        if not settings.naver_client_id or not settings.naver_client_secret:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Naver API credentials not configured",
            )

        headers = {
            "X-Naver-Client-Id": settings.naver_client_id,
            "X-Naver-Client-Secret": settings.naver_client_secret,
        }
        params = {"query": keyword, "display": display, "start": start}
        resp = self._client.get(NAVER_BOOK_SEARCH_URL, headers=headers, params=params)
        resp.raise_for_status()
        items: list[dict[str, str]] = resp.json().get("items", [])

        return [
            ExternalBook(
                title=_strip_tags(item.get("title", "")),
                isbn=item.get("isbn", "").split(" ")[-1],  # Naver는 "13자리 10자리" 두 개 줌
                author=_strip_tags(item.get("author", "")) or None,
                thumbnail_image_url=item.get("image") or None,
                description=_strip_tags(item.get("description", "")) or None,
                external_link_url=item.get("link") or None,
            )
            for item in items
            if item.get("isbn")
        ]
