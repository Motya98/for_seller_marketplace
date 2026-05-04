import json

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from celery import Celery
import requests


app = FastAPI()


celery_app = Celery(
    'emitter',
    broker='redis://redis:6379/0',
    backend='redis://redis:6379/0'
)


class ParseRequest(BaseModel):
    items: List[str]


VPS_CONTAINERS = [
    "http://vps_2_1:8000/parse",
    "http://vps_2_2:8000/parse",
    "http://vps_2_3:8000/parse",
    "http://vps_2_4:8000/parse",
]


@app.post('/')
async def emitter(request: ParseRequest) -> dict:
    """Распределение ссылок через Celery"""
    items_for_vps = [[] for _ in range(len(VPS_CONTAINERS))]

    for idx, url in enumerate(request.items):
        vps_index = idx % len(VPS_CONTAINERS)
        items_for_vps[vps_index].append(url)

    tasks = []
    for vps_id, items in enumerate(items_for_vps):
        if items:
            task = send_to_parser_task.delay(vps_id, items)
            tasks.append({
                'vps_id': vps_id,
                'task_id': task.id,
                'items_count': len(items)
            })

    return {
        'status': 'accepted',
        'total_urls': len(request.items),
        'tasks': tasks,
        'message': 'Tasks sent to Celery workers'
    }


@app.get('/status/{task_id}')
async def get_task_status(task_id: str):
    """Проверка статуса задачи"""
    task = celery_app.AsyncResult(task_id)
    return {
        'task_id': task_id,
        'status': task.status,
        'result': task.result if task.ready() else None
    }


@celery_app.task
def send_to_parser_task(vps_id: int, items: List[str]):
    """Celery задача для отправки на парсер"""
    vps_url = VPS_CONTAINERS[vps_id]
    response = requests.post(
        vps_url,
        json={'items': items, 'vps_id': vps_id},
        timeout=None
    )
    response.raise_for_status()
    return response.json()
