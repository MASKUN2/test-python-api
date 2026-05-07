# test-python-api

실험용 FastAPI 서버.

## Setup

```bash
uv sync
```

## Run

```bash
uv run uvicorn main:app --reload --port 3000
```

## Endpoint

```bash
curl http://localhost:3000/hi
# {"msg":"hello"}
```

## Quality gates

```bash
uv run ruff check .
uv run ruff format .
uv run pyright
```
