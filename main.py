from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class HiResponse(BaseModel):
    msg: str


@app.get("/hi")
def hi() -> HiResponse:
    return HiResponse(msg="hello")
