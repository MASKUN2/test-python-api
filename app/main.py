from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from app.api import books, spec
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="test-python-api", version="0.1.0", lifespan=lifespan)

app.include_router(books.router)
app.include_router(spec.router)


class HiResponse(BaseModel):
    msg: str


@app.get("/hi")
def hi() -> HiResponse:
    return HiResponse(msg="hello")
