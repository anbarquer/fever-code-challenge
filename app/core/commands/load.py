# -*- coding: utf-8 -*-

import os

import typer
from sqlalchemy import text

from app.core.commands import run_async, measure, logger
from app.core.config import settings
from app.infra.database.sqlalchemy import async_db_session
from app.task.utils import parse_xml_events

app = typer.Typer()


@app.command()
@measure
@run_async
async def load_challenge_data(
) -> None:
    """
        Load challenge events data
    """
    # Workaround. Use localhost base url instead of compose dns
    settings.DATABASE_URI = settings.DATABASE_URI.replace('timescaledb', '0.0.0.0')
    data_folder: str = os.path.join('.', 'app', 'core', 'commands', 'data')

    logger.info('Loading some event test data in folder %s' % data_folder)

    for data in sorted(os.listdir(data_folder)):
        logger.info('%s file found. Loading events...' % data)
        with open(os.path.join(data_folder, data), 'rb') as input_stream:
            content: bytes = input_stream.read()
            rows: list = []

            for event in parse_xml_events(
                content=content,
            ):
                rows.append(
                    settings.EVENTS_INSERT_QUERY_ROW.format(**event)
                )

            values: str = ', '.join(rows)
            if not values:
                logger.warn(
                    'Empty data from external provider. Skipping database load...a'
                )
                return

            statement = text(
                settings.EVENTS_INSERT_HEADER_ROW.format(
                    values=values,
                )
            )
            async with async_db_session() as session:
                await session.execute(
                    statement=statement,
                )
                await session.commit()
