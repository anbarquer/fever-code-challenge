# -*- coding: utf-8 -*-

import logging
from logging.config import dictConfig

from celery import Celery

from app.core.config import logging_config, settings

dictConfig(logging_config.dict())
logger = logging.getLogger(settings.PROJECT_NAME)

queue: Celery = Celery(
    f'celery-{settings.PROJECT_NAME}',
    broker=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.BROKER_DB}',
    backend=f'redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.BACKEND_DB}',
)

queue.autodiscover_tasks(settings.TASKS)

queue.conf.beat_schedule = {
    'get-events-every-3-min': {
        'task': 'app.task.search.task_load_external_data',
        'schedule': settings.SCHEDULE_PERIOD,
        'options': {'queue': 'celery'},
    },
}

queue.conf.timezone = 'Europe/Madrid'
