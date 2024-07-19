# -*- coding: utf-8 -*-

from fastapi import status
from sqlalchemy import text

from app.core.config import settings
from app.core.exception import TaskErrorException, TaskWarningException
from app.core.extension import queue
from app.infra.database.sqlalchemy import db_session
from app.task.utils import retrieve_events_from_api, parse_xml_events


@queue.task(
    autoretry_for=(TaskErrorException,),
    retry_kwargs={
        'max_retries': settings.MAX_RETRIES
    }
)
def task_load_external_data(
) -> None:
    events_raw_xml: bytes = retrieve_events_from_api()
    raw_query: str = 'INSERT INTO events' \
                     ' (title, start_date, start_time, end_date, end_time, min_price, max_price) VALUES'
    rows: list = []
    for event in parse_xml_events(
        content=events_raw_xml,
        bulk_load=True,
    ):
        rows.append(
            settings.EVENTS_INSERT_QUERY_ROW.format(**event)
        )

    values: str = ', '.join(rows)
    if not values:
        raise TaskWarningException(
            detail={
                'error': {
                    'code': status.HTTP_200_OK,
                    'message': f'There was an error on external services: '
                               f'empty events list',
                },
                'data': None,
            }
        )

    statement = text(f'{raw_query} {values};')
    with db_session() as session:
        session.execute(
            statement=statement,
        )
        session.commit()
