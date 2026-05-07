# test-python-api

`microservice-book`의 핵심 API + 캐싱 동작을 FastAPI로 포팅한 학습용 서비스.

## 기능 범위

- 도메인: Book (id, title, isbn unique, author?, thumbnail_image_url?, description?, external_link_url?)
- 4개 엔드포인트:
  - `GET /api/books?keyword=` — Naver 도서 검색 + DB 캐싱 (mergeOrPersist)
  - `GET /api/books?id=&id=` — 복수 ID 일괄 조회
  - `GET /api/books/{book_id}` — 단일 도서 상세
  - `GET /api/spec` — OpenAPI 스펙 YAML 반환
- Kafka outbox / CloudEvents / Flyway는 범위 외

## 기술 스택

- FastAPI + Pydantic v2 + Pydantic Settings
- SQLAlchemy 2.x (sync ORM)
- httpx (Naver API 클라이언트)
- 도구: uv, pyright(strict), ruff

## 패키지 구조

```
app/
├── main.py             # FastAPI 인스턴스, 라우터 등록, lifespan
├── api/                # 컨트롤러 (Spring @RestController)
│   ├── books.py
│   └── spec.py
├── services/           # 서비스 (Spring @Service)
│   └── book_service.py
├── repositories/       # 리포지토리 (Spring @Repository)
│   └── book_repository.py
├── models/             # ORM 엔티티 (Spring @Entity)
│   └── book.py
├── schemas/            # Pydantic DTO
│   └── book.py
├── external/           # 외부 시스템 어댑터
│   └── naver_book_client.py
├── core/               # 설정·DB
│   ├── config.py
│   └── database.py
└── deps.py             # FastAPI Depends 정의
```

## Setup

```bash
cp .env.example .env   # NAVER_CLIENT_ID/SECRET 채우기
uv sync
```

## Run

```bash
uv run uvicorn app.main:app --reload --port 3000
```

DB는 `DATABASE_URL` 환경변수 미설정 시 `sqlite:///./book.db`로 폴백.

## 동작 확인

```bash
curl http://localhost:3000/hi
# {"msg":"hello"}

curl 'http://localhost:3000/api/books?keyword=python'
# Naver 키 없으면 503

curl 'http://localhost:3000/api/books?id=abc&id=def'
# []

curl http://localhost:3000/api/spec | head
# OpenAPI YAML
```

대화형 문서: http://localhost:3000/docs

## Quality gates

```bash
uv run ruff check .
uv run ruff format .
uv run pyright
```

## 레거시 매핑

| Spring (microservice-book) | FastAPI (test-python-api) |
|---|---|
| `BookApi` | `app/api/books.py` |
| `SpecController` | `app/api/spec.py` |
| `BookQueryService.mergeOrPersist` | `BookService._merge_or_persist` |
| `BookJpaRepository` | `BookRepository` (SQLAlchemy) |
| `NaverBookSearchClient` | `NaverBookClient` (httpx) |
| `BookQueryable` / `ExternalBookSearcher` 포트 | FastAPI `Depends`로 주입 |
| `Slice<BookResponse>` | `BookSlice(items, has_next)` |
