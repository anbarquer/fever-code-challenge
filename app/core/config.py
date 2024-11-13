# -*- coding: utf-8 -*-

import os
from ast import literal_eval
from typing import Union

from pydantic import BaseSettings, AnyHttpUrl, validator, BaseModel


class Settings(BaseSettings):
    # Base
    PROJECT_NAME: str = os.environ.get('PROJECT_NAME', 'fever-code-challenge')
    API_PREFIX: str = os.environ.get('API_PREFIX', '/api/v1')
    API_PORT: int = int(os.environ.get('API_PORT', '5000'))
    OPENAPI_URL: str = os.environ.get('OPENAPI_URL', '/openapi.json')
    BACKEND_CORS_ORIGINS: list[Union[AnyHttpUrl | str]] = literal_eval(os.environ.get('BACKEND_CORS_ORIGINS', '["*"]'))
    HEALTH_CHECK_ENDPOINT: str = os.environ.get('HEALTH_CHECK_ENDPOINT', '/health-check/')
    TIMEZONE: str = os.environ.get('TIMEZONE', 'Europe/Madrid')

    # Celery
    REDIS_HOST: str = os.environ.get(
        'REDIS_HOST',
        '0.0.0.0',
    )
    REDIS_PORT: str = os.environ.get(
        'REDIS_PORT',
        '6379'
    )
    BACKEND_DB: str = os.environ.get('BACKEND_DB', '1')
    BROKER_DB: str = os.environ.get('BROKER_DB', '1')
    CACHE_DB: str = os.environ.get('CACHE_DB', '1')
    BROKER_URL: str = os.environ.get(
        'BROKER_URL',
        'redis://{host}/{database}'
    )
    MAX_RETRIES: int = int(os.environ.get('MAX_RETRIES', '3'))
    TASKS: list[str] = literal_eval(os.environ.get(
        'TASKS',
        '["app.task.search.task_load_external_data"]'
    ))
    SCHEDULE_PERIOD: int = int(os.environ.get('SCHEDULE_PERIOD', '120'))  # seconds

    # TimescaleDB
    DATABASE_URI: str = os.environ.get(
        'DATABASE_URI',
        'postgresql+asyncpg://{username}:{password}@{host}:{port}/{database}'
    ).format(
        username=os.environ.get('POSTGRES_USER', 'fever_challenge_user'),
        password=os.environ.get('POSTGRES_PASSWORD', 'fever_challenge_passwd'),
        host=os.environ.get('POSTGRES_HOST', '0.0.0.0'),
        port=5432,
        database=os.environ.get('POSTGRES_DB', 'fever_challenge')
    )

    EVENTS_QUERY: str = os.environ.get(
        'EVENTS_QUERY',
        (
            'WITH time_range AS ( '
            'SELECT '
            '\'{starts_at}\'::timestamp AS starts_at, '
            '\'{ends_at}\'::timestamp AS ends_at '
            ') '
            'SELECT id, title, start_date, start_time, end_date, end_time, min_price, max_price '
            'FROM events, time_range '
            'WHERE '
            '(start_date + start_time::interval) >= time_range.starts_at '
            'AND (end_date + end_time::interval) <= time_range.ends_at; '
        ),
    )
    EVENTS_INSERT_QUERY_ROW: str = os.environ.get(
        'EVENTS_INSERT_QUERY_ROW',
        '({event_id}, \'{title}\', \'{start_date}\', \'{start_time}\','
        ' \'{end_date}\', \'{end_time}\', {min_price}, {max_price}'
        ')',
    )
    EVENTS_INSERT_HEADER_ROW: str = os.environ.get(
        'EVENTS_INSERT_HEADER_ROW',
        (
            'INSERT INTO events '
            '(event_id, title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES {values} '
            'ON CONFLICT (event_id, start_date, start_time) DO UPDATE SET '
            'title = EXCLUDED.title, '
            'start_date = EXCLUDED.start_date, '
            'start_time = EXCLUDED.start_time, '
            'end_date = EXCLUDED.end_date, '
            'end_time = EXCLUDED.end_time, '
            'min_price = EXCLUDED.min_price, '
            'max_price = EXCLUDED.max_price; '
        )
    )

    # External events
    EXT_EVENTS_API: AnyHttpUrl = os.environ.get(
        'EXT_EVENTS_API',
        'https://provider.code-challenge.feverup.com/api/events'
    )
    EXT_EVENTS_TIMEOUT: int = int(os.environ.get('EXT_EVENTS_TIMEOUT', '10'))

    @validator(
        'BACKEND_CORS_ORIGINS',
        'TASKS',
        pre=True,
    )
    def assemble_string_from_list(
        cls,
        v: Union[str, list[str]],
    ) -> Union[list[str], str]:  # noqa
        if isinstance(v, str) and not v.startswith('['):
            return [i.strip() for i in v.split(',')]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    class Config:
        case_sensitive = True


settings = Settings()


class LogConfig(BaseModel):
    LOGGER_NAME: str = settings.PROJECT_NAME
    LOG_FORMAT: str = '%(levelprefix)s%(name)s:%(asctime)s:%(filename)s:%(lineno)d:%(message)s'
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'DEBUG')

    # Logging config
    version: int = 1
    disable_existing_loggers: bool = False
    formatters: dict = {
        'default': {
            '()': 'uvicorn.logging.DefaultFormatter',
            'fmt': LOG_FORMAT,
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    }
    handlers: dict = {
        'default': {
            'formatter': 'default',
            'class': 'logging.StreamHandler',
            'stream': 'ext://sys.stderr',
        },
        'logfile': {
            'formatter': 'default',
            'class': 'logging.FileHandler',
            'filename': 'command_logs.log',
            'mode': 'a+',
            'delay': True,
        },
    }
    loggers: dict = {
        settings.PROJECT_NAME: {
            'handlers': [
                'default'
            ],
            'level': LOG_LEVEL
        },
        'cli': {
            'handlers': [
                'default',
                'logfile'
            ],
            'level': LOG_LEVEL
        },
    }


logging_config = LogConfig()
