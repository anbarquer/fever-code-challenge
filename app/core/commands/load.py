# -*- coding: utf-8 -*-


import typer
from sqlalchemy import text

from app.core.commands import run_async, measure, logger
from app.core.config import settings
from app.infra.database.sqlalchemy import async_db_session

app = typer.Typer()


@app.command()
@measure
@run_async
async def load_challenge_data(
) -> None:
    """
        Load challenge events data
    """
    logger.info('Loading some event test data...')
    # Workaround. Use localhost base url instead of compose dns
    settings.DATABASE_URI = settings.DATABASE_URI.replace('timescaledb', '0.0.0.0')

    async with async_db_session() as session:
        statement = text(
            (
                'INSERT INTO events (title, start_date, start_time, end_date, end_time, min_price, max_price) '
                'VALUES '
                '(\'Concert A\', \'2024-07-18\', \'20:00:00\', \'2024-07-18\', \'22:00:00\', 30.0, 50.0), '
                '(\'Conference B\', \'2024-08-01\', \'09:00:00\', \'2024-08-01\', \'17:00:00\', 100.0, 200.0), '
                '(\'Festival C\', \'2024-09-10\', \'10:00:00\', \'2024-09-10\', \'23:59:00\', 0.0, 0.0), '
                '(\'Meetup D\', \'2024-10-15\', \'18:30:00\', \'2024-10-15\', \'20:00:00\', 10.0, 20.0), '
                '(\'Workshop E\', \'2024-11-20\', \'08:00:00\', \'2024-11-20\', \'12:00:00\', 50.0, 150.0); '
            )
        )
        await session.execute(
            statement=statement,
        )

        await session.commit()
