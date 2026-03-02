"""Celery 应用：异步任务队列"""
from celery import Celery

from config import REDIS_URL

app = Celery(
    "auto_test_platform",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["tasks"],
)
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_acks_late=True,
    task_track_started=True,
)
