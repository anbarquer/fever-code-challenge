# -*- coding: utf-8 -*-

import logging
import os
from logging.config import dictConfig

from celery import Celery
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine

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
    'get-events-cronjob': {
        'task': 'app.task.search.task_load_external_data',
        'schedule': settings.SCHEDULE_PERIOD,
        'options': {
            'queue': 'events-queue',
        },
    },
}

queue.conf.timezone = settings.TIMEZONE

async_engine = create_async_engine(
    url=settings.DATABASE_URI,
    echo=True if os.environ.get('LOG_LEVEL') in ('DEBUG', None) else False,
    future=True,            # Enable async functionality
    pool_size=1000,         # Set pool size to handle a large number of connections
    max_overflow=5000,      # Allow overflow connections beyond pool size
    pool_timeout=30,        # Timeout in seconds for getting a connection from the pool
    pool_recycle=3600       # Recycle connections after this many seconds
)

engine = create_engine(
    url=settings.DATABASE_URI.replace('+asyncpg', ''),
    echo=True if os.environ.get('LOG_LEVEL') in ('DEBUG', None) else False,
)
