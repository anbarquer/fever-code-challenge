# -*- coding: utf-8 -*-

from lxml.etree import XMLSyntaxError
from sqlalchemy import text

from app.core.config import settings
from app.core.exception import TaskErrorException
from app.core.extension import logger, queue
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
    rows: list = []

    try:
        for event in parse_xml_events(
            content=events_raw_xml,
        ):
            rows.append(
                settings.EVENTS_INSERT_QUERY_ROW.format(**event)
            )

        values: str = ', '.join(rows)
        if not values:
            logger.warning(
                'Empty data from external provider. Skipping database load...a'
            )
            return

        statement = text(
            settings.EVENTS_INSERT_HEADER_ROW.format(
                values=values,
            )
        )

        with db_session() as session:
            session.execute(
                statement=statement,
            )
            session.commit()

    except XMLSyntaxError as xml_err:
        logger.error(
            'There was an error parsing events provider: %s' % xml_err
        )
    except Exception as unexpected_err:
        logger.error(
            'There was an unexpected error from events provider: %s' % unexpected_err
        )
