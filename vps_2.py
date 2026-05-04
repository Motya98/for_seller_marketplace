import time

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List


app = FastAPI()


class ParseRequest(BaseModel):
    items: List[str]
    vps_id: int


def initialize():
    print("Start")


def config():
    print("Config")


def parser(url):
    time.sleep(0.1)
    return {"url": url, "status": "done"}


initialize()
config()


@app.post('/parse')
async def parse_items(request: ParseRequest):
    results = [parser(url) for url in request.items]
    return {'status': 'ok', 'results': results}
